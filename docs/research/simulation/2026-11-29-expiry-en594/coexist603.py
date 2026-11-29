"""EN603: synthetic shared-wallet preservation checks on the shared engine. No market row is read.

EN602 qualified no auxiliary, so no real combined book is run. "Parent first"
means: at one decision clock the parent's cue is used if it has one.

    python -B coexist603.py <new-output.json>
"""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory

import common594 as C
import benchmark as B
import entries594 as E
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, simulate
from docs.research.simulation.expiry_replay.bars import BarSession, BarTape
from docs.research.simulation.expiry_replay.capital import Ledger
from docs.research.simulation.expiry_replay.engine import Settings, reserve
from docs.research.simulation.expiry_replay.evidence import File, Tariff
from docs.research.simulation.expiry_replay.workflow import RESEARCH, digest

TARIFF = Tariff(2360, .0005, .0015, 65, "synthetic")
DAY = "2030-01-01"


def build(path, call, put):
    """call/put(start_minute) -> (open, close) or None for no bar. Index flat at 20,000."""
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("CREATE TABLE candles(kind TEXT, underlying TEXT, expiry TEXT, strike REAL, opt TEXT,"
                     " interval TEXT, datetime TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL)")
        for start in range(555, 914):
            stamp = f"{DAY} {start // 60:02d}:{start % 60:02d}:00"
            for kind, strike, side, quote in (("index", 0, "", (20_000.0, 20_000.0)),
                                              ("option", 20_100, "CE", call(start)),
                                              ("option", 19_900, "PE", put(start))):
                if quote is None:
                    continue
                opened, close = quote
                conn.execute("INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                             (kind, "NIFTY", DAY if side else "", strike, side, "1minute", stamp,
                              opened, max(opened, close), min(opened, close), close, 100))


def book(path, parent, auxiliary, window=(780, 900)):
    """One shared FIFO wallet. parent/auxiliary: {minute: side}. The auxiliary buys calls, the parent puts."""
    spec = BarSession(DAY, "NIFTY", 65, 5, "synthetic", 60, 0, None, E.calendar(*window), TARIFF,
                      File(path, digest(path)))
    tape = BarTape(spec)

    def enter(view):
        for label, cues in (("parent", parent), ("auxiliary", auxiliary)):      # parent first on a tie
            side = cues.get(view.clock // 60)
            if side:
                intent = B.choose(view, label, side, E.ALLOWANCE, TARIFF, 200)
                if intent:
                    return intent
        return None

    settings, rules = Settings(.25, ttl=60), BarRules(60, 1)
    result = simulate(tape, settings, rules, enter, period=60)
    audit_bars(tape, settings, rules, result)
    return result


def parent_funding(result):
    return [(o["decision"] // 60, o["side"], o["premium"]) for o in result["orders"]
            if next(a for a in result["trace"] if a["key"] == o["key"])["label"] == "parent"]


def flat(price):
    return lambda start: (price, price)


def falling(price, after, to):
    return lambda start: (price, price) if start <= after else (to, to)


def scenarios(folder):
    rich_put = flat(140.0)                       # one lot needs almost the whole Rs 10,000
    cases = []

    def case(name, call, put, parent, auxiliary, note, unchanged, auxiliary_loses=False):
        path = Path(folder) / f"{len(cases)}.sqlite"
        build(path, call, put)
        alone = book(path, parent, {})
        both = book(path, parent, auxiliary)
        aux_orders = [o for o in both["orders"] if next(a for a in both["trace"] if a["key"] == o["key"])["label"]
                      == "auxiliary"]
        same = parent_funding(alone) == parent_funding(both)
        sold = [o for o in aux_orders if o["side"] == "SELL"]
        lost = bool(sold) and sum((1 if o["side"] == "SELL" else -1) * o["premium"] - o["fees"] for o in aux_orders) < 0
        if same != unchanged or (auxiliary_loses and not lost) or not alone["orders"]:
            raise ValueError(f"Synthetic case did not behave as stated: {name}")
        cases.append(dict(case=name, what_it_shows=note, auxiliary_realized_a_loss=lost,
                          parent_alone=dict(parent_orders=parent_funding(alone), net=alone["realized_net"]),
                          shared=dict(parent_orders=parent_funding(both), auxiliary_orders=len(aux_orders),
                                      net=both["realized_net"], refusals=both["attempts"],
                                      attempts=len(both["trace"]), open_lots=both["open_lots"]),
                          parent_orders_unchanged=same))

    case("early_auxiliary_loss_then_full_size_parent", falling(10.0, 801, 5.0), rich_put,
         {830: -1}, {800: 1}, "A small auxiliary loss leaves too little allowance for a parent needing nearly all of it",
         unchanged=False, auxiliary_loses=True)
    case("early_auxiliary_loss_then_small_parent", falling(10.0, 801, 5.0), flat(20.0),
         {830: -1}, {800: 1}, "The same loss displaces nothing when the parent is small",
         unchanged=True, auxiliary_loses=True)
    case("late_parent_after_auxiliary_loss", falling(10.0, 801, 5.0), rich_put,
         {899: -1}, {800: 1}, "The parent's last possible minute is affected the same way",
         unchanged=False, auxiliary_loses=True)
    case("parent_while_auxiliary_open", flat(10.0), flat(20.0), {803: -1}, {800: 1},
         "One campaign slot: the parent cue is lost while the auxiliary is held", unchanged=False)
    case("auxiliary_sale_pending", lambda s: (10.0, 10.0) if s <= 801 else (None if s < 850 else (10.0, 10.0)),
         flat(20.0), {830: -1}, {800: 1}, "An unfilled sale keeps the slot until a later trade exists", unchanged=False)
    case("auxiliary_market_unavailable", lambda s: (10.0, 10.0) if s <= 801 else None, flat(20.0),
         {830: -1}, {800: 1}, "A position that can never be sold blocks every later parent order", unchanged=False)
    case("six_auxiliary_nonfills", lambda s: (20.0, 10.0), flat(20.0), {830: -1},
         {m: 1 for m in range(790, 802, 2)}, "Unfilled auxiliary orders spend the six shared buy intents",
         unchanged=False)
    case("same_minute_tie", flat(10.0), flat(20.0), {800: -1}, {800: 1},
         "At one decision minute the parent's cue is taken", unchanged=True)
    case("no_auxiliary_cue", flat(10.0), flat(20.0), {800: -1}, {},
         "Control: without auxiliary cues the shared book is the parent book", unchanged=True)
    return cases


def ledger_checks():
    """Partial sales and strict reservation, which one-lot trade bars cannot express."""
    def bank():
        return Ledger(3_000_000, E.ALLOWANCE, "FIFO_LOT", 1, TARIFF.fixed, TARIFF.label, "NIFTY")

    def can(wallet, campaign, premium_paise):
        return bool(wallet.can_buy(campaign, 1, reserve(1, premium_paise, TARIFF)))

    partial = bank()
    partial.record("buy_intent", "B1", "1", 2, reserve(1, 1000, TARIFF))
    partial.record("buy_fill", "B1", 2, 2 * 1000 * 65, TARIFF.all(2 * 1000 * 65, True))
    partial.record("sell_intent", "S1", "1", 1)
    gross = 500 * 65
    partial.record("sell_fill", "S1", 1, gross, TARIFF.variable(gross, False), TARIFF.fixed)
    after_partial = can(partial, "2", 1000)
    strict = bank()
    whole = E.ALLOWANCE - TARIFF.fixed                         # reserve the largest parent ticket the rules admit
    strict.record("buy_intent", "HOLD", "parent-reservation", 1, whole)
    if after_partial or can(strict, "aux", 5):
        raise ValueError("Ledger check did not behave as stated")
    return dict(partial_auxiliary_sale=dict(parent_can_open_second_campaign=after_partial,
                                            amounts=partial.amounts()),
                strict_reservation=dict(auxiliary_can_buy_cheapest_lot=can(strict, "aux", 5),
                                        amounts=strict.amounts(),
                                        meaning="Reserving the parent's full allowance leaves the auxiliary nothing"))


def main(target):
    with TemporaryDirectory(dir=RESEARCH) as folder:
        cases = scenarios(folder)
    receipt = dict(family="EN603", stage="SYNTHETIC ONLY: no auxiliary qualified, so no real combined book",
                   wallet="Rs 30,000 own cash; Rs 10,000 shared session allowance; one open campaign; six buy intents",
                   cases=cases, ledger=ledger_checks(),
                   changed_parent_orders=[c["case"] for c in cases if not c["parent_orders_unchanged"]])
    C.write_new(Path(target), receipt)
    for c in cases:
        print(f"{c['case']:45} parent unchanged {c['parent_orders_unchanged']}  refusals {c['shared']['refusals']}")
    print("ledger: parent after partial sale", receipt["ledger"]["partial_auxiliary_sale"]["parent_can_open_second_campaign"],
          "| auxiliary under strict reservation", receipt["ledger"]["strict_reservation"]["auxiliary_can_buy_cheapest_lot"])


if __name__ == "__main__":
    main(sys.argv[1])

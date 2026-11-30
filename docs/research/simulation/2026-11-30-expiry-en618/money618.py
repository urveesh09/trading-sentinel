"""Books, per-cue dispositions and the registered rules for EN618 and EN619.

Money is the prompt-fill lane: `money606.entry` with the cue's strike forced and
`promptfill.score(..., "PROMPT", ticks)`. All money is integer paise.
"""
from collections import Counter
from dataclasses import replace
from math import floor

import money606 as MONEY
import promptfill as PF
import study604 as S
from docs.research.simulation.expiry_replay.bars import BarView
from docs.research.simulation.expiry_replay.engine import reserve

SIDES = ("CHOSEN", "OPPOSITE")
YEARS_JUDGED = ("2025", "2026")          # 2024 is reported only
BUSY = ("POSITION_OPEN", "COOLDOWN", "UNFILLED_BUY_WAIT")
GATE = dict(SENSEX=dict(trades=40, funded_dates=20), NIFTY=dict(trades=20, funded_dates=1))
ALLOWANCE = 1_000_000


def other(right):
    return "PE" if right == "CE" else "CE"


def rows(events, side):
    for e in events:
        if e["right"] != ("CE" if e["side"] == 1 else "PE"):
            raise ValueError("A cue's right does not match its side")
    if side == "CHOSEN":
        return [dict(e) for e in events]
    return [dict(e, side=-e["side"], right=other(e["right"])) for e in events]


def policy(tape, events, side):
    """C7: the cue's own strike; its right for CHOSEN, the other right for OPPOSITE."""
    name = "CROSS_OPEN" if side == "CHOSEN" else "CROSS_OPPOSITE"
    return MONEY.entry(tape, name, rows(events, side))


def check_wiring(tape, events, side, book):
    """Every buy attempt is the cue's strike, with its right (CHOSEN) or the other (OPPOSITE)."""
    cue = {e["clock"]: e for e in events}
    for attempt in book["trace"]:
        e, meta = cue[attempt["decision"]], tape.options[attempt["token"]]
        wanted = e["right"] if side == "CHOSEN" else other(e["right"])
        if (float(meta["strike"]), meta["type"]) != (float(e["strike"]), wanted):
            raise AssertionError(f"A buy is not the cue's contract: {side} {attempt['decision']}")
    return len(book["trace"])


def whole_book(tape, events, side, ticks):
    """One day, one account, every cue of the list, in time order."""
    book = PF.score(tape, policy(tape, events, side), "PROMPT", ticks)
    check_wiring(tape, events, side, book)
    return book


def contract_status(tape, event):
    """Why the policy can or cannot buy this cue, from bars ended by the cue second."""
    view = BarView(tape, event["clock"], 60, True)
    tokens = [t for t, m in view.options.items()
              if m["type"] == event["right"] and m["strike"] == event["strike"]]
    if not tokens:
        return "NO_CONTRACT_ON_TAPE"
    bar = view.latest(tokens[0])
    if bar is None:
        return "NO_BAR"
    if bar.volume is None or bar.volume <= 0:
        return "NO_VOLUME"
    if not 0 <= view.clock - (bar.observed_end + tape.spec.availability_lag) < 60:
        return "STALE_BAR"
    limit = floor(bar.close * 108 / view.tick + 1e-8) * view.tick
    if limit <= 0:
        return "ZERO_CEILING"
    if reserve(1, limit, tape.spec.tariff) > ALLOWANCE:
        return "ABOVE_DAY_ALLOWANCE"
    return "USABLE"


def dispositions(tape, events, side, book):
    """{decision second: what happened} for one account, checked against the engine's counters."""
    enter = policy(tape, events, side)
    calendar, cooldown = tape.spec.calendar, PF.SETTINGS.cooldown
    attempts = {a["decision"]: a for a in book["trace"]}
    sales = {o["key"]: o for o in book["orders"] if o["side"] == "SELL"}
    out = {}
    for e in sorted(events, key=lambda e: e["clock"]):
        clock = e["clock"]
        prior = [a for a in book["trace"] if a["decision"] < clock]
        last = prior[-1] if prior else None
        held = last is not None and last["result"] == "FUNDED"
        if not calendar.entry_open <= clock < calendar.entry_end:
            label = "OUTSIDE_WINDOW"
        elif clock in attempts:
            label = "BOUGHT" if attempts[clock]["result"] == "FUNDED" else "UNFILLED"
        elif held and last["key"] not in sales:
            label = "AFTER_UNSOLD_LOT"
        elif enter(BarView(tape, clock, 60, True)) is None:
            label = "NO_USABLE_CONTRACT"
        elif len(prior) >= PF.SETTINGS.max_intents:
            label = "SIX_ATTEMPTS"
        elif held and clock < sales[last["key"]]["proxy_open"]:
            label = "POSITION_OPEN"
        elif held and clock < sales[last["key"]]["proxy_open"] + cooldown:
            label = "COOLDOWN"
        elif last is not None and not held and clock < last["ttl"]:
            label = "UNFILLED_BUY_WAIT"
        else:
            label = "CASH_OR_DAY_ALLOWANCE"
        out[clock] = label
    counted, engine = Counter(out.values()), Counter(book["attempts"])
    unsold = any(a["result"] == "FUNDED" and a["key"] not in sales for a in book["trace"])
    if (sum(counted[k] for k in BUSY) != engine["BUSY_COOLDOWN_OR_PRIOR_ANCHOR"]
            or counted["CASH_OR_DAY_ALLOWANCE"] != engine["SIZE_CASH_OR_LIMIT"]
            or counted["UNFILLED"] != engine["ENTRY_NONFILL"]
            or engine["NO_FRESH_COMPLETED_OPTION_BAR"] or engine["NO_ENTRY_HEADROOM"]
            or engine["UNRESOLVED_EXIT"] != int(unsold)):
        raise AssertionError(f"Cue labels disagree with the engine: {dict(counted)} {dict(engine)}")
    return out


def drawdown(daily):
    """Largest fall of the running sum of daily results, in date order, starting at zero."""
    running = peak = worst = 0
    for day in sorted(daily):
        running += daily[day]
        peak = max(peak, running)
        worst = max(worst, peak - running)
    return worst


def summarize(books, labels):
    """books/labels: {day: ...} for one list, side and tick level, every roster date."""
    years = sorted({d[:4] for d in books})
    out = PF.summarize(books, years)
    daily = {day: sum(r["net"] for r in PF.trades_of(book)) for day, book in books.items()}
    out["max_drawdown"] = drawdown(daily)
    out["cue_dispositions"] = dict(sorted(Counter(x for day in labels.values() for x in day.values()).items()))
    return out


def bought(tape, events, book):
    """One row per bought lot, joined to the cue it came from."""
    cue = {e["clock"]: e for e in events}
    out = []
    for trade in PF.trades_of(book):
        buy, sale = trade["buy"], trade["sell"]
        e = cue[buy["decision"]]
        meta = tape.options[buy["token"]]
        out.append(dict(clock=buy["decision"], contract=f"{meta['strike']:g}-{meta['type']}",
                        cue_strike=float(e["strike"]), cue_right=e["right"], net=trade["net"],
                        premium=buy["premium"], exit=None if sale is None else sale["reason"],
                        **({"class": e["class"]} if "class" in e else {})))
    return out


def pass_rule(row, edge):
    """The plan's PASS for a priced development lead, on the mark book."""
    years = {y: row["by_year"].get(y, {}).get("net", 0) for y in YEARS_JUDGED}
    checks = dict(net_positive=row["net"] > 0,
                  positive_2025=years["2025"] > 0, positive_2026=years["2026"] > 0,
                  without_best_two_positive=row["net_without_best_two"] > 0,
                  ten_trades_on_three_dates=row["trades"] >= 10 and row["funded_dates"] >= 3,
                  direction_edge_positive=edge["edge_per_pair"] is not None and edge["edge_per_pair"] > 0)
    return dict(verdict="PASS" if all(checks.values()) else "FAIL", checks=checks)


def lead_rule(index, added_row, added_edge, lattice_net, base_net):
    """EN619 (C6): the added trades alone must pass, and the lattice must beat CROSS13."""
    gate = all(added_row[k] >= v for k, v in GATE[index].items())
    rule = pass_rule(added_row, added_edge)
    beats = lattice_net > base_net
    verdict = "GATE_NOT_MET" if not gate else "LEAD" if rule["verdict"] == "PASS" and beats else "NOT_A_LEAD"
    return dict(verdict=verdict, gate_met=gate, pass_rule=rule, lattice_net=lattice_net, cross13_net=base_net,
                lattice_beats_cross13=beats, falsified_added_net_not_positive=added_row["net"] <= 0)


class Source:
    """The interface `score615.score_list`, `run_null` and `causal615.check_list` expect."""

    def __init__(self, cues):          # {(list name, index): {day: [events]}}
        self.cues, self._tapes = cues, {}

    def tape(self, arm, index, day):
        if (index, day) not in self._tapes:
            self._tapes[index, day] = S.make_tape(index, day)      # checks the exposed roster
        return self._tapes[index, day]

    def all_cues(self, arm, index):
        return [(day, e["clock"], e["side"]) for day, events in sorted(self.cues[arm, index].items())
                for e in sorted(events, key=lambda e: e["clock"])]

    def enter(self, arm, side, index, day):
        return policy(self.tape(arm, index, day), self.cues[arm, index].get(day, []), side)


def old_reserve(panel_tape, event, lot):
    """C9, report only: cross608's own Rs 1,250 test (one lot at the modelled ask, all in) at `lot`."""
    L4 = S.M.data8.L7.L4
    spec = replace(L4.spec_of(panel_tape), lot=lot)
    return L4.reserve(spec, L4.ask_of(event["mark"]), 1)

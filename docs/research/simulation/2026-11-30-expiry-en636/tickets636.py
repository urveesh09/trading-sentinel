"""EN636 tickets: every eligible random-batting ticket of every kept date, priced by the shared engine.

A ticket is one purchase (date, decision clock 15:00 ... 15:25, option) held to cash settlement, with a fresh
Rs 30,000 wallet and the Rs 10,000 allowance, run through `bar_replay.simulate` with `cash_settle` and checked by
`audit_bars`. Each is run at three mark sizes (6, 12, 24 ticks) and two exits (settle; or sell at the first later
bar whose close less the exit mark is at least twice the entry price). The 2,000 seeded runs are then draws from
this table, which is exact because one ticket per index per expiry is bought with its own wallet.
Eligibility (PROPOSAL EN636, AMENDMENT A2.6): the option's bar that ended at the decision clock traded;
R-CHEAP: out of the money against the last completed index close, decision close Rs 0.50-10; R-ATM: the listed
strike nearest the index (lower strike on a tie), any price. A ticket must also be fillable (see summarise).
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data636 as D  # noqa: E402
import est636 as E  # noqa: E402
import policy638 as P  # noqa: E402
from docs.research.simulation.expiry_replay.audit import audit_bars  # noqa: E402
from docs.research.simulation.expiry_replay.bar_replay import BarRules, simulate  # noqa: E402
from docs.research.simulation.expiry_replay.bars import BarTape, BarView  # noqa: E402
from docs.research.simulation.expiry_replay.engine import Intent, Settings  # noqa: E402

MARKS = {"1x": 6, "2x": 12, "4x": 24}
EXITS = ("hold", "two_x")
CLOCKS = range(0, 26)                     # 15:00 ... 15:25
CHEAP = (0.50, 10.0)
CFG = Settings(0, hold=3600, ttl=60, stop_percent=100, target_percent=None)


def two_x_factory(mark_ticks):
    """Sell at the first later bar whose close less the exit mark is at least twice the entry price."""
    def factory(entry_view, position):
        token = position.intent.token
        entry = position.premium / position.units               # paise per unit actually paid

        def check(view, sale_value):
            bar = P.fresh(view, token)
            if bar is None:
                return None
            return "TWO_X" if bar.close * 100 - mark_ticks * view.tick >= 2 * entry else None
        return check
    return factory


def run_ticket(tape, clock, token, mark, exit_kind, ceiling):
    rules = BarRules(60, mark, cash_settle=True, one_position=True)
    enter = lambda view: Intent(token, ceiling, "ticket") if view.clock == clock else None   # noqa: E731
    kw = dict(filled_exit_policy=two_x_factory(mark)) if exit_kind == "two_x" else {}
    row = simulate(tape, CFG, rules, enter, period=60, **kw)
    audit_bars(tape, CFG, rules, row)
    return row


def summarise(row):
    """What a reader needs from one ticket's book, in paise."""
    if not row["orders"]:
        return dict(filled=False)
    buy, out = row["orders"]
    return dict(filled=True, buy_open=buy["proxy_open"], premium=buy["premium"], buy_fee=buy["fees"],
                out=out["side"], out_gross=out["premium"], out_fee=out["fees"], reason=out["reason"],
                net=row["realized_net"], cash=row["cash"])


def eligible(view, model):
    """Tickets a random batter could draw at this clock: [(arm flags, token, meta, bar close, index close)]."""
    spot = view.latest(view.spot)
    if spot is None:
        return []
    index = spot.close
    fresh = {}
    for token, meta in view.options.items():
        bar = P.fresh(view, token)
        if bar is not None:
            fresh[token] = (meta, bar)
    out = []
    for token, (meta, bar) in fresh.items():
        cheap = (CHEAP[0] <= bar.close <= CHEAP[1]
                 and (meta["strike"] > index if meta["type"] == "CE" else meta["strike"] < index))
        out.append([token, meta, bar, cheap])
    listed = {}
    for token, meta in view.options.items():
        listed.setdefault(meta["type"], []).append(meta["strike"])
    atm = {side: min(strikes, key=lambda k: (abs(k - index), k)) for side, strikes in listed.items()}
    result = []
    for token, meta, bar, cheap in out:
        is_atm = meta["strike"] == atm.get(meta["type"])
        if cheap or is_atm:
            result.append(dict(token=token, strike=meta["strike"], right=meta["type"], close=bar.close,
                               cheap=cheap, atm=is_atm, index=index))
    return result


def enumerate_date(date, model, check=True):
    spec = D.session(date)
    tape = BarTape(spec)
    ceiling = P.ceiling(spec)
    tickets = []
    for t in CLOCKS:
        clock = 54000 + 60 * t
        view = BarView(tape, clock, 60, True)
        st = P.index_state(view, t) if t >= 1 else None
        if st is not None:
            m, sd = model.mean_sd(st)
        for c in eligible(view, model):
            ticket = dict(date=date, t=t, **{k: c[k] for k in ("strike", "right", "close", "cheap", "atm", "index")})
            if st is not None:
                fv, p = E.fair_value(c["right"], c["strike"], m, sd)
                ticket.update(fv=fv, p_itm=p)
            ticket["runs"] = {}
            for mark_name, mark in MARKS.items():
                for exit_kind in EXITS:
                    ticket["runs"][f"{mark_name}/{exit_kind}"] = summarise(
                        run_ticket(tape, clock, c["token"], mark, exit_kind, ceiling))
            tickets.append(ticket)
    return dict(date=date, lot=spec.lot_units, settlement=spec.settlement.price_paise, ceiling=ceiling,
                tickets=tickets)


def main(out, dates=None):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    fit = json.loads((HERE / "fit636.json").read_text(encoding="utf-8"))
    model = E.Model(**fit["model"])
    dates = dates or D.kept()
    days = [enumerate_date(d, model) for d in dates]
    out.write_text(json.dumps(dict(model=fit["model"], dates=days)), encoding="utf-8", newline="\n")
    n = sum(len(d["tickets"]) for d in days)
    print(len(days), "dates", n, "tickets")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or None)

"""EN644: where does E03.2's one-minute post-cue dip come from (index, future, option, or only decay)?

    python -B en644.py <out.json>     # needs freeze644.json committed first (checked)

Used NIFTY dates only (EN584's 76). Rules: AMENDMENT.md A1-A2 in the plan folder, freeze644.json here.
Lanes (shared bar engine): A at once, B1 one minute later (EN584's lane), B2 two minutes later (same cue, same contract,
re-issued at T+60 with a fresh quote, AMENDMENT A1). Money rows are a description; routing uses the index.
"""
from collections import defaultdict
from math import floor
from pathlib import Path
from statistics import median
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
for p in (str(REPO), str(HERE.parent / "2026-11-29-expiry-en584"), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import common643 as C  # noqa: E402

FEE_RUPEES = 23.60            # one order's brokerage with GST: the "useful size" bar
SHARE_DIP, SHARE_OPTION_ONLY = 0.60, 0.55
FLOOR_BP = 0.5
DRAWS, SEED = 20, 644
FIRST_DRAW, LAST_DRAW = 13 * 3600, 14 * 3600 + 57 * 60
REACH = 200


# ----------------------------------------------------------------------------- pure rules (tested without data)
def route(d1_values):
    """INDEX_DIP / OPTION_ONLY / MIXED from the index one-minute move after each cue (basis points, direction applied)."""
    if not d1_values:
        return dict(verdict="MIXED", share_negative=None, median=None, cues=0)
    share = sum(v < 0 for v in d1_values) / len(d1_values)
    mid = median(d1_values)
    if share >= SHARE_DIP and mid < 0:
        verdict = "INDEX_DIP"
    elif share < SHARE_OPTION_ONLY:
        verdict = "OPTION_ONLY"
    else:
        verdict = "MIXED"
    return dict(verdict=verdict, share_negative=share, median=mid, cues=len(d1_values))


def decay_only(cue_rupees, baseline_rupees):
    """The cue dip in rupees per lot is no larger than the random-minute median plus one order's brokerage."""
    if not cue_rupees or not baseline_rupees:
        return None
    return median(cue_rupees) <= median(baseline_rupees) + FEE_RUPEES


def ols(xs, ys):
    """Slope and intercept of y on x (needs 2 points and a spread in x), else None."""
    if len(xs) < 2 or max(xs) == min(xs):
        return None
    x, y = np.asarray(xs, float), np.asarray(ys, float)
    slope = float(((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum())
    return slope, float(y.mean() - slope * x.mean())


def useful_size(retrace_points, opt_rupees, units, closes):
    """The index dip, in basis points, whose option value equals one order's brokerage (floor 0.5 bp).

    x = retrace points x units, y = option dip in rupees per lot (matched cues); slope s is delta-like.
    """
    xs = [p * u for p, u in zip(retrace_points, units)]
    fit = ols(xs, opt_rupees)
    if fit is None or fit[0] <= 0:
        return dict(bp=FLOOR_BP, slope=None if fit is None else fit[0], floor_used=True,
                    note="slope not positive or too few points: the floor is used")
    slope = fit[0]
    points = FEE_RUPEES / (slope * median(units))
    bp = points / median(closes) * 1e4
    return dict(bp=max(bp, FLOOR_BP), raw_bp=bp, slope=slope, intercept=fit[1], points=points,
                floor_used=bp < FLOOR_BP, warning_slope_above_one=slope > 1)


def d_measures(direction, c0, c1, c2):
    """One- and two-bar move after the cue in basis points of c0 (negative = it went back against the cue)."""
    return dict(d1=direction * (c1 - c0) / c0 * 1e4, d2=direction * (c2 - c0) / c0 * 1e4)


def fill_per_unit(order):
    return order["premium"] / order["units"]


def trade_net(buy, sell):
    cost = buy["premium"] + buy["fees"]
    return (sell["premium"] - sell["fees"] if sell else 0) - cost


def lane_trades(book, shift):
    """{cue clock: (buy, sell or None)} for one lane. A buy decided `shift` seconds after its cue belongs to that cue."""
    sells = {o["key"]: o for o in book["orders"] if o["side"] == "SELL"}
    return {o["decision"] - shift: (o, sells.get(o["key"])) for o in book["orders"] if o["side"] == "BUY"}


def compare(lane_x, lane_y, tick_paise):
    """Per cue bought in both lanes on the same contract: fill difference x minus y (positive = y was cheaper)."""
    rows = {}
    for cue, (bx, sx) in lane_x.items():
        if cue in lane_y and lane_y[cue][0]["token"] == bx["token"]:
            by, sy = lane_y[cue]
            diff = fill_per_unit(bx) - fill_per_unit(by)
            rows[cue] = dict(ticks=diff / tick_paise, rupees_per_lot=diff * bx["units"] / 100, units=bx["units"],
                             token=bx["token"], x_open=bx["proxy_open"], y_open=by["proxy_open"],
                             net_x=trade_net(bx, sx), net_y=trade_net(by, sy), sold=(sx is not None, sy is not None))
    return rows


def draw_clocks(rng, n=DRAWS):
    return [int(c) for c in rng.choice(np.arange(FIRST_DRAW, LAST_DRAW + 1, 60), size=n, replace=False)]


# ----------------------------------------------------------------------------- engine side
def engine():
    import benchmark as B
    from docs.research.simulation.expiry_replay.audit import audit_bars
    from docs.research.simulation.expiry_replay.bar_replay import BarRules, simulate
    from docs.research.simulation.expiry_replay.bars import BarTape
    from docs.research.simulation.expiry_replay.engine import Intent, Settings, reserve
    return B, audit_bars, BarRules, simulate, BarTape, Intent, Settings, reserve


def late_policy(tape, source, cues, B, Intent, reserve):
    """Lane B2: E03.2's picker chooses at the cue; the same contract is re-issued one minute later with a fresh quote."""
    by_clock = dict(cues)
    waiting = {}
    tariff = tape.spec.tariff

    def enter(view):
        held = waiting.pop(view.clock, None)
        direction = by_clock.get(view.clock)
        if direction:
            first = B.choose(view, source, direction, 1_000_000, tariff, REACH)
            if first is not None:
                waiting.setdefault(view.clock + 60, (first.token, direction))
        if held is None:
            return None
        token, direction = held
        bar, spot = view.latest(token), view.latest(view.spot)
        if bar is None or spot is None or bar.end != view.clock or spot.end != view.clock \
                or bar.volume is None or bar.volume <= 0:
            return None                                       # a stale quote is not chased
        limit = floor(bar.close * 108 / view.tick + 1e-8) * view.tick
        if limit <= 0 or reserve(1, limit, tariff) > 1_000_000:
            return None
        return Intent(token, limit, source, direction=direction, entry_deadline=B.CALENDAR.entry_end)
    return enter


def run_lanes(tape, cues, source="E03.2_RAW"):
    """Books of lanes A, B1, B2 for one date and one set of cues, each audited."""
    B, audit_bars, BarRules, simulate, _, Intent, Settings, reserve = engine()
    out = {}
    for name, settings, rules, enter in (
            ("A", Settings(0, ttl=60), BarRules(60, 1, fill_at_decision_open=True), B.policy(tape, source, cues)),
            ("B1", Settings(.25, ttl=60), BarRules(60, 1), B.policy(tape, source, cues)),
            ("B2", Settings(.25, ttl=60), BarRules(60, 1), late_policy(tape, source, cues, B, Intent, reserve))):
        book = simulate(tape, settings, rules, enter, period=60)
        audit_bars(tape, settings, rules, book)
        out[name] = book
    return out


def make_tape(day, row):
    B, _, _, _, BarTape, _, _, _ = engine()
    cov = C.coverage("NIFTY")
    return BarTape(B.dated_spec("NIFTY", day, cov[day], B.LOCAL / "benchmark-minute" / f"NIFTY-{day}.sqlite",
                                row["database_sha256"]))


# ----------------------------------------------------------------------------- index and future closes
def index_closes(day):
    import sqlite3
    path = C.EN584 / "_local/benchmark-minute" / f"NIFTY-{day}.sqlite"
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        return {int(h) * 3600 + int(m) * 60: c for h, m, c in
                ((r[0][11:13], r[0][14:16], r[1]) for r in conn.execute(
                    "SELECT datetime, close FROM candles WHERE kind='index' AND interval='1minute'"))}


def future_closes(hist, day):
    row = hist.execute("SELECT MIN(expiry) FROM candles WHERE kind='future' AND underlying='NIFTY' AND interval='1minute' "
                       "AND substr(datetime,1,10)=? AND expiry>=?", (day, day)).fetchone()
    if not row or row[0] is None:
        return {}
    return {int(r[0][11:13]) * 3600 + int(r[0][14:16]) * 60: r[1] for r in hist.execute(
        "SELECT datetime, close FROM candles WHERE kind='future' AND underlying='NIFTY' AND interval='1minute' "
        "AND expiry=? AND substr(datetime,1,10)=?", (row[0], day)) if r[1] and r[1] > 0}


def cue_moves(series, direction, clock):
    c0, c1, c2 = (series.get(clock - 60), series.get(clock), series.get(clock + 60))
    if None in (c0, c1, c2):
        return None
    return d_measures(direction, c0, c1, c2)


def spread(values):
    values = sorted(values)
    return dict(n=len(values), median=median(values) if values else None,
                mean=sum(values) / len(values) if values else None,
                share_positive=sum(v > 0 for v in values) / len(values) if values else None)


# ----------------------------------------------------------------------------- the run
FREEZE = HERE / "freeze644.json"


def same_as_saved(day, books):
    """Lanes A and B1 rebuilt here must equal the saved audited books order for order."""
    a_saved = C.pf_book("NIFTY", day, "E032|CHOSEN|PROMPT|1")["orders"]
    b_saved = C.en584_book("NIFTY", day, "E03.2_RAW|0.25|1|0|0")["orders"]
    a_new = [{k: v for k, v in o.items()} for o in books["A"]["orders"]]
    a_saved = [{k: v for k, v in o.items() if k != "contract"} for o in a_saved]
    return a_new == a_saved and books["B1"]["orders"] == b_saved


def run():
    C.check_freeze(FREEZE)
    cues_by_day = {d: [tuple(c) for c in C.counts("NIFTY")[d]["clocks"]["E03.2_RAW"]] for d in C.used_days("NIFTY")}
    rng = np.random.default_rng(SEED)
    hist = C.history()
    cue_rows, base_rows, parity, lane_books = [], [], defaultdict(list), {}
    for day in C.used_days("NIFTY"):
        row = C.counts("NIFTY")[day]
        tape = make_tape(day, row)
        tick = tape.spec.tick_paise
        cues = cues_by_day[day]
        idx, fut = index_closes(day), future_closes(hist, day)
        books = run_lanes(tape, cues)
        lane_books[day] = books
        if not same_as_saved(day, books):
            raise AssertionError(f"Lane A or B1 differs from the saved book on {day}")
        for lane, shift in (("A", 0), ("B1", 0), ("B2", 60)):
            for buy, _ in list(lane_trades(books[lane], shift).values())[:2]:
                if len(parity[lane]) < 4:
                    parity[lane].append(dict(day=day, proxy_open_minus_decision=buy["proxy_open"] - buy["decision"],
                                             proxy_open_minus_cue=buy["proxy_open"] - (buy["decision"] - shift)))
        a, b1, b2 = (lane_trades(books[k], s) for k, s in (("A", 0), ("B1", 0), ("B2", 60)))
        o1, o2 = compare(a, b1, tick), compare(a, b2, tick)
        for clock, direction in cues:
            rec = dict(day=day, clock=clock, direction=direction, side="CALL" if direction > 0 else "PUT",
                       index=cue_moves(idx, direction, clock), future=cue_moves(fut, direction, clock),
                       retrace_points=-direction * (idx[clock] - idx[clock - 60]) if clock in idx and clock - 60 in idx else None,
                       close0=idx.get(clock - 60), bought=dict(A=clock in a, B1=clock in b1, B2=clock in b2))
            rec["opt1"], rec["opt2"] = o1.get(clock), o2.get(clock)
            cue_rows.append(rec)
        # decay baseline: random minutes, E03.2's picker on the side of the date's first cue
        clocks = draw_clocks(rng)
        side = cues[0][1] if cues else int(rng.choice([-1, 1]))
        for clock in clocks:
            b = run_lanes(tape, [(clock, side)], source="BASELINE")
            ba, bb1, bb2 = (lane_trades(b[k], s) for k, s in (("A", 0), ("B1", 0), ("B2", 60)))
            c1, c2 = compare(ba, bb1, tick), compare(ba, bb2, tick)
            base_rows.append(dict(day=day, clock=clock, side=side, picked=bool(ba or bb1 or bb2),
                                  bought=dict(A=clock in ba, B1=clock in bb1, B2=clock in bb2),
                                  opt1=c1.get(clock), opt2=c2.get(clock)))
    return cue_rows, base_rows, dict(parity), lane_books


def summarise(cue_rows, base_rows, parity):
    d1 = [r["index"]["d1"] for r in cue_rows if r["index"]]
    routing = route(d1)
    m1 = [r["opt1"] for r in cue_rows if r["opt1"]]
    m2 = [r["opt2"] for r in cue_rows if r["opt2"]]
    b1 = [r["opt1"] for r in base_rows if r["opt1"]]
    b2 = [r["opt2"] for r in base_rows if r["opt2"]]
    size = useful_size([r["retrace_points"] for r in cue_rows if r["opt1"] and r["retrace_points"] is not None],
                       [r["opt1"]["rupees_per_lot"] for r in cue_rows if r["opt1"] and r["retrace_points"] is not None],
                       [r["opt1"]["units"] for r in cue_rows if r["opt1"] and r["retrace_points"] is not None],
                       [r["close0"] for r in cue_rows if r["close0"]])
    by_year = {}
    for y in sorted({r["day"][:4] for r in cue_rows}):
        yr = [r for r in cue_rows if r["day"][:4] == y]
        by_year[y] = dict(cues=len(yr), index_d1=spread([r["index"]["d1"] for r in yr if r["index"]]),
                          opt1_rupees=spread([r["opt1"]["rupees_per_lot"] for r in yr if r["opt1"]]),
                          money_b1_minus_a=sum(r["opt1"]["net_y"] - r["opt1"]["net_x"] for r in yr if r["opt1"]) / 100)
    by_side = {s: dict(cues=sum(r["side"] == s for r in cue_rows),
                       index_d1=spread([r["index"]["d1"] for r in cue_rows if r["index"] and r["side"] == s]),
                       opt1_rupees=spread([r["opt1"]["rupees_per_lot"] for r in cue_rows if r["opt1"] and r["side"] == s]))
               for s in ("CALL", "PUT")}
    return dict(
        cues=len(cue_rows), dates_with_cue=len({r["day"] for r in cue_rows}),
        routing=routing, index_d1=spread(d1), index_d2=spread([r["index"]["d2"] for r in cue_rows if r["index"]]),
        future_d1=spread([r["future"]["d1"] for r in cue_rows if r["future"]]),
        future_d2=spread([r["future"]["d2"] for r in cue_rows if r["future"]]),
        bought=dict(A=sum(r["bought"]["A"] for r in cue_rows), B1=sum(r["bought"]["B1"] for r in cue_rows),
                    B2=sum(r["bought"]["B2"] for r in cue_rows)),
        matched_opt1=len(m1), matched_opt2=len(m2),
        cue_opt1_ticks=spread([r["ticks"] for r in m1]), cue_opt1_rupees=spread([r["rupees_per_lot"] for r in m1]),
        cue_opt2_ticks=spread([r["ticks"] for r in m2]), cue_opt2_rupees=spread([r["rupees_per_lot"] for r in m2]),
        baseline_draws=len(base_rows), baseline_picked=sum(r["picked"] for r in base_rows),
        baseline_opt1_ticks=spread([r["ticks"] for r in b1]), baseline_opt1_rupees=spread([r["rupees_per_lot"] for r in b1]),
        baseline_opt2_ticks=spread([r["ticks"] for r in b2]), baseline_opt2_rupees=spread([r["rupees_per_lot"] for r in b2]),
        decay_only_opt1=decay_only([r["rupees_per_lot"] for r in m1], [r["rupees_per_lot"] for r in b1]),
        decay_only_opt2=decay_only([r["rupees_per_lot"] for r in m2], [r["rupees_per_lot"] for r in b2]),
        useful_size=size,
        money=dict(
            B1_minus_A_rupees=sum(r["net_y"] - r["net_x"] for r in m1) / 100,
            B2_minus_A_rupees=sum(r["net_y"] - r["net_x"] for r in m2) / 100,
            A_matched_rupees=sum(r["net_x"] for r in m1) / 100, B1_matched_rupees=sum(r["net_y"] for r in m1) / 100,
            B2_matched_rupees=sum(r["net_y"] for r in m2) / 100,
            note="whole-trade results at Rs 23.60 an order; exits run from each lane's own entry, and lane A also sells one bar sooner"),
        by_year=by_year, by_side=by_side, lane_proof=parity)


if __name__ == "__main__":
    cue_rows, base_rows, parity, lane_books = run()
    C.write_json(sys.argv[1], dict(summary=summarise(cue_rows, base_rows, parity), cues=cue_rows, baseline=base_rows))
    s = summarise(cue_rows, base_rows, parity)
    print(s["routing"], s["decay_only_opt1"], s["useful_size"]["bp"])

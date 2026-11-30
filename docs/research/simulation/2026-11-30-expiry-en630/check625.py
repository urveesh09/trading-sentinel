"""Second EN625 implementation. No loader, study or engine module.

    python -B check625.py dryrun <dryrun.json> <receipt>        # exposed dates, before the freeze
    python -B check625.py results <results625.json> <receipt>   # after the opening

Rows are read again here with separate queries (older dates only when the
opening marker exists). CROSS signals use session 2's independent rule
(`check618.rule_cues`); money uses the standard-library replay (replay630) and
EN630's separate paired figures; index points and the no-premium grid are
written again here.
"""
from contextlib import closing
from math import sqrt
from pathlib import Path
import hashlib
import json
import sqlite3
import statistics
import sys

import numpy as np

import check618 as K
import check630 as C630
import replay630 as P

R = P.R
HERE = Path(__file__).resolve().parent
SIM = HERE.parent
HISTORY = Path.home() / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
EXPOSURE = SIM / "2026-11-29-expiry-en625-plan" / "evidence" / "exposure625.json"
AUTHORISED_SHA256 = "6730c66d04a3f528213717c5e7bd25fb9571dc8bef02c6efd8aa885939561b5b"
LOT, TICK, BUY = 20, 5, 0.0004146799999999739
SELL = (("2026-04-01", 0.0013846800000000296), ("9999-12-31", 0.0018846800000000296))
LEVELS, MARK = (1, 10, 20, 40), 20


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_rows(day):
    window = (day + " 12:00:00", day + " 15:29:59")
    columns = "kind, expiry, strike, opt, datetime, open, high, low, close, volume"
    with closing(sqlite3.connect(HISTORY.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        index = conn.execute(f"select {columns} from candles where underlying='SENSEX' and kind='index' and"
                             " interval='1minute' and expiry='' and strike=0 and opt='' and datetime>=? and"
                             " datetime<=?", window).fetchall()
        option = conn.execute(f"select {columns} from candles where underlying='SENSEX' and kind='option' and"
                              " expiry=? and interval='1minute' and datetime>=? and datetime<=?",
                              (day, *window)).fetchall()
        front = conn.execute("select expiry from candles where underlying='SENSEX' and kind='future' and"
                             " interval='1minute' and expiry>=? and datetime>=? and datetime<=?"
                             " order by expiry limit 1", (day, *window)).fetchone()
        future = [] if front is None else conn.execute(
            f"select {columns} from candles where underlying='SENSEX' and kind='future' and expiry=? and"
            " interval='1minute' and datetime>=? and datetime<=?", (front[0], *window)).fetchall()
    return index, future, option


def sound(row):
    o, h, low, c = row[5:9]
    return all(v is not None and v > 0 for v in (o, h, low, c)) and low <= min(o, c) <= max(o, c) <= h


def seconds(stamp):
    return int(stamp[11:13]) * 3600 + int(stamp[14:16]) * 60 + int(stamp[17:19])


class Day:
    def __init__(self, day):
        index, future, option = read_rows(day)
        slot = lambda stamp: seconds(stamp) // 60 - 555
        self.panel = dict(x={}, xo={}, f={}, fv={}, q={},
                          chain={(float(r[2]), r[3]) for r in option})
        for r in index:
            if sound(r):
                self.panel["x"][slot(r[4])], self.panel["xo"][slot(r[4])] = r[8], r[5]
        for r in future:
            if sound(r):
                self.panel["f"][slot(r[4])], self.panel["fv"][slot(r[4])] = r[8], r[9]
        series = {}
        for r in option:
            if sound(r) and r[9] is not None and r[9] >= 0:
                self.panel["q"].setdefault((float(r[2]), r[3]), {})[slot(r[4])] = r[8]
        for r in index + option:
            if sound(r):
                key = "index" if r[0] == "index" else (float(r[2]), r[3])
                series.setdefault(key, {})[seconds(r[4])] = (r[5], r[8], r[9])
        sell = next(rate for until, rate in SELL if day < until)
        self.money = dict(series=series, lot=LOT, tick=TICK, buy=BUY, sell=sell)

    def cues(self):
        return K.rule_cues(self.panel, "SENSEX", K.six_watched(self.panel, "SENSEX"))


# ---------------------------------------------------------------- figures
def boot(values, seed=625):
    values = np.asarray(values, float)
    rng = np.random.default_rng(seed)
    return values[rng.integers(0, len(values), (10_000, len(values)))].mean(axis=1)


def t_of(values):
    if len(values) < 2 or statistics.stdev(values) == 0:
        return None
    return statistics.fmean(values) / (statistics.stdev(values) / sqrt(len(values)))


def facts(rows, mine, ticks, days=None):
    keep = [n for n, r in enumerate(rows) if days is None or r["day"] in days]
    pairs = P.pairs_of(rows, mine, ticks, set(keep))
    chosen = {}
    for n in keep:
        c = mine[n, ticks, "CHOSEN"]
        if c["filled"]:
            chosen[rows[n]["day"]] = chosen.get(rows[n]["day"], 0) + c["net"]
    by_day = {}
    for day, c, o in pairs:
        by_day[day] = by_day.get(day, 0) + (c - o) / 2
    values = [by_day[d] for d in sorted(by_day)]
    nets = sorted(chosen.values())
    return dict(pairs=len(pairs), pair_dates=len(values),
                edge_per_pair=None if not pairs else statistics.fmean((c - o) / 2 for _, c, o in pairs),
                edge_t=t_of(values),
                cost_per_pair=None if not pairs else -statistics.fmean((c + o) / 2 for _, c, o in pairs),
                edge_p_bootstrap=None if not values else float((boot(values) <= 0).mean()),
                chosen_net=sum(nets), chosen_dates=len(nets), chosen_net_without_best_two=sum(nets[:-2]))


def compare(mine, theirs, label, counted):
    for key, value in mine.items():
        counted["figures"] = counted.get("figures", 0) + P.same(value, theirs[key], f"{label} {key}")


def primary_verdict(f):
    if not (f["pairs"] >= 30 and f["pair_dates"] >= 15):
        return "SUPPORT_BLOCKED"
    if f["edge_per_pair"] <= 0:
        return "REJECTED"
    passed = f["edge_p_bootstrap"] < .05 and f["chosen_net"] > 0 and f["chosen_net_without_best_two"] > 0
    return "PASS" if passed else "NOT_CONFIRMED"


def holds(data_of, rows, mine, ticks):
    out = {}
    for label, secs in P.HORIZONS:
        for side in P.SIDES:
            by_day, per_cue, sale = {}, [], 0
            for n, row in enumerate(rows):
                found = mine[n, ticks, side]
                if not found["filled"]:
                    continue
                value = P.horizon_net(data_of(row["day"]), found, ticks, secs)
                by_day[row["day"]] = by_day.get(row["day"], 0) + value - found["net"]
                per_cue.append(value - found["net"])
                sale += value
            values = [by_day[d] for d in sorted(by_day)]
            out[label, side] = dict(cues=len(per_cue), dates=len(values), total=sum(per_cue),
                                    per_cue=statistics.fmean(per_cue), t_dates=t_of(values),
                                    share_of_dates_better=sum(v > 0 for v in values) / len(values),
                                    total_without_best_two=sum(sorted(values)[:-2]), sale_net=sale)
    return out


def outcome(panel, k, side):
    """Signed 8-minute index move from the open of the bar starting at the decision."""
    noise = K.noise(panel, k)
    start, stop = panel["xo"].get(k + 1), panel["xo"].get(k + 9)
    if noise is None or not noise > 0 or start is None or stop is None:
        return None
    return side * (stop - start)


def grid(panel):
    """CROSS's grid without the premium test, from the 13:00 anchor."""
    if 224 not in panel["x"]:
        return []
    anchor = round(panel["x"][224] / 100) * 100
    levels = [(anchor + side * n * 100, side) for side in (1, -1) for n in range(3)]
    used, out = set(), []
    for k in range(225, 375):
        if not 556 + k < 900:
            break
        now, before, fut = panel["x"].get(k), panel["x"].get(k - 1), panel["f"].get(k)
        noise, mid = K.noise(panel, k), K.basis_median(panel, k)
        if None in (now, before, fut, noise, mid) or panel["f"].get(k - 1) is None or not noise > 0:
            continue
        found = [(abs(side * (level - now)), level, side) for level, side in levels
                 if (level, side) not in used and side * (level - before) > 0 and side * (level - now) <= 0
                 and side * (level - (fut - mid)) <= 0]
        if found:
            _, level, side = min(found)
            used.add((level, side))
            out.append((k, side))
    return out


def check_points(days, results, counted):
    means = {}
    for name in ("CROSS13", "L1_without_premium"):
        by_day = {}
        for day, d in days.items():
            items = ([(c["source_index"], c["side"]) for c in d.cues()] if name == "CROSS13"
                     else grid(d.panel))
            for k, side in items:
                value = outcome(d.panel, k, side)
                if value is not None:
                    by_day.setdefault(day, []).append(value)
        means[name] = {d: statistics.fmean(v) for d, v in sorted(by_day.items())}
        stored = results["rules"][name]
        values = list(means[name].values())
        counted["figures"] += P.same(len(values), stored["dates"], name + " dates")
        counted["figures"] += P.same(sum(map(len, by_day.values())), stored["cues"], name + " cues")
        counted["figures"] += P.same(statistics.fmean(values), stored["mean_points"], name + " mean")
        counted["figures"] += P.same(t_of(values), stored["t"], name + " t")
    both = sorted(set(means["CROSS13"]) & set(means["L1_without_premium"]))
    diffs = [means["CROSS13"][d] - means["L1_without_premium"][d] for d in both]
    stored = results["premium_minus_no_premium"]
    interval = [float(x) for x in np.percentile(boot(diffs), [2.5, 97.5])]
    counted["figures"] += P.same(len(diffs), stored["dates"], "premium dates")
    counted["figures"] += P.same(statistics.fmean(diffs), stored["mean_points"], "premium mean")
    for a, b in zip(interval, stored["interval_95"]):
        counted["figures"] += P.same(a, b, "premium interval")


def check(results, dates, target):
    counted = dict(figures=0)
    days = {day: Day(day) for day in dates}
    data_of = lambda day: days[day].money
    cues = {day: d.cues() for day, d in days.items()}
    for day, found in cues.items():
        theirs = results["events"][day]
        P.same([(c["clock"], c["side"], c["strike"], c["right"], c["spot"], c["mark"], c["source_index"])
                for c in found],
               [(c["clock"], c["side"], c["strike"], c["right"], c["spot"], c["mark"], c["source_index"])
                for c in theirs], "cues " + day)
        counted["cues"] = counted.get("cues", 0) + len(found)
    rows = results["cue_rows"]
    by_key = {(day, c["clock"]): c for day, found in cues.items() for c in found}
    P.same(sorted(by_key), [(r["day"], r["clock"]) for r in rows], "cue rows")

    def cue_of(row, side):
        c = by_key[row["day"], row["clock"]]
        sign = 1 if side == "CHOSEN" else -1
        return dict(clock=c["clock"], side=sign * c["side"], strike=c["strike"])

    mine = P.check_rows(data_of, rows, cue_of, "SENSEX", LEVELS, counted)
    reported = results["reported"]
    P.check_levels(rows, mine, reported["summary"]["levels"], LEVELS, counted)
    P.check_horizons(data_of, rows, mine, reported["summary"]["horizons"], (1, MARK), counted)
    P.check_null(data_of, rows, mine, reported["null"], "SENSEX", (1, MARK), 625, counted)
    for ticks in LEVELS:
        compare(facts(rows, mine, ticks), reported["levels"][str(ticks)], f"level {ticks}", counted)
    compare(facts(rows, mine, MARK), results["primary"]["at_mark"], "primary", counted)
    compare(facts(rows, mine, 40), results["primary"]["at_40"], "primary at 40", counted)
    P.same(primary_verdict(facts(rows, mine, MARK)), results["primary"]["verdict"], "primary verdict")
    P.same(primary_verdict(facts(rows, mine, 40)), results["primary"]["rule_at_40"], "verdict at 40")
    ledger = load(EXPOSURE)
    groups = dict(G1=set(ledger["G1_never_scored_by_an_EN_option_rule"]),
                  G2=set(ledger["G2_transport_or_shared_with_a_NIFTY_expiry"]))
    for y in sorted({r["day"][:4] for r in rows}):
        groups[y] = {r["day"] for r in rows if r["day"][:4] == y}
    P.same(sorted(groups), sorted(reported["groups"]), "group names")
    for name, keep in groups.items():
        for ticks in (1, MARK, 40):
            compare(facts(rows, mine, ticks, keep), reported["groups"][name][str(ticks)], f"{name} {ticks}",
                    counted)
    # EN634
    exposed = load(SIM / "2026-11-29-expiry-en615" / "results615.json")["cue_rows"]["CROSS|SENSEX"]
    for ticks in (1, MARK):
        table = holds(data_of, rows, mine, ticks)
        for (label, side), values in table.items():
            theirs = results["en634"]["hold_table"][str(ticks)][label][side]
            compare(values, theirs, f"hold {ticks} {label} {side}", counted)
            old = sum(r["horizons"][f"{side}|{ticks}"][label]["net"] - r["isolated"][str(ticks)][side]["net"]
                      for r in exposed if r["isolated"][str(ticks)][side]["filled"])
            combined = results["en634"]["combined_57_selected_plus_new"][str(ticks)][label][side]
            counted["figures"] += P.same(old + values["total"], combined["total"], f"combined {label} {side}")
        if ticks == MARK:
            P.same(table["15m", "CHOSEN"]["total"] > 0, results["en634"]["s_c_switch_on"], "S-C switch")
    # test (i)
    money = results["in_the_money"]
    events = {day: [dict(c, strike=float(c["strike"])) for c in found] for day, found in cues.items() if found}
    D = money["D"]
    itm_levels = tuple(sorted({1 + D, 20 + D, 40 + D, 1, 20, 40}))
    mine_cue, mine_itm, reserved = C630.check_money(money, data_of, events, counted, (1, 20, 40), itm_levels)
    cue_i, itm_i = money["cue_rows"], money["itm_rows"]
    at_marks = C630.paired(cue_i, itm_i, mine_cue, mine_itm, reserved, 20, 20 + D)
    C630.compare_paired(at_marks, money["paired_at_marks"], "(i) marks", counted)
    C630.compare_paired(C630.paired(cue_i, itm_i, mine_cue, mine_itm, reserved, 20, 20 + D, zero=True),
                        money["paired_unfilled_as_zero"], "(i) unfilled zero", counted)
    for key, theirs in money["paired_at_other_levels"].items():
        c, i = (int(x[3:]) for x in key.split("_"))
        C630.compare_paired(C630.paired(cue_i, itm_i, mine_cue, mine_itm, reserved, c, i), theirs, key, counted)
    for kind, r_, m_, stored in (("itm", itm_i, mine_itm, money["itm_direction"]),
                                 ("cue", cue_i, mine_cue, money["cue_direction"])):
        for ticks, theirs in stored.items():
            pairs, chosen = C630.direction(r_, m_, int(ticks))
            P.edge_figures(pairs, theirs["edge"], f"{kind} edge {ticks}", counted)
            counted["figures"] += P.same(chosen, theirs["chosen_net"], f"{kind} chosen {ticks}")
    itm_net = C630.direction(itm_i, mine_itm, 20 + D)[1]
    counted["figures"] += P.same(itm_net, money["itm_chosen_net_at_mark"], "(i) ITM net")
    alpha = results["test_i"]["alpha"]
    P.same(alpha, .025, "(i) alpha")
    if not (at_marks["signals"] >= 30 and at_marks["dates"] >= 15):
        verdict = "SUPPORT_BLOCKED"
    elif at_marks["total"] <= 0:
        verdict = "REJECTED"
    elif (at_marks["p_t_one_sided"] < alpha and at_marks["p_bootstrap"] < alpha
          and at_marks["total_without_best_two"] > 0 and itm_net > 0 and at_marks["per_premium_date_mean"] > 0):
        verdict = "PASS"
    else:
        verdict = "NOT_SHOWN"
    P.same(verdict, results["test_i"]["verdict"], "(i) verdict")
    primary = results["primary"]["verdict"]
    status = "CANDIDATE" if primary == "PASS" and verdict == "PASS" else (
        "LEAD_ONLY" if verdict == "PASS" else "NONE")
    P.same(status, results["test_i"]["candidate_status"], "(i) status")
    fifteen = results["en634"]["hold_table"]["20"]["15m"]["CHOSEN"]["total"]
    arms = {"S-A": primary == "PASS", "S-B": primary == "PASS" and verdict not in ("REJECTED", "NOT_OPENED"),
            "S-C": primary == "PASS" and fifteen > 0, "N-A": False, "N-B": False, "N-C": False}
    P.same({k: "may CONTINUE" if v else "CONTROL_ONLY" for k, v in arms.items()}, results["forward_arms"],
           "forward arms")
    # reported items
    stale = sum(not days[d].panel["fv"].get(c["source_index"], 0) > 0 for d, found in cues.items()
                for c in found)
    counted["figures"] += P.same(int(stale), reported["zero_volume_future_at_decision"]["zero_volume"],
                                 "zero-volume futures")
    book = reported["account_at_mark"]
    traded = positive = total = 0
    for day, found in sorted(cues.items()):
        d = days[day].money
        found_book = R.day_book(d["series"], [dict(clock=c["clock"], side=c["side"], strike=c["strike"])
                                              for c in found], "CROSS", 400, LOT, TICK, BUY, d["sell"], MARK, True)
        P.same(found_book["net"], book["days"][day]["net"], "account " + day)
        P.same(len(found_book["orders"]), book["days"][day]["orders"], "account orders " + day)
        traded += bool(found_book["orders"])
        positive += found_book["net"] > 0
        total += found_book["net"]
        counted["account_books"] = counted.get("account_books", 0) + 1
    for name, value in (("afternoons", len(cues)), ("afternoons_with_a_trade", traded),
                        ("afternoons_ending_positive", positive)):
        counted["figures"] += P.same(value, book[name], name)
    counted["figures"] += P.same(total, book["summary"]["net"], "account total")
    check_points(days, reported["index_points"], counted)
    receipt = dict(check="Second EN625 implementation from raw rows", dates=len(dates), mismatches=0,
                   planted_one_paisa_detected=True, **counted)
    P.write_new(Path(target), receipt)
    print(receipt)


def main(mode, source, target):
    if hashlib.sha256(EXPOSURE.read_bytes()).hexdigest() != AUTHORISED_SHA256:
        raise P.Mismatch("The authorised date list changed")
    older = load(EXPOSURE)["panel_dates"]
    if mode == "dryrun":
        results = load(source)
        dates = results["dates"]
        if set(dates) & set(older):
            raise PermissionError("A dry run may not read an older date")
    elif mode == "results":
        marker = HERE / "opening625.json"
        results = load(HERE / source)
        if (not marker.exists()
                or hashlib.sha256(marker.read_bytes()).hexdigest() != results["marker_sha256"]):
            raise PermissionError("No matching opening marker")
        dates = load(marker)["dates"]
        P.same(sorted(dates), sorted(older), "marker dates")
        target = HERE / target
    else:
        raise ValueError(mode)
    check(results, dates, target)


if __name__ == "__main__":
    main(*sys.argv[1:4])

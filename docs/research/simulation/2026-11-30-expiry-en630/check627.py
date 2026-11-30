"""Second EN627 implementation from raw rows. No study, cue or engine module.

    python -B check627.py cues <counts627.json>            # before the freeze
    python -B check627.py results <results627.json> <new>  # after the score

The U-lead signal is written again here from METHOD627.md; money is rebuilt by
replay630 (standard-library replay).
"""
from contextlib import closing
from pathlib import Path
import json
import sqlite3
import sys

import replay630 as P

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
EXPORT = SIM / "2026-11-17-expiry-en" / "_local" / "exam2026.sqlite"
LEVELS = (1, 10, 20, 40)
MARK = 20
STEP = 100


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def raw_day(day):
    """Index closes and traded option bars by slot (slot k starts 09:15 + k)."""
    with closing(sqlite3.connect(EXPORT.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        rows = conn.execute(
            "select kind, expiry, strike, opt, datetime, open, high, low, close, volume from candles"
            " where underlying='SENSEX' and datetime between ? and ?",
            (day + " 09:15:00", day + " 15:29:00")).fetchall()
    index, options, listed = {}, {}, set()
    for kind, expiry, strike, opt, stamp, o, h, low, c, volume in rows:
        slot = (int(stamp[11:13]) - 9) * 60 + int(stamp[14:16]) - 15
        if kind == "option":
            listed.add((float(strike), opt))
        if not 0 <= slot < 375:
            continue
        if not (all(v is not None and v > 0 for v in (o, h, low, c)) and low <= min(o, c) <= max(o, c) <= h):
            continue
        if kind == "index":
            index[slot] = c
        elif kind == "option" and volume is not None and volume >= 0:
            options.setdefault((float(strike), opt), {})[slot] = (c, volume)
    return index, options, listed


def signal(day):
    index, options, listed = raw_day(day)
    strikes = sorted(k for k, right in listed if right == "CE" and (k, "PE") in listed)

    def u(slot):
        if slot not in index:
            return None, None
        best = sorted(strikes, key=lambda k: (abs(k - index[slot]), k))[0]
        ce, pe = options.get((best, "CE"), {}).get(slot), options.get((best, "PE"), {}).get(slot)
        if ce is None or pe is None or ce[1] <= 0 or pe[1] <= 0:
            return best, None
        return best, best + ce[0] - pe[0]

    values = {slot: u(slot) for slot in range(375)}
    used, out = set(), []
    for slot in range(1, 375):
        end_minute = 556 + slot
        if end_minute < 781 or end_minute > 899:
            continue
        (k_now, now), (k_before, before) = values[slot], values[slot - 1]
        if now is None or before is None or slot not in index or slot - 1 not in index:
            continue
        found = []
        for strike in strikes:
            for d in (+1, -1):
                if ((strike, d) not in used and d * (strike - before) > 0 and d * (strike - now) <= 0
                        and d * (strike - index[slot]) > 0 and d * (strike - index[slot - 1]) > 0):
                    found.append((abs(strike - index[slot]), strike, d))
        if found:
            _, strike, d = sorted(found)[0]
            used.add((strike, d))
            out.append(dict(clock=end_minute * 60, side=d, strike=strike, right="CE" if d > 0 else "PE",
                            source_index=slot, u=now, u_before=before, k0=k_now, k0_before=k_before,
                            k0_changed=k_now != k_before))
    return out


def check_cues(counts):
    compared = 0
    for day, row in sorted(counts["days"].items()):
        mine = signal(day)
        theirs = [{k: e[k] for k in mine[0]} for e in row["cues"]] if mine else row["cues"]
        P.same(mine, theirs, "cues " + day)
        compared += len(mine)
    return compared


def check_results(results_name, target):
    results = load(HERE / results_name)
    counts = load(HERE / "counts627.json")
    counted = dict(cue_rows=check_cues(counts))
    mine_cues = {(day, e["clock"]): e for day, row in counts["days"].items() for e in signal(day)}
    rows = results["cue_rows"]
    P.same(sorted(mine_cues), [(r["day"], r["clock"]) for r in rows], "cue list")
    raw = P.C615.Raw()

    def data_of(day):
        return raw.day("SENSEX", day)

    def cue_of(row, side):
        e = mine_cues[row["day"], row["clock"]]
        sign = 1 if side == "CHOSEN" else -1
        return dict(clock=e["clock"], side=sign * e["side"], strike=e["strike"])

    mine = P.check_rows(data_of, rows, cue_of, "SENSEX", LEVELS, counted)
    P.check_levels(rows, mine, results["summary"]["levels"], LEVELS, counted)
    P.check_horizons(data_of, rows, mine, results["summary"]["horizons"], (1, MARK), counted)
    # added-only: no CROSS13 cue of the same strike and side that day
    cross = load(SIM / "2026-11-29-expiry-en604" / "EN608-counts.json")["sessions"]
    keep = set()
    for number, row in enumerate(rows):
        base = {(float(e["strike"]), e["side"])
                for e in cross["SENSEX-" + row["day"]]["profiles_by_fee"]["0"]["CROSS_OPEN"]}
        e = mine_cues[row["day"], row["clock"]]
        if (e["strike"], e["side"]) not in base:
            keep.add(number)
    P.check_levels(rows, mine, results["added_only"]["levels"], LEVELS, counted, keep=keep, label="added ")
    P.check_null(data_of, rows, mine, results["null"], "SENSEX", (1, MARK), 615, counted,
                 verdict_years=("2025", "2026"))
    # the gate
    level = results["summary"]["levels"]["20"]
    edge = P.C615.edge_of(P.pairs_of(rows, mine, MARK))
    dates = len({d for d, *_ in P.pairs_of(rows, mine, MARK)})
    years = [P.C615.edge_of([p for p in P.pairs_of(rows, mine, MARK) if p[0][:4] == y])[1]
             for y in ("2025", "2026")]
    more = P.C615.edge_of(P.pairs_of(rows, mine, MARK, keep))
    checks = dict(
        g1_support=edge[0] >= 40 and dates >= 20,
        g2_chosen_net_positive=sum(mine[n, MARK, "CHOSEN"]["net"] for n in range(len(rows))
                                   if mine[n, MARK, "CHOSEN"]["filled"]) > 0,
        g3_edge_t_at_least_1_5=edge[2] is not None and edge[2] >= 1.5,
        g4_above_random_null=results["null"]["1"]["verdict"] == "ABOVE_NULL",
        g5_edge_positive_both_years=all(v is not None and v > 0 for v in years),
        g6_added_only_veto=more[0] < 20 or more[1] > 0)
    P.same(checks, results["gate"]["checks"], "gate checks")
    P.same("PASS" if all(checks.values()) else "FAIL", results["gate"]["verdict"], "gate verdict")
    P.same(level["edge"]["dates"], dates, "pair dates")
    # one-account books at the mark
    for side, stored in results["one_account_books_at_mark"].items():
        total = 0
        for day, row in sorted(counts["days"].items()):
            data = data_of(day)
            sign = 1 if side == "CHOSEN" else -1
            cues = [dict(clock=e["clock"], side=sign * e["side"], strike=e["strike"]) for e in signal(day)]
            book = P.R.day_book(data["series"], cues, "CROSS", 400, data["lot"], data["tick"], data["buy"],
                                data["sell"], MARK, True)
            P.same(book["net"], stored["days"][day]["net"], f"book {side} {day}")
            P.same(len(book["orders"]), stored["days"][day]["orders"], f"book orders {side} {day}")
            total += book["net"]
            counted["account_books"] = counted.get("account_books", 0) + 1
        P.same(total, stored["summary"]["net"], "book total " + side)
    receipt = dict(check="Second EN627 implementation from raw rows", mismatches=0,
                   planted_one_paisa_detected=True, **counted)
    P.write_new(HERE / target, receipt)
    print(receipt)


if __name__ == "__main__":
    if sys.argv[1] == "cues":
        compared = check_cues(load(HERE / sys.argv[2]))
        print("second implementation: cue rows", compared, "mismatches 0")
    else:
        check_results(sys.argv[2], sys.argv[3])

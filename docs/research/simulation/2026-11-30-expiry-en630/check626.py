"""Second implementation of the EN626/EN631/EN632 pilot. Standard library only.

    python -B check626.py <results626p.json> <new-receipt.json>

No study or engine module. One-second rows are read with this file's own query;
minute bars with the earlier standard-library reader (recompute_pf.rows_of,
which checks each snapshot's seal).
"""
from contextlib import closing
from math import ceil, floor, isclose, sqrt
from pathlib import Path
import json
import sqlite3
import statistics
import sys

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
sys.path.insert(0, str(SIM / "2026-11-29-expiry-sensex-open"))
import recompute_pf as R  # noqa: E402

HISTORY = Path.home() / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
counted = dict(figures=0)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def same(mine, theirs, label):
    if isinstance(mine, float) or isinstance(theirs, float):
        ok = mine is not None and theirs is not None and isclose(mine, theirs, rel_tol=1e-9, abs_tol=1e-6)
    else:
        ok = mine == theirs
    if not ok:
        raise AssertionError(f"{label}: rebuilt {mine} stored {theirs}")
    counted["figures"] += 1


def one_seconds(conn, day, strike, right, T):
    rows = conn.execute(
        "select datetime, open, high, low, close, volume from candles where underlying='SENSEX' and kind='option'"
        " and interval='1second' and expiry=? and opt=? and strike=? and datetime between ? and ?",
        (day, right, strike, f"{day} {(T - 60) // 3600:02d}:{(T - 60) % 3600 // 60:02d}:00",
         f"{day} {min(T + 900, 54899) // 3600:02d}:{min(T + 900, 54899) % 3600 // 60:02d}:"
         f"{min(T + 900, 54899) % 60:02d}")).fetchall()
    out = {}
    for text, o, h, low, c, v in rows:
        s = int(text[11:13]) * 3600 + int(text[14:16]) * 60 + int(text[17:19])
        if all(x is not None and x > 0 for x in (o, h, low, c)) and low <= min(o, c) <= max(o, c) <= h and v and v > 0:
            out[s] = (o, h, low, c)
    return dict(sorted(out.items()))


def covered(conn, day, strike, T):
    end = min(T + 510, 914 * 60)
    for right in ("CE", "PE"):
        seen = sorted(int(t[11:13]) * 3600 + int(t[14:16]) * 60 + int(t[17:19]) for (t,) in conn.execute(
            "select datetime from candles where underlying='SENSEX' and kind='option' and interval='1second'"
            " and expiry=? and opt=? and strike=? and datetime >= ? and datetime <= ?",
            (day, right, strike, f"{day} {T // 3600:02d}:{T % 3600 // 60:02d}:00",
             f"{day} {end // 3600:02d}:{end % 3600 // 60:02d}:{end % 60:02d}")))
        points = [T] + seen + [end]
        if not seen or any(b - a > 60 for a, b in zip(points, points[1:])):
            return False
    return True


class Money:
    def __init__(self, buy, sell):
        self.buy, self.sell = buy, sell

    def paid(self, price):
        premium = price * 20
        return premium, R.charge(premium, self.buy)

    def net(self, premium, fee, rupees, ticks):
        gross = max(floor(rupees * 100 / 5 + 1e-8) - ticks, 0) * 5 * 20
        return gross - R.charge(gross, self.sell) - premium - fee


def high_up(rupees):
    return ceil(rupees * 100 / 5 - 1e-8) * 5


def first_from(bars, low, high):
    return next((s for s in bars if low <= s < high), None)


def sale(money, premium, fee, bars, start, ticks, reason):
    for s, b in bars.items():
        if start <= s <= 914 * 60 and floor(b[0] * 100 / 5 + 1e-8) - ticks > 0:
            return dict(net=money.net(premium, fee, b[0], ticks), reason=reason, sale_second=s)
    return dict(net=-premium - fee, reason="UNRESOLVED", sale_second=None)


def every_second(money, entry, price, bars, ticks, quick=False):
    premium, fee = money.paid(price)
    end = min(entry + 480, 912 * 60)
    for s, b in bars.items():
        t = s + 1
        if s <= entry or t > end:
            continue
        net = money.net(premium, fee, b[3], ticks)
        hit = ("NET_STOP" if net * 100 <= -35 * premium else
               "QUICK_10" if quick and t - entry <= 120 and net * 100 >= 10 * premium else
               "NET_TARGET" if net * 100 >= 50 * premium else None)
        if hit:
            return sale(money, premium, fee, bars, t, ticks, hit)
    return sale(money, premium, fee, bars, end, ticks, "FLAT" if end == 912 * 60 else "H480")


def by_minute(money, entry, price, minutes, ticks):
    premium, fee = money.paid(price)
    end = min(entry + 480, 912 * 60)
    decided, reason = end, "FLAT" if end == 912 * 60 else "H480"
    for clock in range((entry // 60 + 1) * 60, end, 60):
        bar = minutes.get(clock - 60)
        if bar is None or clock - 60 < entry:
            continue
        net = money.net(premium, fee, bar[1], ticks)
        if net * 100 <= -35 * premium:
            decided, reason = clock, "NET_STOP"
            break
        if net * 100 >= 50 * premium:
            decided, reason = clock, "NET_TARGET"
            break
    for s, bar in R.from_decision(minutes, decided, 914 * 60, True):
        if floor(bar[0] * 100 / 5 + 1e-8) - ticks > 0:
            return dict(net=money.net(premium, fee, bar[0], ticks), reason=reason, sale_second=s)
    return dict(net=-premium - fee, reason="UNRESOLVED", sale_second=None)


def summary(values, days, theirs, label):
    same(len(values), theirs["signals"], label + " n")
    same(sum(values), theirs["total"], label + " total")
    same(statistics.fmean(values), theirs["mean"], label + " mean")
    sd = statistics.stdev(values)
    same(sd, theirs["sd"], label + " sd")
    same(statistics.fmean(values) / (sd / sqrt(len(values))), theirs["t"], label + " t")
    same(sum(sorted(values)[:-2]), theirs["total_without_best_two"], label + " wo2")
    for y, v in theirs["by_year"].items():
        same(sum(x for x, d in zip(values, days) if d[:4] == y), v, label + " " + y)


def main(results_name, target):
    results = load(HERE / results_name)
    sessions = load(SIM / "2026-11-29-expiry-en604" / "EN608-counts.json")["sessions"]
    stored = {(r["day"], r["clock"]): r
              for r in load(SIM / "2026-11-29-expiry-en615" / "results615.json")["cue_rows"]["CROSS|SENSEX"]}
    counts = R.load(R.EN584 / "benchmark-counts.json")["SENSEX"]["sessions"]
    coverage = load(SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json")["days"]["SENSEX"]
    signals = [(k[7:], e) for k, v in sorted(sessions.items()) if k.startswith("SENSEX-")
               for e in v["profiles_by_fee"]["0"]["CROSS_OPEN"]]
    same(len(signals), 121, "signals")
    with closing(sqlite3.connect(HISTORY.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        mine_sample = [(d, e["clock"]) for d, e in signals if covered(conn, d, float(e["strike"]), e["clock"])]
        e626 = results["en626"]
        same(mine_sample, [(r["day"], r["clock"]) for r in e626["rows"]], "sample")
        items = []
        for day, clock in mine_sample:
            record = stored[day, clock]
            series = R.rows_of(R.SNAPSHOTS / f"SENSEX-{day}.sqlite", "SENSEX", day, counts[day]["database_sha256"])
            info = coverage[day]
            same((info["lot"], info["tick_reference_paise"]), (20, 5), "lot and tick")
            money = Money(*info["tariff_component_proxy"])
            bars, minutes = {}, {}
            for side in ("CHOSEN", "OPPOSITE"):
                strike, right = record["contracts"][side].split("-")
                bars[side] = one_seconds(conn, day, float(strike), right, clock)
                minutes[side] = series[(float(strike), right)]
            items.append((day, clock, record, money, bars, minutes))
    parity = {s: [] for s in ("CHOSEN", "OPPOSITE")}
    per_delay = {k: {"CHOSEN": {}, "OPPOSITE": {}} for k in (0, 1, 2, 3, 5, 10)}
    for (day, T, record, money, bars, minutes), row in zip(items, e626["rows"]):
        for side in ("CHOSEN", "OPPOSITE"):
            one = record["isolated"]["1"][side]
            raw = one["premium"] // 20 - 5
            same(raw, high_up(minutes[side][one["entry"]][0]), "raw entry equals the filling minute's open")
            first = first_from(bars[side], T, T + 901)
            parity[side].append(first is not None and abs(high_up(bars[side][first][0]) - raw) <= 5)
            base = record["isolated"]["20"][side]
            theirs = row["sides"][side]
            same(raw, theirs["raw"], "raw")
            for k in per_delay:
                s = first_from(bars[side], T + k, T + 30)
                if s is None or not base["filled"]:
                    same(None, theirs["delays"][str(k)], f"unfilled {day} {k}")
                    continue
                price = high_up(bars[side][s][1])
                premium, fee = money.paid(price)
                sale_gross = base["premium"] + base["gross"]
                sale_fee = base["fees"] - R.charge(base["premium"], money.buy)
                net = sale_gross - sale_fee - premium - fee
                got = theirs["delays"][str(k)]
                same(s - T, got["second"], f"entry second {day} {k}")
                same(price, got["price"], f"entry price {day} {k}")
                same(net, got["net"], f"net {day} {side} {k}")
                per_delay[k][side][day] = (net, (price - raw) / 5)
    for side, values in parity.items():
        same(sum(values) / len(values), e626["parity_share"][side], "parity " + side)
    same(sum(parity["CHOSEN"]) / len(parity["CHOSEN"]) >= .9, e626["parity_pass"], "parity pass")
    common = [d for d, *_ in items if all(d in per_delay[k]["CHOSEN"] for k in per_delay)]
    same(len(common), e626["common_signals"], "common")
    for k, sides in per_delay.items():
        got = e626["delays"][str(k)]
        over = [v[1] for v in sides["CHOSEN"].values()]
        same(len(over), got["filled"], f"filled {k}")
        same(statistics.fmean(over), got["mean_over_raw_ticks"], f"A{k}")
        same(sum(v > 20 for v in over), got["above_20_ticks"], f"above 20 {k}")
        same(sum(v[0] for v in sides["CHOSEN"].values()), got["chosen_net"], f"chosen net {k}")
        same(sum(sides["CHOSEN"][d][0] for d in common), got["chosen_net_common"], f"common net {k}")
        pairs = [(sides["CHOSEN"][d][0] - sides["OPPOSITE"][d][0]) / 2 for d in sides["CHOSEN"] if d in sides["OPPOSITE"]]
        same(statistics.fmean(pairs), got["edge"]["edge_per_pair"], f"edge {k}")
    a3 = statistics.fmean(v[1] for v in per_delay[3]["CHOSEN"].values())
    mark = int(min(40, max(20, ceil(round(a3, 6)))))
    same(mark, e626["pilot_mark"], "pilot mark")
    same(sorted({str(mark), "20"}), sorted(results["en631"]), "marks run")
    for key, e631 in results["en631"].items():
        ticks = int(key)
        diffs = {"e_sec_minus_e_min": [], "q1_minus_e_sec": [], "q2_minus_e_sec": []}
        days = []
        totals = dict(E_MIN=0, E_SEC=0, Q1=0, Q2=0)
        for (day, T, record, money, bars, minutes), row in zip(items, e631["rows"]):
            s = first_from(bars["CHOSEN"], T + 3, T + 30)
            same(s is not None, row["filled"], "filled " + day)
            if s is None:
                continue
            price = high_up(bars["CHOSEN"][s][1])
            premium, fee = money.paid(price)
            mine = dict(E_SEC=every_second(money, s, price, bars["CHOSEN"], ticks),
                        Q1=every_second(money, s, price, bars["CHOSEN"], ticks, quick=True),
                        Q2=sale(money, premium, fee, bars["CHOSEN"], s + 60, ticks, "T60"),
                        E_MIN=by_minute(money, s, price, minutes["CHOSEN"], ticks))
            for name, value in mine.items():
                for field in ("net", "reason", "sale_second"):
                    same(value[field], row["exits"][name][field], f"{name} {day} {field} {ticks}")
                totals[name] += value["net"]
                counted["trades"] = counted.get("trades", 0) + 1
            days.append(day)
            diffs["e_sec_minus_e_min"].append(mine["E_SEC"]["net"] - mine["E_MIN"]["net"])
            diffs["q1_minus_e_sec"].append(mine["Q1"]["net"] - mine["E_SEC"]["net"])
            diffs["q2_minus_e_sec"].append(mine["Q2"]["net"] - mine["E_SEC"]["net"])
        for name, value in totals.items():
            same(value, e631["totals"][name], "total " + name)
        for name, values in diffs.items():
            summary(values, days, e631[name], f"{name} {ticks}")
    for key, e632 in results["en632"].items():
        ticks = int(key)
        nets, filled_flags, days = [], [], []
        limit_total = prompt_total = on_filled = filled_prompt = missed_prompt = 0
        for (day, T, record, money, bars, minutes), row in zip(items, e632["rows"]):
            limit = high_up(minutes["CHOSEN"][T - 60][1])
            same(limit, row["limit"], "limit " + day)
            s = first_from(bars["CHOSEN"], T + 3, T + 30)
            prompt = None if s is None else every_second(money, s, high_up(bars["CHOSEN"][s][1]), bars["CHOSEN"], ticks)
            hit = next((x for x, b in bars["CHOSEN"].items()
                        if T + 1 <= x <= T + 30 and high_up(b[2]) <= limit - 5), None)
            rest = None if hit is None else every_second(money, hit, limit, bars["CHOSEN"], ticks)
            for name, value in (("prompt", prompt), ("limit_book", rest)):
                theirs = row[name]
                if value is None:
                    same(None, theirs, f"{name} none {day}")
                    continue
                for field in ("net", "reason", "sale_second"):
                    same(value[field], theirs[field], f"{name} {day} {field} {ticks}")
                counted["trades"] += 1
            if hit is not None:
                same(hit - T, row["limit_book"]["fill_second"], "fill second " + day)
            a, b = 0 if rest is None else rest["net"], 0 if prompt is None else prompt["net"]
            nets.append(a - b)
            days.append(day)
            limit_total += a
            prompt_total += b
            filled_flags.append(rest is not None)
            if rest is not None:
                on_filled += a - b
                filled_prompt += b
            else:
                missed_prompt += b
        same(sum(filled_flags), e632["filled"], "limit fills")
        same(sum(filled_flags) / len(filled_flags), e632["fill_rate"], "fill rate")
        for name, value in (("limit_total", limit_total), ("prompt_total", prompt_total),
                            ("limit_minus_prompt_on_filled", on_filled), ("prompt_net_on_filled", filled_prompt),
                            ("prompt_net_on_missed", missed_prompt)):
            same(value, e632[name], f"{name} {ticks}")
        summary(nets, days, e632["limit_minus_prompt"], f"limit-prompt {ticks}")
    receipt = dict(check="Second implementation of the one-second pilot", mismatches=0, signals=len(items), **counted)
    path = HERE / target
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(receipt)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

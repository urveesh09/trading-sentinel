"""Separate rebuild from raw rows. No engine, policy or estimator module is imported.

It re-reads the original history database (read-only), re-derives the tariff, the contract eligibility, the
fills, the cash settlement and the early exits from the written rules, and compares them with the engine-priced
tables paisa by paisa.

    python -B check636.py tickets <tickets636.json> <out.json>
    python -B check636.py gate <gate637.json> <out.json>             (EN637 fit and gate, independent code)
    python -B check636.py expect <tickets636.json> <results636.json> <out.json>   (exact expectation of the draws)
"""
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from math import erf, exp, pi, sqrt
from pathlib import Path
import json
import sqlite3
import statistics
import sys

HERE = Path(__file__).resolve().parent
HISTORY = Path.home() / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
LOTS = HERE.parent / "2026-11-27-expiry-en476" / "economics-coverage43.json"
TICK, FIXED, ALLOWANCE = 5, 2360, 1_000_000
EXCH = (.0003553 + .000001 + .000000001) * 1.18
OPEN, LAST_FILL, FLAT = 54000, 55799, 55740          # 15:00:00, 15:29:59 and 15:29:00 in seconds
MARKS = {"1x": 6, "2x": 12, "4x": 24}
CHEAP = (0.50, 10.0)


def rates(day):
    buy = EXCH + .00003
    stt_sale = .000625 if day < "2024-10-01" else .001 if day < "2026-04-01" else .0015
    stt_ex = .00125 if day < "2026-04-01" else .0015
    return buy, EXCH + stt_sale, EXCH + stt_ex


class Day:
    """One expiry day's raw rows: index and option one-minute bars with the tape's validity rule."""

    def __init__(self, db, day, with_options=True):
        self.day = day
        self.lot = json.loads(LOTS.read_text(encoding="utf-8"))["days"]["NIFTY"][day]["lot"]
        self.S100 = round(db.execute("SELECT close FROM candles WHERE kind='daily' AND underlying='NIFTY' "
                                     "AND interval='1day' AND substr(datetime,1,10)=?", (day,)).fetchone()[0] * 100)
        self.index = {}
        for stamp, o, h, l, c in db.execute(
                "SELECT datetime, open, high, low, close FROM candles WHERE kind='index' AND underlying='NIFTY' "
                "AND expiry='' AND strike=0 AND opt='' AND interval='1minute' AND datetime BETWEEN ? AND ?",
                (day + " 13:59:00", day + " 15:29:59")):
            if self.valid(o, h, l, c):
                self.index[self.second(stamp)] = (o, h, l, c)
        self.opt, self.first = {}, {}
        for strike, right, stamp, o, h, l, c, v in db.execute(
                "SELECT strike, opt, datetime, open, high, low, close, volume FROM candles WHERE kind='option' "
                "AND underlying='NIFTY' AND expiry=? AND interval='1minute' AND substr(datetime,1,10)=? "
                "ORDER BY strike, opt, datetime", (day, day)) if with_options else ():
            if not self.valid(o, h, l, c):
                continue
            s = self.second(stamp)
            self.opt.setdefault((strike, right), {})[s] = (o, h, l, c, v)
            key = (strike, right)
            self.first[key] = min(self.first.get(key, s), s)

    @staticmethod
    def second(stamp):
        return int(stamp[11:13]) * 3600 + int(stamp[14:16]) * 60 + int(stamp[17:19])

    @staticmethod
    def valid(o, h, l, c):
        return all(x is not None and x > 0 for x in (o, h, l, c)) and l <= min(o, c) <= max(o, c) <= h

    def bar(self, key, start):
        return self.opt[key].get(start)

    def fresh(self, key, clock):
        """The option bar that ended at the clock, if it traded."""
        b = self.opt.get(key, {}).get(clock - 60)
        return b if b is not None and b[4] and b[4] > 0 else None

    def registered(self, key, clock):
        return key in self.first and self.first[key] + 60 <= clock

    def last_index(self, clock):
        return self.index[clock - 60][3]


def ceil_ticks(x):
    return int((Decimal(str(x)) * 100 / TICK).to_integral_value(rounding=ROUND_CEILING))


def floor_ticks(x):
    return int((Decimal(str(x)) * 100 / TICK).to_integral_value(rounding=ROUND_FLOOR))


def ceiling(lot, day):
    buy, _, _ = rates(day)
    best = 0
    for p in range(1, 10_000_000 // TICK):
        gross = p * TICK * lot
        if gross + FIXED + round(gross * buy) + FIXED > ALLOWANCE:
            break
        best = p
    return best * TICK


def eligible(d, t):
    """Random-batting tickets at decision minute t: {(strike, right): (cheap, atm)}."""
    clock = OPEN + 60 * t
    index = d.last_index(clock)
    out, listed = {}, {}
    for key in d.opt:
        if d.registered(key, clock):
            listed.setdefault(key[1], []).append(key[0])
    atm = {side: min(strikes, key=lambda k: (abs(k - index), k)) for side, strikes in listed.items()}
    for key in d.opt:
        if not d.registered(key, clock):
            continue
        b = d.fresh(key, clock)
        if b is None:
            continue
        strike, right = key
        cheap = CHEAP[0] <= b[3] <= CHEAP[1] and (strike > index if right == "CE" else strike < index)
        is_atm = strike == atm[right]
        if cheap or is_atm:
            out[key] = (cheap, is_atm, b[3], index)
    return out


def ticket(d, t, key, mark, exit_kind, ceil_price):
    """Net and money of one ticket, in paise, from the written rules."""
    buy_rate, sell_rate, ex_rate = rates(d.day)
    decision = OPEN + 60 * t
    fill_start = decision + 60                       # the first bar that starts after the decision
    b = d.bar(key, fill_start)
    if fill_start > OPEN + 1740 or b is None or not b[4] or b[4] <= 0:
        return dict(filled=False)
    price = (ceil_ticks(b[0]) + mark) * TICK
    if price > ceil_price:
        return dict(filled=False)
    premium = price * d.lot
    buy_fee = FIXED + round(premium * buy_rate)
    strike100 = round(key[0] * 100)
    sold = None
    if exit_kind == "two_x":
        entry = premium / d.lot
        clock = fill_start + 60
        while clock < FLAT:
            bar = d.fresh(key, clock)
            if bar is not None and bar[3] * 100 - mark * TICK >= 2 * entry:
                nxt = clock + 60
                while nxt <= LAST_FILL:
                    f = d.bar(key, nxt)
                    if f is not None and f[4] and f[4] > 0:
                        sale = (floor_ticks(f[0]) - mark) * TICK
                        if sale > 0:
                            gross = sale * d.lot
                            sold = ("SELL", gross, FIXED + round(gross * sell_rate))
                            break
                    nxt += 60
                break
            clock += 60
    if sold is None:
        intrinsic = max(0, d.S100 - strike100) if key[1] == "CE" else max(0, strike100 - d.S100)
        gross = intrinsic * d.lot
        fee = (FIXED + round(gross * ex_rate)) if gross > 0 else 0
        sold = ("SETTLE", gross, fee)
    return dict(filled=True, buy_open=fill_start, premium=premium, buy_fee=buy_fee, out=sold[0],
                out_gross=sold[1], out_fee=sold[2], net=sold[1] - sold[2] - premium - buy_fee)


def check_tickets(tickets_path, out_path):
    out_path = Path(out_path)
    if out_path.exists():
        raise FileExistsError(out_path)
    data = json.loads(Path(tickets_path).read_text(encoding="utf-8"))
    mismatches, checked, runs = [], 0, 0
    with sqlite3.connect(HISTORY.resolve().as_uri() + "?mode=ro", uri=True, timeout=5) as db:
        for dd in data["dates"]:
            d = Day(db, dd["date"])
            assert d.lot == dd["lot"] and d.S100 == dd["settlement"], dd["date"]
            ceil_price = ceiling(d.lot, d.day)
            assert ceil_price == dd["ceiling"], (dd["date"], ceil_price, dd["ceiling"])
            mine = {}
            for t in range(26):
                for key, (cheap, atm, close, index) in eligible(d, t).items():
                    mine[(t, key[0], key[1])] = (cheap, atm, close)
            theirs = {(x["t"], x["strike"], x["right"]): x for x in dd["tickets"]}
            if set(mine) != set(theirs):
                mismatches.append(dict(date=d.day, what="ticket set", only_mine=sorted(set(mine) - set(theirs))[:5],
                                       only_engine=sorted(set(theirs) - set(mine))[:5]))
                continue
            for k, x in theirs.items():
                cheap, atm, close = mine[k]
                if (cheap, atm) != (x["cheap"], x["atm"]) or abs(close - x["close"]) > 1e-9:
                    mismatches.append(dict(date=d.day, what="flags", key=k))
                checked += 1
                for name, run in x["runs"].items():
                    mark, exit_kind = name.split("/")
                    mine_run = ticket(d, k[0], (k[1], k[2]), MARKS[mark], exit_kind, ceil_price)
                    runs += 1
                    fields = ("filled",) if not run["filled"] else ("filled", "buy_open", "premium", "buy_fee",
                                                                    "out", "out_gross", "out_fee", "net")
                    if any(mine_run.get(f) != run.get(f) for f in fields) or (
                            not mine_run["filled"] and run["filled"]):
                        mismatches.append(dict(date=d.day, what="run", key=k, variant=name,
                                               mine={f: mine_run.get(f) for f in fields},
                                               engine={f: run.get(f) for f in fields}))
    result = dict(tickets_checked=checked, runs_checked=runs, mismatches=len(mismatches), first=mismatches[:10])
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(result["tickets_checked"], "tickets", result["runs_checked"], "runs", result["mismatches"], "mismatches")


def pct(values, q):
    v = sorted(values)
    pos = (len(v) - 1) * q / 100
    lo = int(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def phi(x):
    return exp(-x * x / 2) / sqrt(2 * pi)


def state(d, t):
    """A, I and sigma at 15:t:00 from the raw bars that started before 15:t."""
    base = 15 * 60
    bar = lambda m: d.index[m * 60]                                   # (open, high, low, close)   # noqa: E731
    known = [(bar(base + j)[1] + bar(base + j)[2] + bar(base + j)[3]) / 3 for j in range(t)]
    closes = {m: bar(m)[3] for m in range(14 * 60 - 1, base + t)}
    steps = [closes[m] - closes[m - 1] for m in range(14 * 60, base + t)]
    return statistics.fmean(known), closes[base + t - 1], statistics.stdev(steps)


def check_gate(gate_path, out_path):
    out_path = Path(out_path)
    if out_path.exists():
        raise FileExistsError(out_path)
    gate = json.loads(Path(gate_path).read_text(encoding="utf-8"))
    fit = json.loads((HERE / "fit636.json").read_text(encoding="utf-8"))
    kept = sorted(json.loads((HERE / "sessions636.json").read_text(encoding="utf-8"))["dates"])
    with sqlite3.connect(HISTORY.resolve().as_uri() + "?mode=ro", uri=True, timeout=5) as db:
        days = {d: Day(db, d, with_options=False) for d in kept}
    fit_days = [d for d in kept if d.startswith("2024")]
    eval_days = [d for d in kept if d[:4] in ("2025", "2026")]
    a30 = lambda d: statistics.fmean((days[d].index[(900 + j) * 60][1] + days[d].index[(900 + j) * 60][2]   # noqa: E731
                                      + days[d].index[(900 + j) * 60][3]) / 3 for j in range(30))
    official = lambda d: days[d].S100 / 100                                                                   # noqa: E731
    e = {d: official(d) - a30(d) for d in kept}
    beta = statistics.fmean(e[d] for d in fit_days)
    b = sqrt(statistics.fmean(e[d] ** 2 for d in fit_days))
    floors = {t: pct([state(days[d], t)[2] for d in fit_days], 10) for t in range(1, 29)}

    def mean_sd(d, t, k):
        A, I, sigma = state(days[d], t)
        sigma = max(sigma, floors[t])
        w, n = t / 30, 30 - t
        var_r = sigma ** 2 * (n + 1) * (2 * n + 1) / (6 * n)
        return w * (A + beta) + (1 - w) * I, k * sqrt((1 - w) ** 2 * var_r + (w * b) ** 2)

    z1 = [(official(d) - mean_sd(d, t, 1.0)[0]) / mean_sd(d, t, 1.0)[1] for d in fit_days for t in range(15, 29)]
    k = statistics.stdev(z1)
    rows, ok = {}, True
    for t in (15, 20, 25, 28):
        z = [(official(d) - mean_sd(d, t, k)[0]) / mean_sd(d, t, k)[1] for d in eval_days]
        row = dict(mean_z=statistics.fmean(z), sd_z=statistics.stdev(z), cover90=sum(abs(x) <= 1.645 for x in z) / len(z))
        row["pass"] = abs(row["mean_z"]) <= .25 and .75 <= row["sd_z"] <= 1.33 and .82 <= row["cover90"] <= .96
        ok &= row["pass"]
        rows[f"15:{t:02d}"] = row
    compare = dict(beta=beta - fit["model"]["beta"], b=b - fit["model"]["b"], k=k - fit["model"]["k"],
                   floors=max(abs(floors[t] - fit["model"]["floors"][str(t)]) for t in range(1, 29)))
    for name, row in rows.items():
        g = gate["gate"]["clocks"][name]
        compare[name] = max(abs(row["mean_z"] - g["mean_z"]), abs(row["sd_z"] - g["sd_z"]), abs(row["cover90"] - g["cover90"]))
    year = {y: dict(n=len([d for d in kept if d.startswith(y)]),
                    mean_settlement_minus_time_average=round(statistics.fmean(e[d] for d in kept if d.startswith(y)), 3),
                    rms=round(sqrt(statistics.fmean(e[d] ** 2 for d in kept if d.startswith(y))), 3),
                    sd=round(statistics.stdev(e[d] for d in kept if d.startswith(y)), 3)) for y in ("2024", "2025", "2026")}
    result = dict(rebuilt=dict(beta=beta, b=b, k=k, gate_pass=bool(ok), clocks=rows), max_abs_difference=compare,
                  agrees=bool(max(compare.values()) < 1e-9 and ok == gate["gate"]["pass_"]),
                  description_settlement_minus_time_average_by_year=year)
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("gate rebuild agrees:", result["agrees"], "max difference", max(compare.values()), year)


def check_expectation(tickets_path, results_path, out_path):
    """The seeded draws against their exact expectation, from the ticket table by plain arithmetic.

    A date's expected ticket result = mean over its (clock, side) pairs of the mean over the pair's fillable
    tickets; the 144,000 draws give every date the same weight, so the overall expectation is the mean over
    dates. Standard error is bounded with the pooled standard deviation (a conservative bound).
    """
    out_path = Path(out_path)
    if out_path.exists():
        raise FileExistsError(out_path)
    data = json.loads(Path(tickets_path).read_text(encoding="utf-8"))
    results = json.loads(Path(results_path).read_text(encoding="utf-8"))
    report, ok = {}, True
    for arm, flag in (("R-CHEAP", "cheap"), ("R-ATM", "atm")):
        for variant in ("1x/hold", "1x/two_x"):
            per_date, worthless, values = [], [], []
            for dd in data["dates"]:
                pairs = {}
                for x in dd["tickets"]:
                    if x[flag] and x["runs"]["1x/hold"]["filled"]:
                        pairs.setdefault((x["t"], x["right"]), []).append(x["runs"][variant])
                if not pairs:
                    continue
                means, w = [], []
                for runs in pairs.values():
                    means.append(sum(r["net"] for r in runs) / len(runs) / 100)
                    w.append(sum(r["out"] == "SETTLE" and r["out_gross"] == 0 for r in runs) / len(runs))
                    values.extend(r["net"] / 100 for r in runs)
                per_date.append(sum(means) / len(means))
                worthless.append(100 * sum(w) / len(w))
            exact = sum(per_date) / len(per_date)
            sd = statistics.pstdev(values)
            n = results["n_runs"] * len(per_date)
            sim = results["arms"][arm]["variants"][variant]["per_ticket"]
            sim_w = sim["pct_worthless"]
            exact_w = sum(worthless) / len(worthless)
            row = dict(exact_mean=round(exact, 3), simulated_mean=sim["mean_net"], tolerance=round(4 * sd / sqrt(n) + .01, 3),
                       exact_pct_worthless=round(exact_w, 2), simulated_pct_worthless=sim_w)
            row["agrees"] = abs(exact - sim["mean_net"]) <= row["tolerance"] and abs(exact_w - sim_w) <= 0.5
            ok &= row["agrees"]
            report[f"{arm} {variant}"] = row
    out_path.write_text(json.dumps(dict(agrees=bool(ok), arms=report), indent=1) + "\n", encoding="utf-8", newline="\n")
    print("expectation check agrees:", ok, {k: (v["exact_mean"], v["simulated_mean"]) for k, v in report.items()})


if __name__ == "__main__":
    if sys.argv[1] == "expect":
        check_expectation(sys.argv[2], sys.argv[3], sys.argv[4])
    elif sys.argv[1] == "gate":
        check_gate(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "tickets":
        check_tickets(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit("unknown action")

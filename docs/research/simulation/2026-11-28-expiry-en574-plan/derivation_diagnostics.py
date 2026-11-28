"""Planning derivation for EN574-EN583. Non-monetary except re-reading committed EN565-EN573 ledgers.

Scope: only the 42 NIFTY 2026 expiries already scored in EN564-573. No 2024/2025 or SENSEX market
series is read. No order is simulated and no new policy is priced.

A  committed ledgers: gross, fees, net per arm; 480 s signed index move at every recorded cue
B  committed R-S source (native index): follow-through at break/return/failure, counter-day split,
   every-minute null
C  committed EN565/EN569 option cash split by whether the faded break ran against the day move
D  put-call-parity underlying U=K+C-P: fidelity, close-only probe episodes, one-minute native
   outcome, placebo, trailing-move matched control (quintile and decile), power, paid
   population, money-criteria bootstrap, E03.2 overlap, fundability
E  one-minute index stamp convention against the 1s index
F  entry-price gap (next proxy print minus decision close) by arm; no P&L

Run from the Dev root (reads ignored local evidence of the EN564 delivery and the read-only archive):
  python -B docs/research/simulation/2026-11-28-expiry-en574-plan/derivation_diagnostics.py
"""
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
import json
import random
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
STUDY = HERE.parent / "2026-11-28-expiry-en564"
sys.path[:0] = [str(ROOT), str(STUDY), str(ROOT / "python-engine")]

from docs.research.simulation.expiry_replay.bars import BarTape, BarView  # noqa: E402
from docs.research.simulation.expiry_replay.engine import reserve  # noqa: E402
from retest import AFTERNOON, END, Retest  # noqa: E402
from roster import eligible  # noqa: E402

T0, T1 = AFTERNOON, END            # 13:00:00 and 15:00:00
OPEN_0915 = 33300
HORIZONS = (180, 480, 900)
SEED = 20261128


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def share(values):
    return round(sum(v > 0 for v in values) / len(values), 3)


def mean(values):
    return sum(values) / len(values)


def sd(values):
    m = mean(values)
    return (sum((x - m) ** 2 for x in values) / (len(values) - 1)) ** .5


def date_stats(values):
    m, s = mean(values), sd(values)
    ordered = sorted(values)
    return dict(dates=len(values), mean=round(m, 3), sd=round(s, 3), t=round(m / (s / len(values) ** .5), 2),
                positive=sum(v > 0 for v in values), median=round(ordered[len(ordered) // 2], 3),
                without_top2=round(mean(ordered[:-2]), 3))


# ---------------------------------------------------------------- committed ledgers
COUNTS = {b: read(STUDY / f"counts-{b}.json") for b in "FGH"}
NIFTY_DATES = sorted(k[6:] for k in COUNTS["F"]["cases"] if k.startswith("NIFTY-"))
LEDGER_HASHES = {}


def books(batch):
    out = {}
    manifest = read(STUDY / f"ledgers-{batch}.json")["files"]
    for path in sorted((STUDY / "_local" / f"books-{batch}").glob("NIFTY-*.json")):
        raw = path.read_bytes()
        digest = sha256(raw).hexdigest()
        if manifest[path.stem] != digest:
            raise ValueError("Local ledger differs from the committed manifest")
        LEDGER_HASHES[f"{batch}/{path.stem}"] = digest
        out[path.stem] = json.loads(raw)["books"]
    return out


def campaigns(data, cell):
    for day, cells in data.items():
        if cell not in cells:
            continue
        book = cells[cell]
        orders = defaultdict(dict)
        for row in book["orders"]:
            orders[row["key"]][row["side"]] = row
        for attempt in book["trace"]:
            pair = orders.get(attempt["key"], {})
            if "BUY" in pair and "SELL" in pair:
                a, b = pair["BUY"], pair["SELL"]
                yield dict(day=day[6:], clock=a["decision"], buy=a["premium"] / 100, reason=b["reason"],
                           gross=(b["premium"] - a["premium"]) / 100, fee=(a["fees"] + b["fees"]) / 100,
                           net=(b["premium"] - a["premium"] - a["fees"] - b["fees"]) / 100)


def section_a():
    arms = {"F": ("return", "first", "opposite", "rolling", "ACCEPTED", "NOT_ACCEPTED_COMPLETE"),
            "G": ("trend", "nontrend", "failure_same", "failure_opposite"),
            "H": ("change", "change_opposite", "morning", "midday", "all-day")}
    out = {}
    for batch, names in arms.items():
        data = books(batch)
        for arm in names:
            row = {}
            for delay in ("0.25s", "3s"):
                rows = list(campaigns(data, f"{arm}|{delay}/1tick/0paise"))
                row[delay] = dict(campaigns=len(rows), gross=round(sum(x["gross"] for x in rows)),
                                  fees=round(sum(x["fee"] for x in rows)), net=round(sum(x["net"] for x in rows)),
                                  fee_per_campaign=round(sum(x["fee"] for x in rows) / len(rows), 1),
                                  mean_buy=round(sum(x["buy"] for x in rows) / len(rows)))
            cues = [c["index_480s"] for cells in data.values() if f"{arm}|0.25s/1tick/0paise" in cells
                    for c in cells[f"{arm}|0.25s/1tick/0paise"]["cohort"].values() if c["index_480s"] is not None]
            row["all_cues_index_480s"] = dict(cues=len(cues), share_positive=share(cues), mean=round(mean(cues), 2))
            out[arm] = row
    return out


# ---------------------------------------------------------------- native R-S episodes
SESSIONS = {key[6:]: (row, spec) for key, row, spec in eligible()
            if key.startswith("NIFTY-") and key[6:] in NIFTY_DATES}
ROSTER = read(STUDY / "roster.json")
ARCHIVE = sqlite3.connect(Path(ROSTER["source"]).resolve().as_uri() + "?mode=ro", uri=True)
ARCHIVE.execute("PRAGMA query_only=1")


def minute_index(day):
    if not day.startswith("2026-"):
        raise PermissionError("Planning reads 2026 minute prices only")
    q = ("SELECT datetime, open, close FROM candles WHERE kind='index' AND underlying='NIFTY' AND expiry='' "
         "AND strike=0 AND opt='' AND interval='1minute' AND datetime>=? AND datetime<=? ORDER BY datetime")
    out = {}
    for stamp, op, close in ARCHIVE.execute(q, (day + " 09:15:00", day + " 15:30:00")):
        h, m, s = map(int, stamp[11:19].split(":"))
        out[h * 3600 + m * 60 + s] = (op, close)
    return out


def minute_forward(mins, t, h):
    """Reference = close of the first minute bar that ends at or after the cue; end = h seconds later."""
    start = ((t + 59) // 60) * 60 - 60
    a, b = mins.get(start), mins.get(start + h)
    return None if a is None or b is None else b[1] - a[1]


def section_b():
    cov = read(STUDY / "coverage.json")
    rows, null = [], []
    for day in NIFTY_DATES:
        row, spec = SESSIONS[day]
        tape = BarTape(spec)
        source = Retest(cov["selected_mode"]["NIFTY"], tape.spec.tariff, row["step"])
        for t in range(T0, T1):
            source(BarView(tape, t, 1, True))
        day_open = tape.raw[tape.spot][0].open

        def at(t):
            return BarView(tape, t, 1, True).latest(tape.spot, 1)

        def forward(t, h):
            a, b = at(t), at(t + h)
            return None if a is None or b is None or b.end != t + h - 1 else b.close - a.close

        for event in (x for x in source.events if x["rule"] == "episode"):
            episode = event["episode"]
            for stage in ("break", "return", "failure"):
                if stage not in episode or at(episode[stage]) is None:
                    continue
                t = episode[stage]
                move = at(t).close - day_open
                rows.append(dict(day=day, stage=stage, t=t, side=episode["side"], day_move=move,
                                 out={h: forward(t, h) for h in HORIZONS}))
        for t in range(T0 + 1, T1, 60):
            a = at(t)
            if a is None or a.end != t - 1:
                continue
            d = 1 if a.close > day_open else -1
            null.append(dict(day=day, out={h: None if forward(t, h) is None else d * forward(t, h) for h in HORIZONS}))
    result = {}
    for stage in ("break", "return", "failure"):
        picked = [r for r in rows if r["stage"] == stage]
        result[stage] = dict(episodes=len(picked), continuation={
            h: dict(share=share([r["side"] * r["out"][h] for r in picked if r["out"][h] is not None]),
                    mean=round(mean([r["side"] * r["out"][h] for r in picked if r["out"][h] is not None]), 2))
            for h in HORIZONS})
    result["null_day_direction"] = {h: dict(
        share=share([x["out"][h] for x in null if x["out"][h] is not None]),
        mean=round(mean([x["out"][h] for x in null if x["out"][h] is not None]), 2)) for h in HORIZONS}
    for label, keep in (("return_against_day", lambda r: r["side"] * r["day_move"] <= 0),
                        ("return_with_day", lambda r: r["side"] * r["day_move"] > 0)):
        picked = [r for r in rows if r["stage"] == "return" and keep(r)]
        block = {}
        for h in HORIZONS:
            usable = [r for r in picked if r["out"][h] is not None]
            in_day = [r["out"][h] * (1 if r["day_move"] > 0 else -1) for r in usable]
            per = defaultdict(list)
            for r, v in zip(usable, in_day):
                per[r["day"]].append(v)
            excess = [mean(v) - mean([x["out"][h] for x in null if x["day"] == d and x["out"][h] is not None])
                      for d, v in per.items()]
            block[h] = dict(cues=len(usable), break_continuation_share=share([r["side"] * r["out"][h] for r in usable]),
                            day_direction_share=share(in_day), day_direction_mean=round(mean(in_day), 2),
                            excess_over_same_date_null=date_stats(excess))
        result[label] = block
    keys = {(r["day"], r["t"]): r["side"] * r["day_move"] <= 0 for r in rows}
    return result, keys


def section_c(against):
    out = {}
    for batch, arm in (("F", "opposite"), ("F", "return"), ("G", "failure_opposite")):
        data = books(batch)
        for delay, ticks, extra in (("0.25s", 1, 0), ("3s", 1, 0), ("0.25s", 3, 0), ("3s", 1, 500)):
            cell = f"{arm}|{delay}/{ticks}tick/{extra}paise"
            groups = defaultdict(list)
            for x in campaigns(data, cell):
                key = (x["day"], x["clock"])
                if key not in against:
                    raise ValueError("Committed campaign lacks a reconstructed episode")
                groups["break_against_day" if against[key] else "break_with_day"].append(x)
            for name, rows in groups.items():
                per = defaultdict(float)
                for x in rows:
                    per[x["day"]] += x["net"]
                ordered = sorted(per.values(), reverse=True)
                out[f"{cell}|{name}"] = dict(campaigns=len(rows), funded_dates=len(per),
                                              gross=round(sum(x["gross"] for x in rows)),
                                              fees=round(sum(x["fee"] for x in rows)),
                                              net=round(sum(x["net"] for x in rows)),
                                              net_without_top2=round(sum(ordered[2:])),
                                              mean_buy=round(sum(x["buy"] for x in rows) / len(rows)),
                                              exits=dict(Counter(x["reason"] for x in rows)))
    return out


# ---------------------------------------------------------------- parity underlying
def positive_closes(bars):
    return {b.end: b.close for b in bars if b.volume and b.volume > 0}


def latest_within(series, end, age):
    for k in range(end, end - age, -1):
        if k in series:
            return series[k]
    return None


def probes(obs, need, gap_limit=5):
    """Close-only R-S-shaped probe episodes on {bar_end: value}. Mirrors retest.Retest clocks:
    selection at hh:mm:01; eleven 60 s segments of observations ending at t-1; H/L = extreme closes of
    the last five; ATR = mean of ten true ranges; K = max(.05, .25 ATR); break = previous <= K < current
    side*(U-edge) with both observations after selection and <= 5 s apart (up checked first); 120 s
    refractory from any break; return = first later changed observation with side*(U-edge) <= 0 by
    break+120 s; an observation gap > 5 s kills the active episode."""
    found, setup, active, prev, locked = [], None, None, None, 0
    for t in range(T0 + 1, T1):
        if active and t > active["break"] + 120:
            active = None
        if (t - 1 - T0) % 60 == 0 and active is None:
            setup = None
            if t >= locked:
                left, segments = t - 1 - 660, []
                for j in range(11):
                    a = left + 60 * j
                    values = [obs[e] for e in range(a + 1, a + 61) if e in obs]
                    if len(values) < need:
                        break
                    segments.append((max(values), min(values), values[-1]))
                if len(segments) == 11:
                    high = max(s[0] for s in segments[-5:])
                    low = min(s[1] for s in segments[-5:])
                    atr = sum(max(h - l, abs(h - p[2]), abs(l - p[2]))
                              for p, (h, l, _) in zip(segments, segments[1:])) / 10
                    if high > low:
                        setup = dict(clock=t, high=high, low=low, atr=atr, k=max(.05, .25 * atr))
        if t - 1 not in obs:
            continue
        value = obs[t - 1]
        if prev is None:
            prev = (t, value)
            continue
        gap = t - prev[0]
        if active:
            if gap > gap_limit:
                active = None
            elif active["side"] * (value - active["edge"]) <= 0 and value != prev[1]:
                active["return"] = t
                active = None
        elif setup and t >= locked and gap <= gap_limit and prev[0] >= setup["clock"]:
            for side, edge in ((1, setup["high"]), (-1, setup["low"])):
                if side * (prev[1] - edge) <= setup["k"] < side * (value - edge):
                    episode = {"break": t, "side": side, "edge": edge, "k": setup["k"], "atr": setup["atr"]}
                    found.append(episode)
                    active, locked, setup = episode, t + 120, None
                    break
        prev = (t, value)
    return found


def section_d():
    context, rows, null_rows, fidelity, episode_file, strike_choice = {}, [], [], [], {}, []
    for day in NIFTY_DATES:
        _, spec = SESSIONS[day]
        tape = BarTape(spec)
        native = {b.end: b.close for b in tape.raw[tape.spot]}
        mins = minute_index(day)
        day_open = mins[OPEN_0915][0]
        strikes = defaultdict(dict)
        for token, meta in tape.options.items():
            strikes[meta["strike"]][meta["type"]] = token
        # causal strike: only pairs whose two legs each printed positive volume by 09:15:59
        pairs = [k for k, v in strikes.items() if len(v) == 2 and all(
            any(b.volume and b.volume > 0 and b.end <= OPEN_0915 + 59 for b in tape.raw[v[right]])
            for right in ("CE", "PE"))]
        strike = min(pairs, key=lambda k: (abs(k - day_open), k))
        complete = sum(len(v) == 2 for v in strikes.values())
        if complete > 1:
            strike_choice.append(dict(day=day, complete_pairs=complete, eligible_by_091559=len(pairs), strike=strike,
                                      strike_without_rule=min((k for k, v in strikes.items() if len(v) == 2),
                                                              key=lambda k: (abs(k - day_open), k))))
        call, put = (positive_closes(tape.raw[strikes[strike][right]]) for right in ("CE", "PE"))
        synth, errors, fresh2, fresh5, seconds = {}, [], 0, 0, 0
        for end in range(T0 - 700, T1 + 1000):
            a, b = latest_within(call, end, 2), latest_within(put, end, 2)
            if T0 - 700 <= end < T1:
                seconds += 1
                fresh2 += a is not None and b is not None
                fresh5 += latest_within(call, end, 5) is not None and latest_within(put, end, 5) is not None
            if a is not None and b is not None:
                synth[end] = strike + a - b
                if end in native:
                    errors.append(synth[end] - native[end])
        ordered = sorted(errors)
        middle = ordered[len(ordered) // 2]
        lags = {}
        common = [e for e in range(T0, T1) if e in synth and e - 1 in synth]
        for lag in range(-5, 6):
            xs, ys = [], []
            for e in common:
                if e + lag in native and e + lag - 1 in native:
                    xs.append(synth[e] - synth[e - 1])
                    ys.append(native[e + lag] - native[e + lag - 1])
            mx, my = mean(xs), mean(ys)
            cross = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
            vx = sum((x - mx) ** 2 for x in xs)
            vy = sum((y - my) ** 2 for y in ys)
            lags[lag] = cross / (vx * vy) ** .5
        native_eps, synth_eps = probes(native, 54), probes(synth, 48)
        used, matched = set(), 0
        for a in native_eps:
            for i, b in enumerate(synth_eps):
                if i not in used and a["side"] == b["side"] and abs(a["break"] - b["break"]) <= 15:
                    used.add(i)
                    matched += 1
                    break
        fidelity.append(dict(day=day, strike=strike, fresh2=fresh2 / seconds, fresh5=fresh5 / seconds,
                             offset=middle, mad=sorted(abs(x - middle) for x in errors)[len(errors) // 2],
                             lags=lags, native=len(native_eps), synth=len(synth_eps), matched=matched))
        listed = []
        for name, episodes, obs in (("native_close", native_eps, native), ("parity", synth_eps, synth)):
            for episode in episodes:
                record = {"break": episode["break"], "side": episode["side"], "return": episode.get("return")}
                if "return" in episode:
                    t = episode["return"]
                    d = 1 if obs[t - 1] > day_open else -1
                    record.update(day_direction=d, counter_day=episode["side"] != d)
                    rows.append(dict(source=name, day=day, t=t, side=episode["side"], d=d, atr=episode["atr"],
                                     out={h: minute_forward(mins, t, h) for h in HORIZONS}))
                if name == "parity":
                    listed.append(record)
        episode_file[day] = dict(strike=strike, day_open=day_open, episodes=listed)
        for t in range(T0 + 1, T1, 60):
            if t - 1 not in synth:
                continue
            d = 1 if synth[t - 1] > day_open else -1
            null_rows.append(dict(day=day, d=d, out={h: minute_forward(mins, t, h) for h in HORIZONS}))
        context[day] = dict(tape=tape, mins=mins, synth=synth, day_open=day_open, strike=strike,
                            tokens=strikes[strike])
    result = {}
    middle = lambda v: sorted(v)[len(v) // 2]
    result["multi_strike_choice"] = strike_choice
    result["fidelity"] = dict(
        dates=len(fidelity),
        both_legs_fresh_2s_share_median=round(middle([f["fresh2"] for f in fidelity]), 3),
        both_legs_fresh_2s_share_min=round(min(f["fresh2"] for f in fidelity), 3),
        dates_fresh_2s_at_least_80pct=sum(f["fresh2"] >= .8 for f in fidelity),
        offset_points_median=round(middle([f["offset"] for f in fidelity]), 2),
        offset_points_range=[round(min(f["offset"] for f in fidelity), 2), round(max(f["offset"] for f in fidelity), 2)],
        within_day_mad_median=round(middle([f["mad"] for f in fidelity]), 2),
        one_second_change_correlation_by_lag={lag: round(middle([f["lags"][lag] for f in fidelity]), 3)
                                              for lag in range(-5, 6)},
        lag_sign="positive lag means parity moves before native",
        breaks_native=sum(f["native"] for f in fidelity), breaks_parity=sum(f["synth"] for f in fidelity),
        same_side_within_15s=sum(f["matched"] for f in fidelity))
    nullby = defaultdict(list)
    for r in null_rows:
        nullby[r["day"]].append(r)
    for name in ("native_close", "parity"):
        picked = [r for r in rows if r["source"] == name]
        block = {"all_returns_continuation": {h: dict(
            cues=len([r for r in picked if r["out"][h] is not None]),
            share=share([r["side"] * r["out"][h] for r in picked if r["out"][h] is not None]),
            mean=round(mean([r["side"] * r["out"][h] for r in picked if r["out"][h] is not None]), 2))
            for h in HORIZONS}}
        for label, keep in (("counter_day", lambda r: r["side"] != r["d"]), ("with_day", lambda r: r["side"] == r["d"])):
            sub = {}
            for h in HORIZONS:
                per = defaultdict(list)
                for r in picked:
                    if keep(r) and r["out"][h] is not None:
                        per[r["day"]].append(r["d"] * r["out"][h])
                excess = [mean(v) - mean([x["d"] * x["out"][h] for x in nullby[d] if x["out"][h] is not None])
                          for d, v in per.items()]
                values = [x for v in per.values() for x in v]
                sub[h] = dict(cues=len(values), day_direction_share=share(values),
                              day_direction_mean=round(mean(values), 2), excess_points=date_stats(excess))
            block[label] = sub
        result[name] = block

    # primary estimand: parity counter-day returns, 480 s, ATR units
    counter = [r for r in rows if r["source"] == "parity" and r["side"] != r["d"]]
    by_day = defaultdict(list)
    for r in counter:
        by_day[r["day"]].append(r["t"])
    scale = {}
    for day in by_day:
        atrs = sorted(r["atr"] for r in rows if r["source"] == "parity" and r["day"] == day)
        scale[day] = atrs[len(atrs) // 2]

    def value(day, t):
        c = context[day]
        if t - 1 not in c["synth"]:
            return None
        f = minute_forward(c["mins"], t, 480)
        return None if f is None else (1 if c["synth"][t - 1] > c["day_open"] else -1) * f

    nullmean = {}
    for day in by_day:
        got = [value(day, t) for t in range(T0 + 1, T1, 60)]
        nullmean[day] = mean([x for x in got if x is not None])

    def statistic(sets, scaled=True):
        out = []
        for day, clocks in sets.items():
            got = [value(day, t) for t in clocks]
            got = [x for x in got if x is not None]
            if got:
                e = mean(got) - nullmean[day]
                out.append(e / scale[day] if scaled else e)
        return out

    observed = statistic(by_day)
    target = mean(observed)
    cache = {day: {t: value(day, t) for t in range(T0 + 1, T1)} for day in by_day}
    span, rng, draws, hits, dist = T1 - T0 - 1, random.Random(SEED), 5000, 0, []
    for _ in range(draws):
        vals = []
        for day, clocks in by_day.items():
            shift = rng.randrange(span)
            got = [cache[day][T0 + 1 + (t - T0 - 1 + shift) % span] for t in clocks]
            got = [x for x in got if x is not None]
            if got:
                vals.append((mean(got) - nullmean[day]) / scale[day])
        m = mean(vals)
        dist.append(m)
        hits += m >= target
    dist.sort()
    result["primary_estimand_atr"] = date_stats(observed) | dict(
        circular_shift_placebo=dict(draws=draws, seed=SEED, p_one_sided=round((hits + 1) / (draws + 1), 4),
                                    placebo_mean=round(mean(dist), 3), placebo_q95=round(dist[int(.95 * draws)], 3)))

    def power(values, n, factor, reps=4000, seed=1):
        gen = random.Random(seed)
        centre = mean(values)
        base = [x - centre + factor * centre for x in values]
        passed = 0
        for _ in range(reps):
            sample = [gen.choice(base) for _ in range(n)]
            s = sd(sample)
            passed += s > 0 and mean(sample) / (s / n ** .5) > 1.677
        return round(passed / reps, 2)

    result["bootstrap_power_one_sided_5pct"] = {
        f"n={n}": {f"effect_x{f}": power(observed, n, f) for f in (1.0, .5, .33, 0.0)} for n in (30, 40, 48)}

    # trailing-move matched control: is the effect any short counter-day pullback?
    def trailing_matched(lag, horizon, parts=5):
        points, atrs, cues, offsets, percentiles = [], [], 0, [], []
        for day, clocks in by_day.items():
            c = context[day]
            series_u, op = c["synth"], c["day_open"]

            def direction(t):
                return 1 if series_u[t - 1] > op else -1

            def change(t):
                return direction(t) * (series_u[t - 1] - series_u[t - 1 - lag])

            def outcome(t):
                f = minute_forward(c["mins"], t, horizon)
                return None if f is None else direction(t) * f

            pool = [(change(t), outcome(t), t) for t in range(T0 + 1, T1)
                    if t - 1 in series_u and t - 1 - lag in series_u and outcome(t) is not None]
            ranked = sorted(p[0] for p in pool)
            edges = [ranked[len(ranked) * q // parts] for q in range(1, parts)]
            bins = defaultdict(list)
            for r, v, t in pool:
                bins[bisect_right(edges, r)].append((v, t, r))
            diffs = []
            for t in clocks:
                if t - 1 - lag not in series_u or outcome(t) is None:
                    continue
                matched = [(v, r) for v, s, r in bins[bisect_right(edges, change(t))] if abs(s - t) > 60]
                if matched:
                    diffs.append(outcome(t) - mean([v for v, _ in matched]))
                    offsets.append(change(t) - mean([r for _, r in matched]))
                    percentiles.append(bisect_right(ranked, change(t)) / len(ranked))
            if diffs:
                cues += len(diffs)
                points.append(mean(diffs))
                atrs.append(mean(diffs) / scale[day])

        def deciles(v):
            s = sorted(v)
            return [round(s[int(p * (len(s) - 1))], 3) for p in (.1, .25, .5, .75, .9)]

        return dict(cues=cues, points=date_stats(points), atr=date_stats(atrs),
                    cue_change_minus_matched_bin_mean_points_p10_25_50_75_90=deciles(offsets),
                    cue_percentile_in_date_pool_p10_25_50_75_90=deciles(percentiles))

    result["trailing_move_matched"] = {
        f"lag={lag}s": {h: trailing_matched(lag, h) for h in HORIZONS} for lag in (120, 300)}
    result["trailing_move_matched"]["lag=120s_deciles"] = {h: trailing_matched(120, h, 10) for h in HORIZONS}

    # paid population and fundability
    paid, refused = defaultdict(list), defaultdict(list)
    premiums, intrinsic, spaced, fresh5, afford5 = [], [], 0, 0, 0
    per_day_affordable = []
    for day in by_day:
        c = context[day]
        tape = c["tape"]
        last, taken, count = -10 ** 9, 0, 0
        for r in sorted((x for x in counter if x["day"] == day), key=lambda x: x["t"]):
            token = c["tokens"]["CE" if r["d"] > 0 else "PE"]
            view = BarView(tape, r["t"], 1, True)

            def affordable(bar):
                limit = int(bar.close * 101 // tape.spec.tick_paise) * tape.spec.tick_paise
                return reserve(1, limit, tape.spec.tariff) + tape.spec.tariff.fixed <= 1_000_000

            recent = next((x for x in reversed(view.recent(token, 5, 1))
                           if view.clock - x.observed_end <= 5 and x.volume and x.volume > 0), None)
            if recent is not None:
                fresh5 += 1
                if affordable(recent):
                    afford5 += 1
                    count += 1
                    premiums.append(recent.close)
                    intrinsic.append(r["d"] * (view.latest(tape.spot, 1).close - c["strike"]))
                    if r["t"] >= last + 540 and taken < 6:
                        last, taken = r["t"], taken + 1
            bar = view.latest(token, 1)
            ok = bar is not None and bar.end == r["t"] - 1 and bool(bar.volume and bar.volume > 0) and affordable(bar)
            (paid if ok else refused)[day].append(r["t"])
        per_day_affordable.append(count)
        spaced += taken
    for day in NIFTY_DATES:
        if day not in by_day:
            per_day_affordable.append(0)

    def quant(v):
        s = sorted(v)
        return [round(s[int(p * (len(s) - 1))], 2) for p in (0, .1, .25, .5, .75, .9, 1)]

    result["fundability"] = dict(
        counter_day_cues=len(counter), day_leg_fresh_within_5s=fresh5, and_affordable_one_lot=afford5,
        affordable_per_date_quantiles=quant(per_day_affordable),
        dates_with_affordable=sum(x > 0 for x in per_day_affordable),
        spaced_upper_bound_480s_plus_60s_max6=spaced, premium_per_unit_quantiles=quant(premiums),
        day_leg_intrinsic_points_quantiles=quant(intrinsic), share_in_the_money=share(intrinsic))
    result["paid_population"] = {name: dict(cues=sum(len(v) for v in sets.values()),
                                            atr=date_stats(statistic(sets)),
                                            points=date_stats(statistic(sets, scaled=False)))
                                 for name, sets in (("fresh_at_t_minus_1_and_affordable", paid),
                                                    ("refused_by_that_rule", refused))}
    return result, episode_file, context


def money_bootstrap(against, penalty=None):
    """penalty: rupees per campaign by delay, an approximation of the no-better-than-last-print entry cost."""
    data = books("F")
    per = {}
    for delay in ("0.25s", "3s"):
        cell = f"opposite|{delay}/1tick/0paise"
        acc = {day[6:]: 0.0 for day, cells in data.items() if cell in cells}
        for x in campaigns(data, cell):
            if against[(x["day"], x["clock"])]:
                acc[x["day"]] += x["net"] - (penalty[delay] if penalty else 0.0)
        per[delay] = acc
    days = sorted(per["0.25s"])
    out = {"basis": "committed native-index EN565 opposite arm, counter-day subset; a proxy, not the S1 rule",
           "penalty_rupees_per_campaign": penalty,
           "in_sample_per_date": {k: date_stats(list(v.values())) for k, v in per.items()}}
    for factor in (1.0, .5, 0.0):
        gen = random.Random(5)
        base = {}
        for delay, acc in per.items():
            centre = mean(list(acc.values()))
            base[delay] = {d: v - centre + factor * centre for d, v in acc.items()}
        a = b = c = 0
        for _ in range(4000):
            pick = [gen.choice(days) for _ in range(48)]
            quick = [base["0.25s"][d] for d in pick]
            slow = [base["3s"][d] for d in pick]
            one = sum(quick) > 0 and sum(slow) > 0
            two = sum(sorted(quick)[:-2]) > 0
            a, b, c = a + one, b + two, c + (one and two)
        out[f"n=48 effect_x{factor}"] = dict(net_positive_both_delays=round(a / 4000, 2),
                                              quick_positive_without_top2=round(b / 4000, 2),
                                              both=round(c / 4000, 2))
    return out


def e032_overlap(context, episode_file):
    from expiry_e02 import signal
    total = days = near = cues = 0
    for day in NIFTY_DATES:
        q = ("SELECT datetime,open,high,low,close FROM candles WHERE kind=? AND underlying='NIFTY' AND expiry=? "
             "AND strike=0 AND opt='' AND interval='1minute' AND datetime>=? AND datetime<=? ORDER BY datetime")
        window = (day + " 12:40:00", day + " 15:00:00")
        index = ARCHIVE.execute(q, ("index", "") + window).fetchall()
        expiries = [r[0] for r in ARCHIVE.execute(
            "SELECT DISTINCT expiry FROM candles WHERE kind='future' AND underlying='NIFTY' AND strike=0 AND opt=''"
            " AND expiry>=? AND expiry<=?", (day, day[:4] + "-12-31T")).fetchall()]
        future = {}
        if expiries:
            future = {r[0]: list(r[1:]) for r in ARCHIVE.execute(q, ("future", min(expiries)) + window)}
        bars, fired = [], []
        for stamp, *ohlc in index:
            if stamp not in future:
                continue
            end = datetime.fromisoformat(stamp.replace(" ", "T")) + timedelta(minutes=1)
            bars.append(dict(end=end.isoformat(), s=list(ohlc), f=future[stamp]))
            got = signal(bars[-12:])
            if got is not None:
                fired.append((end.hour * 3600 + end.minute * 60, got.direction))
        total += len(fired)
        days += bool(fired)
        for episode in episode_file[day]["episodes"]:
            if episode.get("counter_day"):
                cues += 1
                near += any(k == episode["day_direction"] and abs(episode["return"] - t) <= 120 for t, k in fired)
    return dict(e032_minute_signals=total, signal_dates=days, parity_counter_day_cues=cues,
                cues_within_120s_same_direction=near,
                note="E03.2 signal on archive minute index and nearest future OHLC; live E03.2 samples 10 s quotes")


def minute_convention():
    """Do stored 1-minute index bars stamped s equal the 1s index over [s, s+60), not over [s-60, s)?"""
    tally = Counter()
    for day in NIFTY_DATES:
        q = ("SELECT datetime, open, high, low, close FROM candles WHERE kind='index' AND underlying='NIFTY' "
             "AND expiry='' AND strike=0 AND opt='' AND interval='1minute' AND datetime>=? AND datetime<=? "
             "ORDER BY datetime")
        _, spec = SESSIONS[day]
        tape = BarTape(spec)
        starts, ends = defaultdict(list), defaultdict(list)
        for b in tape.raw[tape.spot]:
            starts[b.start // 60 * 60].append(b)
            ends[b.start // 60 * 60 + 60].append(b)
        for stamp, *ohlc in ARCHIVE.execute(q, (day + " 09:15:00", day + " 15:29:00")):
            h, m, s = map(int, stamp[11:19].split(":"))
            for name, grid in (("stamp_is_start", starts), ("stamp_is_end", ends)):
                bars = grid.get(h * 3600 + m * 60 + s, [])
                if len(bars) < 55:
                    continue
                tally[name, "minutes"] += 1
                built = (bars[0].open, max(x.high for x in bars), min(x.low for x in bars), bars[-1].close)
                tally[name, "all_four_equal"] += all(abs(a - b) <= .011 for a, b in zip(built, ohlc))
    return {name: dict(minutes=tally[name, "minutes"],
                       share_all_ohlc_equal=round(tally[name, "all_four_equal"] / tally[name, "minutes"], 4))
            for name in ("stamp_is_start", "stamp_is_end")}


def option_stamp_calibration(context):
    """1-minute option closes (strike K, CE and PE, 13:00-15:07, volume > 0) against the last positive-volume
    1s close over [s, s+60) versus [s-60, s). Calibrates the T1 stamp gate; no returns."""
    tally = Counter()
    for day in NIFTY_DATES:
        c = context[day]
        for right in ("CE", "PE"):
            tape, token = c["tape"], c["tokens"][right]
            starts, ends = {}, {}
            for b in tape.raw[token]:
                if b.volume and b.volume > 0:
                    starts[b.start // 60 * 60] = b.close
                    ends[b.start // 60 * 60 + 60] = b.close
            q = ("SELECT datetime, close, volume FROM candles WHERE kind='option' AND underlying='NIFTY' AND expiry=? "
                 "AND strike=? AND opt=? AND interval='1minute' AND datetime>=? AND datetime<=? ORDER BY datetime")
            for stamp, close, volume in ARCHIVE.execute(q, (day, c["strike"], right, day + " 13:00:00", day + " 15:07:00")):
                if not volume or volume <= 0:
                    continue
                h, m, s = map(int, stamp[11:19].split(":"))
                for name, grid in (("stamp_is_start", starts), ("stamp_is_end", ends)):
                    value = grid.get(h * 3600 + m * 60 + s)
                    if value is not None:
                        tally[name, "minutes"] += 1
                        tally[name, "close_within_one_tick"] += abs(value - close) <= .051
    return {name: dict(minutes=tally[name, "minutes"],
                       share_close_within_one_tick=round(tally[name, "close_within_one_tick"] / tally[name, "minutes"], 4))
            for name in ("stamp_is_start", "stamp_is_end")}


def entry_gaps(context, episode_file):
    """Entry-price microstructure only (no exits, no P&L): proxy entry print minus decision close, by arm."""
    def gap(day, t, right, delay):
        c = context[day]
        tape, token = c["tape"], c["tokens"][right]
        bar = BarView(tape, t, 1, True).latest(token, 1)
        if bar is None or bar.end != t - 1 or not (bar.volume and bar.volume > 0):
            return None
        for _, nxt in tape.openings(token, t + delay, t + delay + 2):
            if nxt.start > t:
                return nxt.open - bar.close, (nxt.open - bar.close) / bar.close
        return None

    arms = defaultdict(list)
    for day in NIFTY_DATES:
        c = context[day]
        for e in episode_file[day]["episodes"]:
            if e["return"] is None:
                continue
            t, d = e["return"], e["day_direction"]
            day_leg, other = ("CE", "PE") if d > 0 else ("PE", "CE")
            if e["counter_day"]:
                arms["S1_counter_day_fade_day_leg"].append((day, t, day_leg))
                arms["C_counter_follow_other_leg"].append((day, t, other))
            else:
                arms["C_with_follow_day_leg"].append((day, t, day_leg))
                arms["F_with_fade_other_leg"].append((day, t, other))
        for t in range(T0 + 1, T1):
            if t - 1 in c["synth"]:
                item = (day, t, "CE" if c["synth"][t - 1] > c["day_open"] else "PE")
                arms["every_second_day_leg"].append(item)
                second = t % 60
                if second == 1:
                    arms["every_minute_day_leg"].append(item)   # the :01 grid R1's money null used
                elif second >= 6:
                    arms["clock_second_06_to_59_day_leg"].append(item)
    out = {}
    for delay in (.25, 3.0):
        for name, items in sorted(arms.items()):
            got = [g for g in (gap(day, t, r, delay) for day, t, r in items) if g is not None]
            raw = [x[0] for x in got]
            out[f"{delay}s|{name}"] = dict(
                entries=len(got), mean_rupees_per_unit=round(mean(raw), 4),
                mean_favourable_rupees_per_unit=round(mean([max(-x, 0.0) for x in raw]), 4),
                mean_no_better_than_last_print_rupees_per_unit=round(mean([max(x, 0.0) for x in raw]), 4),
                median_rupees_per_unit=round(sorted(raw)[len(raw) // 2], 3),
                mean_percent=round(100 * mean([x[1] for x in got]), 3),
                share_cheaper=round(sum(x < -1e-9 for x in raw) / len(raw), 3),
                share_dearer=round(sum(x > 1e-9 for x in raw) / len(raw), 3))
    return out


def write(name, value):
    text = json.dumps(value, indent=1, sort_keys=True) + "\n"
    (HERE / name).write_text(text, encoding="utf-8", newline="\n")
    return sha256(text.encode()).hexdigest()


def main():
    a = section_a()
    b, against = section_b()
    c = section_c(against)
    d, episodes, context = section_d()
    gaps = entry_gaps(context, episodes)
    penalty = {k: round(65 * gaps[f"{v}|S1_counter_day_fade_day_leg"]["mean_favourable_rupees_per_unit"], 2)
               for k, v in (("0.25s", "0.25s"), ("3s", "3.0s"))}
    result = dict(
        scope="42 NIFTY 2026 expiries scored in EN564-573; planning derivation only; not fresh evidence",
        dates=NIFTY_DATES, ledger_files_verified=len(LEDGER_HASHES),
        A_committed_anatomy=a, B_native_episodes=b, C_committed_money_split=c,
        D_parity=d, D_money_criteria_bootstrap=money_bootstrap(against),
        D_money_criteria_bootstrap_nblp_penalty=money_bootstrap(against, penalty),
        D_e032_overlap=e032_overlap(context, episodes),
        E_minute_stamp_convention=minute_convention(),
        E_option_stamp_calibration=option_stamp_calibration(context),
        F_entry_price_gaps=gaps)
    h1 = write("derivation-results.json", result)
    h2 = write("derivation-episodes.json", dict(
        rule="parity probes; need=48 observations per 60 s segment; clocks are seconds after midnight IST",
        dates=episodes))
    print("results", h1, "episodes", h2)
    print(json.dumps(d["primary_estimand_atr"]))
    print("counter-day 480s", json.dumps(d["parity"]["counter_day"][480]))
    print("with-day 480s", json.dumps(d["parity"]["with_day"][480]))


if __name__ == "__main__":
    main()

"""EN626/EN631/EN632 pilot on the stored one-second rows. METHOD626P.md.

    python -B seconds626.py freeze                  # sample (timestamps) + inputs; commit before run
    python -B seconds626.py run <results626p.json>
"""
from contextlib import closing
from math import ceil, sqrt
import platform
import sqlite3
import statistics
import sys

import numpy as np

import money618 as M
import promptfill as PF
import score615 as E
import study604 as S
from common630 import GOVERNING, HERE, HISTORY, SIM, hashes
from docs.research.simulation.expiry_replay.bar_replay import (BarRules, FilledBarPosition, _exit,
                                                               price_proxy, too_early)
from docs.research.simulation.expiry_replay.engine import Intent
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

FREEZE = HERE / "freeze626p.json"
RESULTS = HERE / "results626p.json"
EN615_RESULTS = SIM / "2026-11-29-expiry-en615" / "results615.json"
SIDES = ("CHOSEN", "OPPOSITE")
LOT, TICK, BASE_M = 20, 5, 20
DELAYS = (0, 1, 2, 3, 5, 10)
ENTRY_K, FILL_WINDOW, HOLD, FLAT, LAST_SALE = 3, 30, 480, 912 * 60, 914 * 60
LAST_ROW, SPAN, GAP, COVER_TO = 914 * 60 + 59, 900, 60, 510


# ---------------------------------------------------------------- rows
def stamp(day, second):
    return f"{day} {second // 3600:02d}:{second % 3600 // 60:02d}:{second % 60:02d}"


def second_of(text):
    return int(text[11:13]) * 3600 + int(text[14:16]) * 60 + int(text[17:19])


def query(conn, day, strike, right, low, high, fields):
    return conn.execute(
        f"SELECT {fields} FROM candles WHERE kind='option' AND underlying='SENSEX' AND expiry=? AND strike=?"
        " AND opt=? AND interval='1second' AND datetime>=? AND datetime<=? ORDER BY datetime",
        (day, strike, right, stamp(day, low), stamp(day, high))).fetchall()


def sample():
    """The covered signals, from timestamps only."""
    saved = PF.cross_cues()
    out, total = [], 0
    with closing(sqlite3.connect(HISTORY.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        for day, events in sorted(saved.items()):
            for event in events:
                total += 1
                T = event["clock"]
                end = min(T + COVER_TO, LAST_SALE)
                covered = True
                for right in ("CE", "PE"):
                    seen = [second_of(r[0]) for r in query(conn, day, float(event["strike"]), right, T, end,
                                                           "datetime")]
                    points = [T, *seen, end]
                    covered &= bool(seen) and max(b - a for a, b in zip(points, points[1:])) <= GAP
                if covered:
                    out.append(dict(day=day, clock=T, side=event["side"], strike=float(event["strike"]),
                                    right=event["right"]))
    if total != 121:
        raise AssertionError("Expected the 121 CROSS signals")
    return out


def bars_of(rows):
    """[(second, open, high, low, close)] for traded, valid one-second candles."""
    out = []
    for text, o, high, low, c, volume in rows:
        if (all(v is not None and v > 0 for v in (o, high, low, c)) and low <= min(o, c) <= max(o, c) <= high
                and volume is not None and volume > 0):
            out.append((second_of(text), o, high, low, c))
    return out


def seconds_for(conn, day, strike, right, T):
    return bars_of(query(conn, day, strike, right, T - 60, min(T + SPAN, LAST_ROW),
                         "datetime, open, high, low, close, volume"))


# ---------------------------------------------------------------- rules
def up(rupees):
    return price_proxy(rupees, TICK, 0, True)


def down(rupees, ticks):
    return price_proxy(rupees, TICK, ticks, False)


def entry_at(bars, T, k):
    """(second, price) of the high of the first traded second in [T+k, T+30), else None."""
    for second, _, high, _, _ in bars:
        if T + k <= second < T + FILL_WINDOW:
            return second, up(high)
    return None


def limit_fill(bars, T, limit):
    """The resting limit at `limit` paise, live T+1..T+30; needs a print one tick through."""
    for second, _, _, low, _ in bars:
        if T + 1 <= second <= T + FILL_WINDOW and price_proxy(low, TICK, 0, True) <= limit - TICK:
            return second, limit
    return None


class Trade:
    """One lot bought at `paid` per unit in second `second`."""

    def __init__(self, tariff, second, price):
        self.tariff, self.second = tariff, second
        self.premium = price * LOT
        self.buy_fee = tariff.all(self.premium, True)

    def value(self, rupees, ticks):
        gross = down(rupees, ticks) * LOT
        return gross - self.tariff.all(gross, False) - self.premium - self.buy_fee

    def sold(self, bars, from_second, ticks, reason):
        for second, o, *_ in bars:
            if from_second <= second <= LAST_SALE and down(o, ticks) > 0:
                return dict(net=self.value(o, ticks), reason=reason, sale_second=second)
        return dict(net=-self.premium - self.buy_fee, reason="UNRESOLVED", sale_second=None)


def e_sec(trade, bars, ticks, quick=False):
    """Stop, target and time checked on every traded second; sale at the next traded open."""
    end = min(trade.second + HOLD, FLAT)
    for second, *_, close in bars:
        known = second + 1
        if second <= trade.second or known > end:
            continue
        net = trade.value(close, ticks)
        if 100 * net <= -35 * trade.premium:
            return trade.sold(bars, known, ticks, "NET_STOP")
        if quick and known <= trade.second + 120 and 100 * net >= 10 * trade.premium:
            return trade.sold(bars, known, ticks, "QUICK_10")
        if 100 * net >= 50 * trade.premium:
            return trade.sold(bars, known, ticks, "NET_TARGET")
    return trade.sold(bars, end, ticks, "FLAT" if end == FLAT else "H480")


def sixty(trade, bars, ticks):
    """Sold by time only at the first traded second at or after entry + 60 s."""
    return trade.sold(bars, trade.second + 60, ticks, "T60")


def e_min(tape, token, trade, ticks):
    """The engine's own exit rule on minute bars from the same one-second entry."""
    rules = PF.rules(ticks)
    position = FilledBarPosition(Intent(token, trade.premium // LOT, "CROSS"), trade.second, LOT,
                                 trade.premium, trade.buy_fee)
    clock, reason = _exit(tape, PF.SETTINGS, rules, position, 60, 0, None, None)
    for _, bar in tape.openings(token, clock, tape.spec.calendar.last_sale):
        if too_early(bar.start, clock, rules):
            continue
        if down(bar.open, ticks) > 0:
            return dict(net=trade.value(bar.open, ticks), reason=reason, sale_second=bar.start)
    return dict(net=-trade.premium - trade.buy_fee, reason="UNRESOLVED", sale_second=None)


def causal(bars, rule, result):
    """Rows after the sale second must not change a trade."""
    if result["sale_second"] is None:
        return True
    return rule([b for b in bars if b[0] <= result["sale_second"]]) == result


# ---------------------------------------------------------------- reproduction before any one-second outcome
def reproduce_en615(tape_of):
    """The engine exit on minute bars repeats every stored 20-tick chosen sale (C4)."""
    stored = read(EN615_RESULTS)["cue_rows"]["CROSS|SENSEX"]
    done = 0
    for row in stored:
        base = row["isolated"][str(BASE_M)]["CHOSEN"]
        if not base["filled"]:
            continue
        tape = tape_of(row["day"])
        strike, right = row["contracts"]["CHOSEN"].split("-")
        token = next(t for t, m in tape.options.items()
                     if m["type"] == right and m["strike"] == float(strike))
        trade = Trade(tape.spec.tariff, base["entry"], base["premium"] // LOT)
        found = e_min(tape, token, trade, BASE_M)
        if (found["net"], found["sale_second"]) != (base["net"], base["exit"]):
            raise AssertionError(f"Minute exit differs from EN615 {row['day']} {row['clock']} {found} {base}")
        done += 1
    if done < 20:
        raise AssertionError("Fewer than 20 exits reproduced")
    return done


# ---------------------------------------------------------------- EN626
def raw_entry(row, side):
    record = row["isolated"]["1"][side]
    return record["premium"] // LOT - TICK if record["filled"] else None


def fixed_exit_net(tariff, record, price):
    """EN615's 20-tick sale held fixed; only the buy price and its fee change."""
    sale_gross = record["premium"] + record["gross"]
    sale_fee = record["fees"] - tariff.all(record["premium"], True)
    if record["gross"] - record["fees"] != record["net"]:
        raise AssertionError("EN615 record does not reconcile")
    premium = price * LOT
    return sale_gross - sale_fee - premium - tariff.all(premium, True)


def en626(items):
    parity = {s: [] for s in SIDES}
    rows = []
    for item in items:
        row = dict(day=item["day"], clock=item["clock"], sides={})
        for s in SIDES:
            bars, T = item["bars"][s], item["clock"]
            raw = raw_entry(item["stored"], s)
            first = next((b for b in bars if b[0] >= T), None)
            parity[s].append(raw is not None and first is not None and abs(up(first[1]) - raw) <= TICK)
            record = item["stored"]["isolated"][str(BASE_M)][s]
            delays = {}
            for k in DELAYS:
                found = entry_at(bars, T, k)
                if found is None or not record["filled"]:
                    delays[str(k)] = None
                    continue
                second, price = found
                delays[str(k)] = dict(second=second - T, price=price,
                                      over_raw_ticks=(price - raw) / TICK,
                                      net=fixed_exit_net(item["tariff"], record, price))
            row["sides"][s] = dict(raw=raw, first_open=None if first is None else up(first[1]),
                                   ceiling=item["ceiling"][s], delays=delays)
        rows.append(row)
    share = {s: sum(parity[s]) / len(parity[s]) for s in SIDES}
    out = dict(rows=rows, parity_share=share, parity_pass=share["CHOSEN"] >= .9, delays={})
    common = [r for r in rows if all(r["sides"]["CHOSEN"]["delays"][str(k)] for k in DELAYS)]
    for k in DELAYS:
        key = str(k)
        filled = [r for r in rows if r["sides"]["CHOSEN"]["delays"][key]]
        over = [r["sides"]["CHOSEN"]["delays"][key]["over_raw_ticks"] for r in filled]
        pairs = [(r["day"], r["sides"]["CHOSEN"]["delays"][key]["net"], r["sides"]["OPPOSITE"]["delays"][key]["net"])
                 for r in rows if all(r["sides"][s]["delays"][key] for s in SIDES)]
        out["delays"][key] = dict(
            filled=len(filled), unfilled=len(rows) - len(filled),
            mean_over_raw_ticks=float(np.mean(over)) if over else None,
            median_over_raw_ticks=float(np.median(over)) if over else None,
            max_over_raw_ticks=max(over) if over else None, above_20_ticks=sum(v > 20 for v in over),
            chosen_net=sum(r["sides"]["CHOSEN"]["delays"][key]["net"] for r in filled),
            chosen_net_common=sum(r["sides"]["CHOSEN"]["delays"][key]["net"] for r in common),
            edge=E.edge(pairs))
    out["common_signals"] = len(common)
    out["entry_3_above_ceiling"] = sum(
        r["sides"]["CHOSEN"]["delays"]["3"]["price"] > r["sides"]["CHOSEN"]["ceiling"] for r in rows
        if r["sides"]["CHOSEN"]["delays"]["3"])
    out["standard_20_tick_chosen_net"] = sum(
        i["stored"]["isolated"][str(BASE_M)]["CHOSEN"]["net"] for i in items
        if i["stored"]["isolated"][str(BASE_M)]["CHOSEN"]["filled"])
    a3 = out["delays"]["3"]["mean_over_raw_ticks"]
    out["pilot_mark"] = None if not out["parity_pass"] or a3 is None else int(min(40, max(20, ceil(round(a3, 6)))))
    return out


# ---------------------------------------------------------------- EN631 and EN632
def stats(values, days):
    if not values:
        return dict(signals=0)
    sd = statistics.stdev(values) if len(values) > 1 else None
    return dict(signals=len(values), total=sum(values), mean=statistics.fmean(values), sd=sd,
                t=None if not sd else statistics.fmean(values) / (sd / sqrt(len(values))),
                better=sum(v > 0 for v in values), worse=sum(v < 0 for v in values),
                total_without_best_two=sum(sorted(values)[:-2]),
                by_year={y: sum(v for v, d in zip(values, days) if d[:4] == y)
                         for y in sorted({d[:4] for d in days})})


def en631(items, ticks):
    rows = []
    for item in items:
        found = entry_at(item["bars"]["CHOSEN"], item["clock"], ENTRY_K)
        if found is None:
            rows.append(dict(day=item["day"], clock=item["clock"], filled=False))
            continue
        trade = Trade(item["tariff"], *found)
        bars = item["bars"]["CHOSEN"]
        rules = dict(E_SEC=lambda b, t=trade: e_sec(t, b, ticks),
                     Q1=lambda b, t=trade: e_sec(t, b, ticks, quick=True),
                     Q2=lambda b, t=trade: sixty(t, b, ticks))
        results = {name: rule(bars) for name, rule in rules.items()}
        for name, rule in rules.items():
            if not causal(bars, rule, results[name]):
                raise AssertionError(f"A later row changed {name} {item['day']}")
        results["E_MIN"] = e_min(item["tape"], item["token"]["CHOSEN"], trade, ticks)
        rows.append(dict(day=item["day"], clock=item["clock"], filled=True, entry_second=trade.second -
                         item["clock"], premium=trade.premium, exits=results))
    filled = [r for r in rows if r["filled"]]
    days = [r["day"] for r in filled]

    def difference(a, b):
        return stats([r["exits"][a]["net"] - r["exits"][b]["net"] for r in filled], days)

    return dict(ticks=ticks, rows=rows, unfilled=len(rows) - len(filled),
                totals={n: sum(r["exits"][n]["net"] for r in filled) for n in ("E_MIN", "E_SEC", "Q1", "Q2")},
                e_sec_minus_e_min=difference("E_SEC", "E_MIN"), q1_minus_e_sec=difference("Q1", "E_SEC"),
                q2_minus_e_sec=difference("Q2", "E_SEC"))


def en632(items, ticks):
    rows = []
    for item in items:
        bars, T = item["bars"]["CHOSEN"], item["clock"]
        row = dict(day=item["day"], clock=T, limit=item["signal_close"], prompt=None, limit_book=None)
        prompt = entry_at(bars, T, ENTRY_K)
        if prompt is not None:
            row["prompt"] = e_sec(Trade(item["tariff"], *prompt), bars, ticks)
        rest = limit_fill(bars, T, item["signal_close"])
        if rest is not None:
            trade = Trade(item["tariff"], *rest)
            rule = lambda b, t=trade: e_sec(t, b, ticks)
            row["limit_book"] = dict(rule(bars), fill_second=rest[0] - T)
            if not causal(bars, rule, {k: v for k, v in row["limit_book"].items() if k != "fill_second"}):
                raise AssertionError("A later row changed a limit trade " + item["day"])
        rows.append(row)
    net = lambda r, book: 0 if r[book] is None else r[book]["net"]
    days = [r["day"] for r in rows]
    differences = [net(r, "limit_book") - net(r, "prompt") for r in rows]
    filled = [r for r in rows if r["limit_book"] is not None]
    missed = [r for r in rows if r["limit_book"] is None]
    summary = dict(
        ticks=ticks, signals=len(rows), filled=len(filled), fill_rate=len(filled) / len(rows),
        limit_total=sum(net(r, "limit_book") for r in rows), prompt_total=sum(net(r, "prompt") for r in rows),
        limit_minus_prompt=stats(differences, days),
        limit_minus_prompt_on_filled=sum(net(r, "limit_book") - net(r, "prompt") for r in filled),
        prompt_net_on_filled=sum(net(r, "prompt") for r in filled),
        prompt_net_on_missed=sum(net(r, "prompt") for r in missed), missed=len(missed), rows=rows)
    years = summary["limit_minus_prompt"]["by_year"]
    summary["screen_conditions_not_applied"] = dict(
        fill_rate_at_least_60=summary["fill_rate"] >= .6,
        limit_at_least_prompt=summary["limit_total"] >= summary["prompt_total"],
        in_2025=years.get("2025", 0) >= 0, in_2026=years.get("2026", 0) >= 0,
        without_best_two=summary["limit_minus_prompt"]["total_without_best_two"] >= 0,
        better_on_filled_alone=summary["limit_minus_prompt_on_filled"] > 0)
    return summary


# ---------------------------------------------------------------- run
def load_items(chosen, tape_of):
    stored = {(r["day"], r["clock"]): r for r in read(EN615_RESULTS)["cue_rows"]["CROSS|SENSEX"]}
    items = []
    with closing(sqlite3.connect(HISTORY.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        for cue in chosen:
            S.admitted("SENSEX", cue["day"])                 # exposed roster only
            tape = tape_of(cue["day"])
            row = stored[cue["day"], cue["clock"]]
            item = dict(cue, tape=tape, tariff=tape.spec.tariff, stored=row, bars={}, token={}, ceiling={})
            for s in SIDES:
                strike, right = row["contracts"][s].split("-")
                token = next(t for t, m in tape.options.items()
                             if m["type"] == right and m["strike"] == float(strike))
                signal = next(b for b in tape.raw[token] if b.start == cue["clock"] - 60)
                item["token"][s] = token
                item["ceiling"][s] = int(signal.close * 108 / TICK + 1e-8) * TICK
                if s == "CHOSEN":
                    item["signal_close"] = price_proxy(signal.close, TICK, 0, True)
                item["bars"][s] = seconds_for(conn, cue["day"], float(strike), right, cue["clock"])
            items.append(item)
    return items


def inputs():
    here = [HERE / n for n in ("METHOD626P.md", "seconds626.py", "test_626.py", "check626.py",
                               "common630.py")]
    other = [EN615_RESULTS, SIM / "2026-11-29-expiry-en604" / "EN608-counts.json",
             SIM / "2026-11-29-expiry-sensex-open" / "promptfill.py",
             SIM / "2026-11-29-expiry-sensex-open" / "recompute_pf.py",
             SIM / "2026-11-29-expiry-en615" / "score615.py", SIM / "2026-11-29-expiry-en604" / "study604.py"]
    other += sorted(p for p in (SIM / "expiry_replay").glob("*.py") if not p.name.startswith("test_"))
    return here + other + list(GOVERNING)


def tape_cache():
    tapes = {}

    def tape_of(day):
        if day not in tapes:
            tapes[day] = S.make_tape("SENSEX", day)
        return tapes[day]

    return tape_of


def binding():
    return dict(family="EN626-EN631-EN632 pilot", files=hashes(inputs()), sample=sample(),
                reproduced_en615_exits=reproduce_en615(tape_cache()), delays=list(DELAYS),
                python=platform.python_version(), numpy=np.__version__)


def run(target):
    committed(FREEZE)
    frozen = read(FREEZE)
    if frozen != binding():
        raise ValueError("Frozen inputs or method differ")
    if RESULTS.exists():
        raise FileExistsError("The pilot was already scored")
    items = load_items(frozen["sample"], tape_cache())
    first = en626(items)
    mark = first["pilot_mark"]
    if mark is None:
        raise SystemExit(f"DATA_MISMATCH or no mark: {first['parity_share']}")
    marks = sorted({mark, BASE_M})
    value = dict(
        family="EN626, EN631, EN632 pilot", freeze_sha256=digest(FREEZE), units="paise unless stated",
        label="PILOT on 11 of 121 signals; ALREADY_READ first seconds; no verdict, screen or forward arm",
        reproduced_en615_exits=frozen["reproduced_en615_exits"],
        one_second_rows={f"{i['day']} {i['clock']}": {s: len(i["bars"][s]) for s in SIDES} for i in items},
        en626=first, en631={str(m): en631(items, m) for m in marks},
        en632={str(m): en632(items, m) for m in marks})
    write_new(HERE / target, value)
    print("parity", first["parity_share"], "A3", first["delays"]["3"]["mean_over_raw_ticks"], "mark", mark)


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        write_new(FREEZE, binding())
        print("freeze written", len(read(FREEZE)["sample"]), "signals")
    elif sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        raise ValueError(sys.argv[1])

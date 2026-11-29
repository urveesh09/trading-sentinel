"""Small one-second cross-check of the decision-minute open. It cannot change a verdict.

For each of the 121 CROSS cues whose contract has a traded one-second row in
seconds 0-5 after the decision T (ticks are positive when a real order would pay
more than the minute open):
  after_1s : open of the first traded row in seconds 1-5, minus the minute open
  worst_6s : highest traded price in seconds 0-5, minus the minute open
  first_trade_second : when the contract first traded after T
Bar stamp: does the minute open equal the first one-second open of [T, T+60)
(bars stamped at their start) or of [T-60, T) (stamped at their end)?

    python -B second_check.py <new-receipt.json>
"""
from hashlib import sha256
from pathlib import Path
from statistics import median
import json
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
QUERY = ("SELECT datetime, open, high FROM candles WHERE kind='option' AND underlying='SENSEX' AND expiry=?"
         " AND strike=? AND opt=? AND interval=? AND datetime>=? AND datetime<? AND volume>0 ORDER BY datetime")


def stamp(day, second):
    return f"{day} {second // 3600:02d}:{second % 3600 // 60:02d}:{second % 60:02d}"


def second_of(text):
    return int(text[11:13]) * 3600 + int(text[14:16]) * 60 + int(text[17:19])


def measure(clock, minute_open, tick, before, after):
    """`before`/`after` are traded one-second rows (second, open, high) around the decision."""
    early = [r for r in after if r[0] < clock + 6]
    if not early:
        return None
    ticks = lambda price: round((price - minute_open) / tick, 2)
    later = [r for r in early if r[0] >= clock + 1]
    return dict(first_trade_second=after[0][0] - clock,
                after_1s_ticks=ticks(later[0][1]) if later else None,
                worst_6s_ticks=ticks(max(r[2] for r in early)),
                open_matches_start_stamp=abs(after[0][1] - minute_open) < 1e-9,
                open_matches_end_stamp=bool(before) and abs(before[0][1] - minute_open) < 1e-9)


def spread(values):
    if not values:
        return None
    return dict(n=len(values), median=median(values), maximum=max(values), minimum=min(values),
                above_1=sum(v > 1 for v in values), above_10=sum(v > 10 for v in values),
                above_20=sum(v > 20 for v in values))


def minute_open(index_day, cue):
    """The decision-minute open of the cue contract, from EN584's sealed minute snapshot."""
    path = SIM / "2026-11-29-expiry-en584" / "_local" / "benchmark-minute" / f"SENSEX-{index_day}.sqlite"
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        rows = conn.execute(
            "SELECT open FROM candles WHERE kind='option' AND underlying='SENSEX' AND expiry=? AND strike=?"
            " AND opt=? AND interval='1minute' AND datetime=? AND volume>0",
            (index_day, cue["strike"], cue["right"], stamp(index_day, cue["clock"]))).fetchall()
    finally:
        conn.close()
    if len(rows) != 1:
        raise ValueError(f"No single traded decision-minute bar {index_day} {cue['clock']}")
    return rows[0][0]


def main(target):
    cross = json.loads((SIM / "2026-11-29-expiry-en604" / "EN608-counts.json").read_text(encoding="utf-8"))
    source = Path(json.loads((SIM / "2026-11-28-expiry-en564/roster.json").read_text(encoding="utf-8"))["source"])
    coverage = json.loads((SIM / "2026-11-27-expiry-en476/economics-coverage43.json").read_text(
        encoding="utf-8"))["days"]["SENSEX"]
    conn = sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)
    rows, read_rows, cues = [], [], 0
    for session in cross["sessions"].values():
        for cue in session.get("profiles_by_fee", {}).get("0", {}).get("CROSS_OPEN", []):
            cues += 1
            day, clock = session["day"], cue["clock"]
            opened = minute_open(day, cue)

            def seconds(low, high):
                found = conn.execute(QUERY, (day, cue["strike"], cue["right"], "1second",
                                             stamp(day, low), stamp(day, high))).fetchall()
                read_rows.extend(found)
                return [(second_of(t), o, h) for t, o, h in found]

            after = seconds(clock, clock + 60)
            if not any(r[0] < clock + 6 for r in after):
                continue
            value = measure(clock, opened, coverage[day]["tick_reference_paise"] / 100,
                            seconds(clock - 60, clock), after)
            rows.append(dict(day=day, clock=clock, strike=cue["strike"], right=cue["right"],
                             minute_open=opened, **value))
    conn.close()
    value = dict(check="One-second cross-check of the decision-minute open; cannot change a verdict",
                 cues=cues, covered=len(rows), covered_dates=len({r["day"] for r in rows}),
                 first_trade_second=spread([r["first_trade_second"] for r in rows]),
                 after_1s_ticks=spread([r["after_1s_ticks"] for r in rows if r["after_1s_ticks"] is not None]),
                 worst_6s_ticks=spread([r["worst_6s_ticks"] for r in rows]),
                 minute_open_equals_start_stamp=sum(r["open_matches_start_stamp"] for r in rows),
                 minute_open_equals_end_stamp=sum(r["open_matches_end_stamp"] for r in rows),
                 rows=rows, one_second_rows_sha256=sha256(json.dumps(read_rows).encode()).hexdigest(),
                 limit="Entry side only; trade prints, not quotes; no queue or order latency")
    path = HERE / target
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")
    print({k: v for k, v in value.items() if k != "rows"})


if __name__ == "__main__":
    main(sys.argv[1])

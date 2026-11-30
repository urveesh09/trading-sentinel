"""Separate rebuild of EN647 from the raw history rows and the saved book files. Imports nothing from the study.

    python -B check647.py <results647.json> <out.json>
"""
from pathlib import Path
import json
import sqlite3
import sys

SIM = Path(__file__).resolve().parent.parent
HIST = Path.home() / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
COUNTS = json.loads((SIM / "2026-11-29-expiry-en584/benchmark-counts.json").read_text(encoding="utf-8"))["SENSEX"]["sessions"]
conn = sqlite3.connect(HIST.resolve().as_uri() + "?mode=ro", uri=True)
conn.execute("PRAGMA query_only=1")


def stale_at(day, expiry, clock):
    row = conn.execute("SELECT close, volume FROM candles WHERE kind='future' AND underlying='SENSEX' AND interval='1minute' "
                       "AND expiry=? AND datetime=?", (expiry, f"{day} {clock // 3600:02d}:{clock % 3600 // 60:02d}:00")).fetchone()
    return row is None or not row[0] or row[0] <= 0 or not row[1] or row[1] <= 0


def main(results, out_path):
    mine = json.loads(Path(results).read_text(encoding="utf-8"))
    rows = {(r["day"], r["clock"]): r for r in mine["per_cue"]}
    mismatches, cues, either, last_n, prev_n = [], 0, 0, 0, 0
    for day in sorted(COUNTS):
        clocks = COUNTS[day]["clocks"]["E03.2_RAW"]
        if not clocks:
            continue
        expiry = conn.execute("SELECT MIN(expiry) FROM candles WHERE kind='future' AND underlying='SENSEX' AND interval='1minute' "
                              "AND substr(datetime,1,10)=? AND expiry>=?", (day, day)).fetchone()[0]
        for clock, _ in clocks:
            last, prev = stale_at(day, expiry, clock - 60), stale_at(day, expiry, clock - 120)
            cues += 1
            either += last or prev
            last_n += last
            prev_n += prev
            r = rows[(day, clock)]
            if (r["last_bar_stale"], r["previous_bar_stale"], r["either_stale"]) != (last, prev, last or prev):
                mismatches.append((day, clock))
    net = 0
    for day in sorted(COUNTS):
        book = json.loads((SIM / f"2026-11-29-expiry-sensex-open/_local/books/SENSEX-{day}.json").read_text(encoding="utf-8"))["books"]
        net += book["E032|CHOSEN|PROMPT|1"]["realized_net"]
    ok = (cues == mine["cues"] and either == mine["either_stale"] and last_n == mine["last_bar_stale"]
          and prev_n == mine["previous_bar_stale"] and abs(net / 100 - mine["prompt_book"]["net_rupees"]) < 1e-9)
    recommendation = "NIFTY_ONLY" if (cues and either / cues > 0.20) or net <= 0 else "KEEP_SENSEX_WITH_CAVEAT"
    out = dict(cues=cues, either_stale=either, last_bar_stale=last_n, previous_bar_stale=prev_n, prompt_net_rupees=net / 100,
               recommendation=recommendation, mismatches=mismatches, totals_match=ok,
               recommendation_matches=recommendation == mine["decision"]["recommendation"])
    Path(out_path).write_bytes((json.dumps(out, indent=1) + "\n").encode("utf-8"))
    print(out["recommendation"], "cues", cues, "stale", either, "mismatches", len(mismatches), "totals match", ok)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

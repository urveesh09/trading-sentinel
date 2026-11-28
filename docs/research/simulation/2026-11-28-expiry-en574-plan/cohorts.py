"""Freeze the EN574-EN583 cohort register from metadata only.

Reads the committed EN564 roster, and from the read-only archive: option series identities, row
counts and first/last clocks, a positive-volume flag count for the chosen strike's legs before
09:16, plus the minute-index row count. The one price read on a not-yet-studied
date is the 09:15 minute index OPEN, used only to confirm that the stored strike is the causal
opening-ATM strike of the downloader (|strike - open| <= half a strike step); the price is not saved.
No option price, volume or OI column is selected and no forward move is computed.

The NIFTY 2024-2025 split is a deterministic interleave by date: positions 1,3,5,... form T1
(transfer and development), positions 2,4,6,... form C1 (sealed single-shot confirmation).
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
import sqlite3

HERE = Path(__file__).resolve().parent
ROSTER = HERE.parent / "2026-11-28-expiry-en564" / "roster.json"
STEP = {"NIFTY": 50, "SENSEX": 100}
CHANGES = ("2024-11-20", "2025-09-01")   # weekly-expiry/ELM reform; expiry weekday change


def period(day):
    return "pre_2024-11-20" if day < CHANGES[0] else "2024-11-20_to_2025-08-31" if day < CHANGES[1] else "from_2025-09-01"


def main():
    roster = json.loads(ROSTER.read_text(encoding="utf-8"))
    archive = sqlite3.connect(Path(roster["source"]).resolve().as_uri() + "?mode=ro", uri=True)
    archive.execute("PRAGMA query_only=1")
    exposed = [r for r in roster["sessions"] if r["status"] == "EXPOSED"]
    meta = {}
    for row in exposed:
        index, day = row["index"], row["date"]
        series = archive.execute(
            "SELECT strike, opt, count(*), sum(substr(datetime,12,8)>='13:00:00' AND substr(datetime,12,8)<'15:00:00'),"
            " sum(substr(datetime,12,8)>='15:13:00' AND substr(datetime,12,8)<='15:14:59')"
            " FROM candles WHERE kind='option' AND underlying=? AND expiry=? AND interval='1second'"
            " AND datetime>=? AND datetime<=? GROUP BY strike, opt", (index, day, day, day + " 23:59:59")).fetchall()
        where = ("FROM candles WHERE kind='index' AND underlying=? AND expiry='' AND strike=0 AND opt=''"
                 " AND interval=? AND datetime>=? AND datetime<=?")
        minutes = archive.execute("SELECT count(DISTINCT substr(datetime,12,5)) " + where,
                                  (index, "1minute", day + " 12:49:00", day + " 15:14:00")).fetchone()[0]
        native_seconds = archive.execute("SELECT count(*) " + where,
                                         (index, "1second", day + " 13:00:00", day + " 14:59:59")).fetchone()[0]
        opening = archive.execute("SELECT open " + where, (index, "1minute", day + " 09:15:00", day + " 09:15:00")).fetchone()
        legs = defaultdict(dict)
        for strike, side, total, afternoon, tail in series:
            legs[strike][side] = (total, afternoon, tail)
        pairs = sorted(k for k, v in legs.items() if "CE" in v and "PE" in v)
        near = min(pairs, key=lambda k: (abs(k - opening[0]), k)) if pairs and opening else None
        # availability only: did both legs of the chosen strike print positive volume by 09:15:59?
        early = None
        if near is not None:
            early = all(archive.execute(
                "SELECT count(*) FROM candles WHERE kind='option' AND underlying=? AND expiry=? AND strike=? AND opt=?"
                " AND interval='1second' AND datetime>=? AND datetime<=? AND volume>0",
                (index, day, near, side, day + " 09:15:00", day + " 09:15:59")).fetchone()[0] > 0
                for side in ("CE", "PE"))
        meta[f"{index}-{day}"] = dict(
            index=index, date=day, lot=row["lot"], tick=row["tick"], period=period(day),
            option_series=len(series), complete_strikes=len(pairs), both_legs_traded_by_091559=early,
            strike_within_half_step_of_0915_open=None if near is None else abs(near - opening[0]) <= STEP[index] / 2,
            weaker_leg_rows_1300_1500=None if near is None else min(v[1] for v in legs[near].values()),
            both_legs_have_1513_1514_rows=None if near is None else all(v[2] > 0 for v in legs[near].values()),
            minute_index_rows_1249_1514=minutes, native_index_second_rows_1300_1500=native_seconds)
    old = sorted(v["date"] for v in meta.values() if v["index"] == "NIFTY" and v["date"] < "2026-01-01")
    derivation = sorted(k[6:] for k in json.loads(
        (ROSTER.parent / "counts-F.json").read_text(encoding="utf-8"))["cases"] if k.startswith("NIFTY-"))
    now = sorted(v["date"] for v in meta.values() if v["index"] == "NIFTY" and v["date"] >= "2026-01-01")
    cohorts = dict(
        D0_NIFTY_derivation=derivation,
        T1_NIFTY_transfer=old[0::2], C1_NIFTY_sealed_confirmation=old[1::2],
        S1_SENSEX_replication=sorted(v["date"] for v in meta.values() if v["index"] == "SENSEX"),
        NIFTY_2026_exposed_not_used=[d for d in now if d not in derivation],
        never_open=dict(reserved=["NIFTY 2026-11-23", "SENSEX 2026-11-19"],
                        unknown_exposure=sorted(f"{r['index']} {r['date']}" for r in roster["sessions"]
                                                if r["status"] == "UNKNOWN_EXPOSURE")))
    if set(cohorts["T1_NIFTY_transfer"]) & set(cohorts["C1_NIFTY_sealed_confirmation"]):
        raise ValueError("Cohorts overlap")
    summary = {}
    for name in ("D0_NIFTY_derivation", "T1_NIFTY_transfer", "C1_NIFTY_sealed_confirmation", "S1_SENSEX_replication"):
        index = "SENSEX" if "SENSEX" in name else "NIFTY"
        rows = [meta[f"{index}-{d}"] for d in cohorts[name]]
        summary[name] = dict(
            dates=len(rows), first=cohorts[name][0], last=cohorts[name][-1],
            lots=dict(sorted(Counter(str(r["lot"]) for r in rows).items())),
            periods=dict(sorted(Counter(r["period"] for r in rows).items())),
            single_complete_strike=sum(r["complete_strikes"] == 1 for r in rows),
            strike_is_causal_opening_atm=sum(bool(r["strike_within_half_step_of_0915_open"]) for r in rows),
            both_legs_traded_by_091559=sum(bool(r["both_legs_traded_by_091559"]) for r in rows),
            minute_index_complete=sum(r["minute_index_rows_1249_1514"] >= 146 for r in rows),
            weaker_leg_at_least_80pct_rows=sum((r["weaker_leg_rows_1300_1500"] or 0) >= 5760 for r in rows),
            both_legs_have_close_tail=sum(bool(r["both_legs_have_1513_1514_rows"]) for r in rows),
            dates_with_native_index_seconds=sum(r["native_index_second_rows_1300_1500"] > 0 for r in rows))
    result = dict(
        basis="metadata and one 09:15 open check per date; row counts are not the parity coverage gate",
        roster_sha256=sha256(ROSTER.read_bytes()).hexdigest(), summary=summary, cohorts=cohorts, sessions=meta)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    (HERE / "cohort-register.json").write_text(text, encoding="utf-8", newline="\n")
    print(sha256(text.encode()).hexdigest())
    for name, row in summary.items():
        print(name, row)


if __name__ == "__main__":
    main()

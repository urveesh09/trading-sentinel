"""Copy-only mixed snapshots, parity manifests and the committed session register.

Cohorts come from the frozen cohort register. C1 is copied with the
PROSPECTIVE exposure and only row counts and positive-volume flags are read from
it. For D0, T1 and SX the copied option rows are also compared with the EN564
sealed rows inside SQLite.

    python -B sessions574.py build      # once; refuses to overwrite
    python -B sessions574.py verify     # re-hash every manifest and snapshot
"""
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from docs.research.simulation.expiry_replay.bar_snapshot import mixed_snapshot  # noqa: E402
from docs.research.simulation.expiry_replay.cp_underlying import FORMAT, ParitySession  # noqa: E402
from docs.research.simulation.expiry_replay.evidence import Calendar, File, RESERVED, Tariff  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new  # noqa: E402

PLAN = HERE.parent / "2026-11-28-expiry-en574-plan"
EN564 = HERE.parent / "2026-11-28-expiry-en564"
LOCAL = HERE / "_local"
MIXED = LOCAL / "mixed"
REGISTER = HERE / "session-register.json"
COHORTS = {"D0": ("NIFTY", "D0_NIFTY_derivation"), "T1": ("NIFTY", "T1_NIFTY_transfer"),
           "C1": ("NIFTY", "C1_NIFTY_sealed_confirmation"), "SX": ("SENSEX", "S1_SENSEX_replication")}
EXPECTED = {"D0": 42, "T1": 52, "C1": 52, "SX": 63}
# Proposal: a 13:00 entry calendar; flat request 15:13, last sale 15:14.
CALENDAR = Calendar(first_bar=555, last_bar=914, entry_open=13 * 3600, entry_end=15 * 3600,
                    flat=15 * 3600 + 13 * 60, last_sale=15 * 3600 + 14 * 60)
OPTION_ROWS = ("SELECT kind, underlying, expiry, strike, opt, interval, datetime, open, high, low,"
               " close, volume FROM {}.candles WHERE kind='option'")


def cohort_dates():
    register = read(PLAN / "cohort-register.json")
    seen = {}
    for cohort, (underlying, name) in COHORTS.items():
        dates = register["cohorts"][name]
        if len(dates) != EXPECTED[cohort] or len(set(dates)) != len(dates):
            raise ValueError(f"Unexpected {cohort} roster")
        for day in dates:
            if (underlying, day) in RESERVED or (underlying, day) in seen:
                raise ValueError(f"Reserved or repeated date in {cohort}")
            seen[underlying, day] = cohort
            yield cohort, underlying, day


def availability(path):
    """Aggregates only: counts, positive-volume flags and first/last clocks."""
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        result = {}
        for kind, rows, traded, first, last, series in db.execute(
                "SELECT kind, count(*), sum(volume > 0), min(datetime), max(datetime),"
                " count(DISTINCT strike || opt) FROM candles GROUP BY kind"):
            result[kind] = dict(rows=rows, positive_volume_rows=traded or 0, series=series,
                                first=first[11:], last=last[11:])
        return result


def same_option_rows(path, sealed, *, contents):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("ATTACH DATABASE ? AS old", (sealed.resolve().as_uri() + "?mode=ro",))
        counts = [db.execute(f"SELECT count(*) FROM {name}.candles WHERE kind='option'").fetchone()[0]
                  for name in ("main", "old")]
        if counts[0] != counts[1]:
            return False
        if not contents:
            return True
        return all(db.execute(f"SELECT count(*) FROM ({OPTION_ROWS.format(a)} EXCEPT "
                              f"{OPTION_ROWS.format(b)})").fetchone()[0] == 0
                   for a, b in (("main", "old"), ("old", "main")))


def build():
    if REGISTER.exists():
        raise FileExistsError(REGISTER.name)
    committed(EN564 / "session-index.json")
    committed(PLAN / "cohort-register.json")
    index = read(EN564 / "session-index.json")
    source = Path(read(EN564 / "roster.json")["source"])
    MIXED.mkdir(parents=True, exist_ok=True)
    rows = {}
    for cohort, underlying, day in cohort_dates():
        key = f"{underlying}-{day}"
        sealed_manifest = EN564 / "_local" / "sessions" / f"{key}.json"
        File(sealed_manifest, index[key]).verify()
        old = read(sealed_manifest)
        exposure = "PROSPECTIVE" if cohort == "C1" else "EXPOSED"
        target = MIXED / f"{key}.sqlite"
        sha, _ = mixed_snapshot(source, target, underlying, day, exposure=exposure,
                                allow_prospective=cohort == "C1")
        session = ParitySession(day, underlying, old["lot_units"], old["tick_paise"], old["lot_basis"],
                                1, 1, None, CALENDAR, Tariff(**old["tariff"]), File(target, sha),
                                exposure)
        payload = asdict(session)
        payload["database"]["path"] = target.name
        write_new(MIXED / f"{key}.json", dict(format=FORMAT, **payload))
        equal = same_option_rows(target, sealed_manifest.with_suffix(".sqlite"), contents=cohort != "C1")
        if not equal:
            raise ValueError(f"Copied option rows differ from the EN564 sealed rows: {key}")
        rows[key] = dict(cohort=cohort, exposure=exposure, lot_units=old["lot_units"],
                         tick_paise=old["tick_paise"], database_sha256=sha,
                         manifest_sha256=digest(MIXED / f"{key}.json"), availability=availability(target),
                         option_rows_vs_en564="count-only" if cohort == "C1" else "identical")
    repeat = {}
    for key in ("NIFTY-2024-01-11", "NIFTY-2026-11-17"):
        underlying, day = key.split("-", 1)
        again = MIXED / f"repeat-{key}.sqlite"
        sha, _ = mixed_snapshot(source, again, underlying, day)
        again.unlink()
        repeat[key] = sha == rows[key]["database_sha256"]
    if not all(repeat.values()):
        raise ValueError("Mixed snapshot copy is not repeatable")
    write_new(REGISTER, dict(
        scope="Copy-only mixed snapshots. C1 rows are copied and counted only: no U, probe or forward"
              " move was built from them. This file is the committed C1 seal register.",
        archive=str(source), repeat_copy_identical=repeat,
        cohorts={name: sum(r["cohort"] == name for r in rows.values()) for name in COHORTS},
        sessions=rows))
    print("built", len(rows), "mixed snapshots")


def verify():
    register = read(REGISTER)["sessions"]
    for key, row in register.items():
        File(MIXED / f"{key}.json", row["manifest_sha256"]).verify()
        File(MIXED / f"{key}.sqlite", row["database_sha256"]).verify()
    print("verified", len(register), "manifests and snapshots")


def manifests(cohort):
    """Dated manifest paths of one cohort, checked against the register."""
    register = read(REGISTER)["sessions"]
    for key, row in sorted(register.items(), key=lambda item: item[0].split("-", 1)[1]):
        if row["cohort"] == cohort:
            path = MIXED / f"{key}.json"
            File(path, row["manifest_sha256"]).verify()
            yield key.split("-", 1)[1], path


if __name__ == "__main__":
    {"build": build, "verify": verify}[sys.argv[1]]()

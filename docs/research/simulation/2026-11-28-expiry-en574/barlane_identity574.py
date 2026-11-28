"""Rebuild the retained EN564 F/G/H native bar books with the current engine and compare exactly.

Needs the ignored EN564 evidence (_local/sessions and _local/books-*).
"""
import json, sys, hashlib
from dataclasses import replace
ROOT = __import__("pathlib").Path(__file__).resolve().parents[4].as_posix()
EN564 = ROOT + "/docs/research/simulation/2026-11-28-expiry-en564"
sys.path[:0] = [ROOT, EN564]
sys.dont_write_bytecode = True
from study import SCENARIOS, observations, book, eligible, read, HERE, LOCAL
from docs.research.simulation.expiry_replay.bars import BarTape
EN564P = __import__("pathlib").Path(EN564)
WANT = {b: sorted(p.stem for p in (EN564P / "_local" / f"books-{b}").glob("*.json")) for b in ("F", "G", "H")}
cov = read(HERE / "coverage.json")
specs = {key: (row, spec) for key, row, spec in eligible()}
total_books = total_orders = 0
digest = hashlib.sha256()
for batch, keys in WANT.items():
    cases = read(HERE / f"counts-{batch}.json")["cases"]
    for key in keys:
        saved_path = LOCAL / f"books-{batch}" / f"{key}.json"
        if key not in cases or not saved_path.exists():
            print("skip (no committed case)", batch, key); continue
        row, spec = specs[key]
        saved = read(saved_path)["books"]
        tape = BarTape(spec)
        books = {}
        for extra in (0, 500):
            tape.spec = replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + extra))
            signals, _, _ = observations(tape, row, cov["selected_mode"][row["index"]], batch, cases[key])
            for name, (delay, ticks, fee) in SCENARIOS.items():
                if fee == extra:
                    for arm in cases[key]:
                        books[f"{arm}|{name}"] = book(tape, signals[arm], delay, ticks)
        now = json.loads(json.dumps(books))
        if now != saved:
            bad = [k for k in sorted(set(now) | set(saved)) if now.get(k) != saved.get(k)]
            raise SystemExit(f"DIFFERENT {batch} {key}: {len(bad)} books e.g. {bad[:3]}")
        total_books += len(now); total_orders += sum(len(b["orders"]) for b in now.values())
        digest.update(json.dumps(now, sort_keys=True, separators=(",", ":")).encode())
        pass
print(f"BAR LANE IDENTICAL: {total_books} books, {total_orders} orders, sha256 {digest.hexdigest()}")

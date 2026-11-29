"""With the new switch off, the changed engine must reproduce saved books exactly.

Compares only; writes one receipt and no book. money606.verify_freeze is not called:
the engine files changed, so that old freeze check is expected to fail now.

    python -B parity_off.py <new-receipt.json>
"""
from dataclasses import replace
import json
import sys

import cross_open as O
import money606 as MONEY
import benchmark as EN584
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, simulate
from docs.research.simulation.expiry_replay.bars import BarTape
from docs.research.simulation.expiry_replay.engine import Settings

S = O.cross608.S


def same(book, saved):
    return json.loads(json.dumps(book, allow_nan=False)) == saved


def en604(counts):
    frozen = S.read(MONEY.FREEZE)
    phase = S.read(S.HERE / "EN605-results.json")["sessions"]
    cross = S.read(S.HERE / "EN608-counts.json")["sessions"]
    for key, session in (phase | cross).items():
        path = MONEY.BOOKS / (key + ".json")
        if not path.exists():
            continue
        saved = S.read(path)["books"]
        index, day = session["index"], session["day"]
        tape = S.make_tape(index, day)
        spec = tape.spec
        for delay, ticks, fee, nblp in frozen["scenarios"]:
            tape.spec = replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + fee))
            settings, rules = Settings(delay, ttl=60), BarRules(60, ticks, no_better_than_last=nblp)
            for profile in frozen["enabled"][index]:
                enter = MONEY.entry(tape, profile, MONEY.rows_for(session, profile, fee))
                extra = dict(entry_period=10, entry_phase=1) if index == "NIFTY" else {}
                book = simulate(tape, settings, rules, enter, period=60, **extra)
                audit_bars(tape, settings, rules, book)
                for order in book["orders"]:
                    meta = tape.options[order["token"]]
                    order["contract"] = f"{index}-{day}-{meta['strike']:g}-{meta['type']}"
                name = profile + "|" + S.E.scenario_key(delay, ticks, fee, nblp)
                if not same(book, saved[name]):
                    raise AssertionError(f"EN604 book changed: {key} {name}")
                counts["en604_books"] += 1
                counts["en604_orders"] += len(book["orders"])


def en584(counts):
    frozen = EN584.read(EN584.HERE / "benchmark-counts.json")
    coverage = EN584.read(EN584.COVERAGE)["days"]
    for path in sorted((EN584.LOCAL / "benchmark-books").glob("*.json")):
        index, day = path.stem.split("-", 1)
        S.admitted(index, day)
        row = frozen[index]["sessions"][day]
        saved = EN584.read(path)["books"]
        spec = EN584.dated_spec(index, day, coverage[index][day],
                                EN584.LOCAL / "benchmark-minute" / (path.stem + ".sqlite"), row["database_sha256"])
        tape = BarTape(spec)
        for delay, ticks, fee, nblp in EN584.SCENARIOS:
            tape.spec = replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + fee))
            settings, rules = Settings(delay, ttl=60), BarRules(60, ticks, no_better_than_last=nblp)
            for source, cues in row["clocks"].items():
                book = simulate(tape, settings, rules, EN584.policy(tape, source, cues), period=60)
                audit_bars(tape, settings, rules, book)
                if not same(book, saved[f"{source}|{delay}|{ticks}|{fee}|{int(nblp)}"]):
                    raise AssertionError(f"EN584 book changed: {path.stem} {source}")
                counts["en584_books"] += 1
                counts["en584_orders"] += len(book["orders"])


def main():
    counts = dict(en604_books=0, en604_orders=0, en584_books=0, en584_orders=0)
    en584(counts)
    print("EN584", counts, flush=True)
    en604(counts)
    if not counts["en604_orders"] or not counts["en584_orders"]:
        raise AssertionError("A parity set was empty")
    S.result(S.Path(__file__).resolve().parent / sys.argv[1], dict(
        check="Switch off: saved books reproduced exactly", differences=0, **counts))
    print("PASS", counts)


if __name__ == "__main__":
    main()

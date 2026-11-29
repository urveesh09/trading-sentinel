"""Acceptance checks on the shared table. Counts and mismatches only; no order or price result.

    python -B parity594.py <table.json> <new-receipt.json>
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import common594 as C
import predicates594 as P

WINDOWED = (("vec_e032", 780, 900), ("vec_env", 780, 870))


def check(table_path):
    raw = Path(table_path).read_bytes()
    table = json.loads(raw)
    count, removed = Counter(), []
    passes = {i: Counter() for i in C.INDICES}
    for key, day in table["dates"].items():
        for r in day["rows"]:
            mine = dict(valid=r["valid"], invalid=r["invalid"], direction=r["d"],
                        states=dict(zip(P.MARKET, r["states"])))
            allpass = P.passes_without(mine)
            inside = 780 <= r["m"] < 900
            expected = r["invalid"] if not r["valid"] else (r["full"] if inside else "outside_window")
            count["clocks"] += 1
            count["first_refusal_mismatch"] += P.first_refusal(mine) != r["full"]
            count["all_pass_or_direction_mismatch"] += (
                allpass != (r["full"] == "passed") or (allpass and r["d"] != r["full_d"]))
            count["er_or_atr_mismatch_on_passes"] += allpass and (
                r["er"] != r["full_er"] or r["atr"] != r["full_atr"])
            count["original_window_mismatch"] += r["pure"] != expected
            if allpass:
                passes[day["index"]]["whole_day"] += 1
                passes[day["index"]]["inside_1300_1500"] += inside
            for name, low, high in WINDOWED:
                count[f"{name}_unmasked_vs_pure_mismatch"] += r[name] != (r["pure_d"] if low <= r["m"] < high else 0)
            for vector, masked in (("vec_e032", "e032"), ("vec_env", "e03")):
                if r[vector] != r[masked]:
                    if r[masked] == 0:
                        count[f"{masked}_removed_by_option_coverage_mask"] += 1
                        removed.append([key, r["m"], r[vector], masked])
                    else:
                        count[f"{masked}_added_or_flipped"] += 1
    return dict(table_sha256=sha256(raw).hexdigest(), dates=len(table["dates"]),
                production_sha256=table["production_sha256"], pure_identity=table["pure_identity"],
                fullday_identity=table["fullday_identity"], counts=dict(sorted(count.items())),
                all_pass_clocks={k: dict(v) for k, v in passes.items()}, coverage_mask_removals=removed), table


def en585_flags(table):
    """EN585 wrote EARLY_BASE_SIGNAL_ABSENT when its research E03 array was zero (NIFTY 13:00-14:29)."""
    path = C.EN584 / "_local" / "EN585-clock-ledger.json"
    ledger = json.loads(path.read_bytes())["NIFTY"]
    count, differ = Counter(), []
    for day, entry in ledger.items():
        rows = {r["m"]: r for r in table["dates"][f"NIFTY-{day}"]["rows"]}
        for clock, item in entry["funnel"].items():
            minute = int(clock)
            if not 780 <= minute < 870:
                continue
            absent = "EARLY_BASE_SIGNAL_ABSENT" in item["known_flags"]
            count["early_clocks"] += 1
            count["clean_signal_present"] += bool(rows[minute]["e03"])
            if absent != (rows[minute]["e03"] == 0):
                differ.append([day, minute, absent, rows[minute]["e03"]])
    return dict(ledger_sha256=sha256(path.read_bytes()).hexdigest(), dates=len(ledger),
                counts=dict(count), disagreements=differ)


if __name__ == "__main__":
    receipt, table = check(sys.argv[1])
    receipt["en585_early_flags"] = en585_flags(table)
    C.write_new(Path(sys.argv[2]), receipt)
    print(json.dumps(receipt["counts"]))
    print(json.dumps(receipt["all_pass_clocks"]), "mask removals", len(receipt["coverage_mask_removals"]))
    flags = receipt["en585_early_flags"]
    print("EN585 early flags", flags["counts"], "disagreements", len(flags["disagreements"]), flags["disagreements"][:5])

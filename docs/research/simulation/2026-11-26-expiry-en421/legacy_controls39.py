"""Replay the exact inherited comparators and retain the separately archived opening controls."""
import action39 as A
import morning37
from action39 import HERE, P, R


def main():
    output = HERE / "legacy-controls.json"
    if output.exists():
        raise FileExistsError(output)
    index = R.read(P.HERE / "ledger-index34.json")
    comparisons = {}
    for u, books in A.run37.books().items():
        for label in ("B", "L"):
            case = P.REG[f"REF34:{label}"]
            key = f"{case.id}|MINUTE|{u}|PRIMARY"
            item = index[key]
            path = P.CACHE / item["file"]
            assert R.sha(path) == item["sha256"]
            fresh = R.clean(P.score_one(books, case, "PRIMARY"))
            old = R.read(path)
            assert fresh == old, key
            comparisons[key] = dict(status="EXACT_FULL_RECORD", days=len(books), source=item["sha256"],
                                    primary={arm: {k: item[k] for k in ("P", "wallet", "swept", "liq_dd")}
                                             for arm, item in fresh["wallet"].items()})
    archived = R.read(A.run37.HERE / "morning-results.json")
    opening = {}
    for key, item in archived.items():
        if not key.startswith("NIFTY|EN400:") or "|H_SAFE37|ONE" not in key:
            continue
        path = A.run37.HERE / "_local" / "morning" / item["file"]
        assert R.sha(path) == item["sha256"]
        opening[key] = item
    assert len(opening) == 4
    cover = morning37.usable()[1]
    days = sorted(d for d, proof in cover["NIFTY"].items() if proof["eligible"])
    assert len(days) == 151
    assert not any(proof["eligible"] for proof in cover["SENSEX"].values())
    R.atomic(output, dict(B_and_L_full_record=comparisons, strict_morning_dates=days, EN400_archived=opening,
                         status="PASS", note="EN400 reuses exact history and formerly audited outcome records."))
    print(f"Verified {len(comparisons)} complete B/L books and {len(opening)} archived EN400 controls", flush=True)


if __name__ == "__main__":
    main()

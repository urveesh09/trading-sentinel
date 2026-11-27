"""Read-only round-41 integrity/cash and research-efficiency review."""
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("2026-11-27-expiry-en446")


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def paths(x):
    if isinstance(x, dict):
        if isinstance(x.get("days"), list):
            yield x
        for k, v in x.items():
            if k != "days":
                yield from paths(v)
    elif isinstance(x, list):
        for v in x:
            yield from paths(v)


def main():
    target = HERE / "review42.json"
    assert not target.exists(), "Keep prior review receipts"
    delivery = read(OLD / "delivery.json")
    for name, known in delivery["files"].items():
        assert sha256((OLD / name).read_bytes()).hexdigest() == known, name
    counts, archive_receipts = Counter(), []
    for name in ("verification.json", "components-verification.json"):
        receipt = read(OLD / name)
        archive = OLD / "_local" / receipt["archive"]
        assert sha256(archive.read_bytes()).hexdigest() == receipt["sha256"]
        mapping = receipt.get("files", receipt.get("file_hashes"))
        with ZipFile(archive) as z:
            hashes = set()
            for member in z.namelist():
                raw = z.read(member)
                known = member.removesuffix(".json.gz")
                assert sha256(raw).hexdigest() == known
                hashes.add(known)
                obj = json.loads(gzip.decompress(raw))
                counts["archive_members_decoded"] += 1
                for node in paths(obj):
                    rows = node["days"]
                    for row in rows:
                        if not {"opening", "cash", "net", "orders"} <= row.keys():
                            continue
                        cash = row["opening"]
                        for order in row["orders"]:
                            if not {"kind", "gross", "fee", "cash"} <= order.keys():
                                continue
                            assert order["kind"] in ("BUY", "SELL")
                            cash += (order["gross"] if order["kind"] == "SELL" else -order["gross"]) - order["fee"]
                            assert cash == order["cash"]
                            counts["independent_order_cash_steps"] += 1
                        assert cash == row["cash"] and cash-row["opening"] == row["net"]
                        counts["independent_day_cash_checks"] += 1
                    if "metrics" in node and all("net" in row for row in rows):
                        assert sum(row["net"] for row in rows) == node["metrics"]["net"]
                        counts["independent_path_sums"] += 1
            assert set(mapping.values()) <= hashes
        archive_receipts.append(dict(file=archive.name, sha256=receipt["sha256"], members=len(hashes), mapped_files=len(mapping)))
    stages = Counter()
    for family in delivery["families"].values():
        stages[family["stage"]] += len(family["primary_cells"])
    assert sum(stages.values()) == 88
    index = read(OLD / "learn-index.json")
    top = index["SENSEX|EN450:0006"]
    direct = index["SENSEX|CTL450_DIRECT_40"]
    raw_receipt = read(OLD / "verification.json")
    def obj(rec):
        with ZipFile(OLD / "_local" / raw_receipt["archive"]) as z:
            return json.loads(gzip.decompress(z.read(rec["sha256"] + ".json.gz")))
    p, q = obj(top), obj(direct)
    assert p["paths"] == q["paths"]
    summaries = top["outer"]["ADMITTED|PRIMARY"]
    assert [x["net"] for x in summaries] == [685066, 1064057]
    assert summaries[0]["without_top"]["2"] == -159287
    # Algebraic sanity: same-design ridge decomposition does not add a model class.
    rng = np.random.default_rng(42)
    x = np.column_stack((np.ones(80), rng.normal(size=(80, 4))))
    w = rng.uniform(.1, 1., 80)
    a, b = rng.normal(size=(2, 80))
    penalty = np.diag([0., .1, .1, .1, .1])
    def ridge(y):
        return np.linalg.solve(x.T @ (w[:, None]*x) + penalty, x.T @ (w*y))
    error = float(np.max(abs(ridge(a)+ridge(b)-ridge(a+b))))
    assert error < 1e-10
    attribution = read(OLD / "anatomy.json")["lead_attribution"]["SENSEX|EN450:0006"]
    differences = dict(registered_primary_variants=sum(stages.values()), stage_cell_counts=dict(stages),
                       data_or_parent_blocked_cells=stages["DATA_BLOCKED"]+stages["PARENT_GATE_BLOCKED"],
                       repair_or_oracle_cells=stages["REPAIRED_AND_EVALUATED"]+stages["LEGAL_HINDSIGHT_DIAGNOSTIC"])
    source_names = ("action41.py", "learn41.py", "repair41.py", "REPORT.md", "delivery.json", "verification.json", "components-verification.json")
    output = dict(baseline="8fcef4e5", scope="archive integrity, deduplicated cash arithmetic, reported primary statuses, exact funded-path alias and ridge-linearity diagnostic; not all signals/model refits",
                  delivery_files_verified=len(delivery["files"]), archives=archive_receipts, checks=dict(counts),
                  research_efficiency=differences, sensex40={"exact_complete_paths_equal_direct_control": True,
                  "ordinary_adverse_metrics": summaries, "attribution": attribution},
                  same_design_ridge_additivity_error=error,
                  source_hashes={n: sha256((OLD/n).read_bytes()).hexdigest() for n in source_names})
    target.write_text(json.dumps(output, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: output[k] for k in ("delivery_files_verified", "archives", "checks", "research_efficiency")}))


if __name__ == "__main__":
    main()

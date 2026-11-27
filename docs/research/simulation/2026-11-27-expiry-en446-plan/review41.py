"""Read-only audit of archived round 40 evidence; no strategy scoring/imports."""
import ast
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("2026-11-27-expiry-en436")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def paths(obj):
    if isinstance(obj, dict):
        if isinstance(obj.get("days"), list):
            yield obj
        for key, val in obj.items():
            if key != "days":
                yield from paths(val)
    elif isinstance(obj, list):
        for val in obj:
            yield from paths(val)


def main():
    out = HERE / "review41.json"
    assert not out.exists(), "Preserve the existing review receipt"
    delivery, v = load(OLD / "delivery.json"), load(OLD / "verification.json")
    mismatch = []
    for name, known in delivery["files"].items():
        if sha256((OLD / name).read_bytes()).hexdigest() != known:
            mismatch.append(name)
    assert not mismatch, mismatch
    archive = OLD / "_local" / v["archive_name"]
    assert sha256(archive.read_bytes()).hexdigest() == v["archive_sha256"]
    objects, count = {}, Counter()
    with ZipFile(archive) as bundle:
        for name in bundle.namelist():
            raw = bundle.read(name)
            known = name.removesuffix(".json.gz")
            assert sha256(raw).hexdigest() == known
            objects[known] = json.loads(gzip.decompress(raw))
            count["decoded_unique_archive_members"] += 1
    for name, known in v["file_hashes"].items():
        assert known in objects, name
        count["mapped_evidence_files"] += 1
    # Cash/order arithmetic only. Do not claim independent price/signal reconstruction.
    for obj in objects.values():
        for node in paths(obj):
            for row in node["days"]:
                if not {"opening", "cash", "net", "orders"} <= row.keys():
                    continue
                cash = row["opening"]
                for order in row["orders"]:
                    if not {"gross", "fee", "kind"} <= order.keys():
                        continue
                    assert order["kind"] in ("BUY", "SELL")
                    cash += (order["gross"] if order["kind"] == "SELL" else -order["gross"]) - order["fee"]
                    assert cash == order["cash"]
                    count["order_cash_checks"] += 1
                assert cash == row["cash"] and cash - row["opening"] == row["net"]
                count["day_cash_checks"] += 1
            if node["days"] and all("net" in r for r in node["days"]) and "metrics" in node:
                assert sum(r["net"] for r in node["days"]) == node["metrics"]["net"]
                count["path_sum_checks"] += 1
    # Execute precisely the archived selector, isolated from data-loading imports.
    tree = ast.parse((OLD / "forecast40.py").read_text(encoding="utf-8"))
    function = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "best_actions")
    namespace = {"defaultdict": defaultdict, "np": np}
    exec(compile(ast.Module(body=[function], type_ignores=[]), "archived-best_actions", "exec"), namespace)
    rows = [SimpleNamespace(index="TEST", date="2000-01-01", action=SimpleNamespace(bar=1, side=side))
            for side in (-1, 1)]
    positive = np.array([[100., 100.], [200., 200.]])
    zero = np.zeros_like(positive)
    archived, _ = namespace["best_actions"](rows, positive, positive)
    cash_reference, _ = namespace["best_actions"](rows, positive, zero)
    assert archived == [] and cash_reference == [1]
    # Separate candidate-vs-itself bug from real profitability/support failures.
    index = load(OLD / "forecast-index.json")
    gates = Counter()
    defects = Counter()
    examples = []
    for key, rec in index.items():
        if "|EN439:" not in key and "|EN444:" not in key:
            continue
        obj = objects[rec["sha256"]]
        for win in obj["windows"]:
            gates[win["gate"]] += 1
            if "calibration" not in win:
                continue
            checks = {
                "both_positive": all(x["net"] > 0 for x in win["calibration"]),
                "five_funded_dates_each": all(x["funded_dates"] >= 5 for x in win["calibration"]),
                "ten_campaigns_each": all(x["campaigns"] >= 10 for x in win["calibration"]),
                "no_unresolved": all(not x["unresolved"] for x in win["calibration"]),
            }
            for name, passed in checks.items():
                if not passed:
                    defects[name] += 1
            assert all(x["campaigns"] == 0 and x["net"] == 0 for x in win["calibration_baseline"])
            if checks["both_positive"]:
                examples.append({"case": key, "test_start": win["test_dates"][0], "checks": checks,
                                 "calibration": [{k: x[k] for k in ("net", "funded_dates", "campaigns")}
                                                 for x in win["calibration"]]})
    result = dict(baseline="172bb7ec", scope="integrity, cash arithmetic, archived selector semantics and primary gate receipts; no new policy score",
                  delivery_files_verified=len(delivery["files"]), archive_sha256=v["archive_sha256"],
                  counts=dict(count), primary_model_windows=dict(gates), failed_gate_checks=dict(defects),
                  positive_both_fills_calibration_examples=examples,
                  baseline_selector_reproducer={"predictions": positive.tolist(), "archived_self_comparison": archived,
                                               "positive_vs_zero_reference": cash_reference,
                                               "consequence": "time-contract baseline was cash, not a trading comparator; repair prospective comparisons, do not infer a rescued candidate"},
                  source_hashes={name: sha256((OLD/name).read_bytes()).hexdigest()
                                 for name in ("forecast40.py", "wallet40.py", "REPORT.md", "ANATOMY.md", "verification.json", "delivery.json")})
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: result[k] for k in ("delivery_files_verified", "counts", "primary_model_windows", "failed_gate_checks")}))


if __name__ == "__main__":
    main()

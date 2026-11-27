"""Read-only independent archive/cash review. No strategy engine imports."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import gzip
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLD = HERE.with_name("2026-11-27-expiry-en461")


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def digest(b):
    return sha256(b).hexdigest()


def walk(x, counts):
    if isinstance(x, dict):
        if {"opening", "cash", "net", "orders", "day"} <= x.keys():
            cash = x["opening"]
            for o in x["orders"]:
                if "kind" in o:
                    side, gross, fee = o["kind"], o["gross"], o["fee"]
                else:
                    side, gross, fee = o["side"], o["premium"], o["fees"]
                assert side in ("BUY", "SELL"), o
                assert gross >= 0 and fee >= 0
                cash += (-gross if side == "BUY" else gross) - fee
                assert cash == o["cash"], (x["day"], o)
                counts["order_cash_steps"] += 1
            assert cash == x["cash"], (x["day"], cash, x["cash"])
            # Unsold debits remain in paid cash; no invented closing credit.
            assert x["net"] == cash - x["opening"], (x["day"], x["net"], cash)
            counts["day_cash_identities"] += 1
        if isinstance(x.get("days"), list) and isinstance(x.get("metrics"), dict):
            days = x["days"]
            if all(isinstance(d, dict) and "net" in d for d in days):
                assert sum(d["net"] for d in days) == x["metrics"]["net"]
                counts["path_net_sums"] += 1
        for v in x.values():
            walk(v, counts)
    elif isinstance(x, list):
        for v in x:
            walk(v, counts)


def main():
    target = HERE / "audit43.json"
    assert not target.exists(), "Preserve old review; version a later run"
    delivery = read(OLD / "delivery42.json")
    for name, h in delivery["files"].items():
        assert digest((ROOT / name).read_bytes()) == h, name
    verification = read(OLD / "verification42.json")
    archive = OLD / "_local" / verification["archive"]
    assert digest(archive.read_bytes()) == verification["sha256"]
    counts = Counter()
    with ZipFile(archive) as z:
        names = z.namelist()
        assert len(names) == len(set(names))
        assert set(names) == {h + ".json.gz" for h in verification["file_hashes"].values()}
        for name in sorted(names):
            raw = z.read(name)
            assert digest(raw) == name.split(".")[0], name
            payload = json.loads(gzip.decompress(raw))
            walk(payload, counts)
    stages = Counter(s for f in delivery["families"].values() for s in f["variants"].values())
    outcomes = read(OLD / "outcomes42.json")
    headline = {}
    for key, value in read(OLD / "EN461-index.json").items():
        if key == "SENSEX|EN461:0001":
            headline[key] = value
    fits = read(OLD / "fit-verification42.json")
    drift = [r for samples in fits["drift"].values() for r in samples]
    receipt = dict(
        baseline=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        scope="Archive integrity, independent cash traversal and reported outcome metadata; no full independent signal/fit/price rebuild",
        delivery_files=len(delivery["files"]), archive_sha256=verification["sha256"],
        archive_members=len(names), named_archive_files=len(verification["file_hashes"]),
        checks=dict(counts), stages=dict(stages), alias_records=len(outcomes["aliases"]),
        drift_samples=len(drift), flagged_ar_samples=sum(r["above_provisional_tolerance"] for r in drift),
        maximum_objective_improvement=max(r["objective_improvement"] for r in drift),
        prospective_observations=delivery["prospective_observations"],
        normalized_economics=True, dated_economics_verified=False,
        headline=headline,
    )
    target.write_text(json.dumps(receipt, indent=2, sort_keys=True)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({k:v for k,v in receipt.items() if k!="headline"}, sort_keys=True))


if __name__ == "__main__":
    main()

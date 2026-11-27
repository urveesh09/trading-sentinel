"""Reconcile and restore the separately frozen ATM control archive."""
from collections import Counter
import gzip
import hashlib
import json
from zipfile import ZipFile, ZIP_STORED

from audit41 import arm_at, verify_day, verify_timeline, walks
from common41 import HERE, LOCAL, OUT, R, committed_hashes, sha, tapes


def main():
    report = HERE / "components-verification.json"
    archive = LOCAL / "round41-components.zip"
    assert not report.exists() and not archive.exists()
    freeze = R.read(HERE / "components-freeze.json")
    committed_hashes(freeze["files"])
    receipt = R.read(HERE / "components-index.json")
    index = receipt["rows"]
    mp = tapes()
    total = Counter()
    mapping = {}
    for key, row in index.items():
        u = key.split("|")[0]
        path = OUT / row["file"]
        assert sha(path) == row["sha256"], key
        mapping[path.name] = row["sha256"]
        docs = R.read(path)
        verify_timeline(docs, total)
        for tags, days, metrics in walks(docs):
            assert metrics["net"] == sum(d["net"] for d in days)
            for d in days:
                verify_day(d, mp[u, d["day"]], arm_at(tags), total)
            total["path_sums"] += 1
    assert {p.name for p in OUT.glob("components-*.json.gz")} == set(mapping)
    with ZipFile(archive, "x", ZIP_STORED) as z:
        seen = set()
        for name, digest in mapping.items():
            if digest not in seen:
                z.write(OUT / name, digest+".json.gz")
                seen.add(digest)
    with ZipFile(archive) as z:
        assert z.testzip() is None
        for member in z.namelist():
            raw = z.read(member)
            assert hashlib.sha256(raw).hexdigest() == member.split(".")[0]
            json.loads(gzip.decompress(raw))
    R.atomic(report, dict(checks=total, file_hashes=mapping, members=len(seen), bytes=archive.stat().st_size,
                          archive=archive.name, sha256=sha(archive),
                          exact_EN438_reproduction=len(receipt["prior_residual_recovery"])))
    print(total, flush=True)


if __name__ == "__main__":
    main()

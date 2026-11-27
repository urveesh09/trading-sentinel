"""Check the proposal, old-source integrity, counts and local links."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import re

from grid41 import registry

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("2026-11-27-expiry-en436")


def main():
    grid = json.loads((HERE / "grid41.json").read_text())
    assert grid == registry()
    expected = [f"EN{n}" for n in range(446, 461)]
    assert [f["id"] for f in grid["families"]] == expected
    ids = [c["id"] for f in grid["families"] for c in f["cells"]]
    assert len(ids) == len(set(ids)) == 88
    for family in grid["families"]:
        number = int(family["id"][2:])
        assert len(family["cells"]) == (4 if number == 456 else 6)
        assert all(int(p[2:]) < number for p in family["prerequisites"])
    linked = 0
    for path in HERE.glob("*.py"):
        ast.parse(path.read_text(encoding="utf-8"))
    for path in HERE.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+://", target) or target.startswith("#"):
                continue
            assert (path.parent / target.split("#")[0]).exists(), (path.name, target)
            linked += 1
    review = json.loads((HERE / "review41.json").read_text())
    assert review["primary_model_windows"] == {"ECONOMIC_CALIBRATION": 370}
    assert len(review["positive_both_fills_calibration_examples"]) == 19
    assert not any(x["checks"]["ten_campaigns_each"] for x in review["positive_both_fills_calibration_examples"])
    for name, known in review["source_hashes"].items():
        assert sha256((OLD/name).read_bytes()).hexdigest() == known
    delivery = json.loads((OLD/"delivery.json").read_text())
    for name, known in delivery["files"].items():
        assert sha256((OLD/name).read_bytes()).hexdigest() == known
    manifest = json.loads((HERE/"MANIFEST41.json").read_text())
    for name, known in manifest["files"].items():
        assert sha256((HERE/name).read_bytes()).hexdigest() == known, name
    assert set(manifest["files"]) == {p.name for p in HERE.iterdir() if p.is_file() and p.name != "MANIFEST41.json"}
    print(f"PASS: 15 families / 88 variants, {linked} local links, {len(manifest['files'])} package hashes; predecessor unchanged")


if __name__ == "__main__":
    main()

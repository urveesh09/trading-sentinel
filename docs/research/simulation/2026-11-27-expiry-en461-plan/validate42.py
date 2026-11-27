"""Read-only proposal identity, links, source/noninterference and receipts."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import re

from grid42 import registry

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("2026-11-27-expiry-en446")


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    grid = read(HERE/"grid42.json")
    assert grid == registry()
    assert [f["id"] for f in grid["families"]] == [f"EN{x}" for x in range(461,476)]
    ids = [c["id"] for f in grid["families"] for c in f["cells"]]
    assert len(ids) == len(set(ids)) == 60
    for f in grid["families"]:
        assert len(f["cells"]) == 4
        assert all(int(x[2:]) < int(f["id"][2:]) for x in f["prerequisite_work"])
    for path in HERE.glob("*.py"):
        ast.parse(path.read_text(encoding="utf-8"))
    links = 0
    for path in HERE.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+://",link) or link.startswith("#"):
                continue
            assert (path.parent/link.split("#")[0]).exists(), (path.name,link)
            links += 1
    review = read(HERE/"review42.json")
    assert review["delivery_files_verified"] == 79
    assert review["research_efficiency"]["data_or_parent_blocked_cells"] == 24
    assert review["research_efficiency"]["repair_or_oracle_cells"] == 12
    for name, known in review["source_hashes"].items():
        assert sha256((OLD/name).read_bytes()).hexdigest() == known
    for name, known in read(OLD/"delivery.json")["files"].items():
        assert sha256((OLD/name).read_bytes()).hexdigest() == known
    components = read(HERE/"component-checks42.json")
    assert all(v["ADMITTED|PRIMARY"] and v["ADMITTED|FLOOR20000"] for v in components["aliases"].values())
    assert not components["aliases"]["20"]["UNGATED_CONTROL|PRIMARY"]
    assert components["fixture_paise"]["excess_cost_before_calibration"] == 1000
    m = read(HERE/"MANIFEST42.json")
    assert set(m["files"]) == {f.name for f in HERE.iterdir() if f.is_file() and f.name != "MANIFEST42.json"}
    for name, known in m["files"].items():
        raw = (HERE/name).read_bytes()
        assert sha256(raw).hexdigest() == known, name
        assert b"\r\n" not in raw, name
    print(f"PASS: fifteen families / sixty maximum variants, {links} local links, {len(m['files'])} package hashes, predecessor unchanged")


if __name__ == "__main__":
    main()

"""Prefix-only staging of one owned section into the three shared guides.

Preserves other authors' unstaged working tails byte for byte.

    python -B stage_docs554.py stage <MARKER> <section.md>
    python -B stage_docs554.py verify <MARKER>     # right after the commit
"""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / "_local"
NAMES = ["docs/SYSTEM_GUIDE.md", "docs/NEXT_AGENT_PLAN.md", "docs/HANDOVER_CHECKLIST.md"]


def git(*args, **kw):
    return subprocess.check_output(["git", *args], cwd=ROOT, **kw)


def numstat():
    return git("diff", "--numstat", "--", *NAMES, text=True)


def stage(marker, section):
    staged = git("diff", "--cached", "--name-only", "--", *NAMES, text=True).strip()
    assert not staged, staged
    text = Path(section).read_text(encoding="utf-8").rstrip("\n")
    prefix = f"<!-- {marker} -->\n{text}\n\n".encode("utf-8")
    OUT.mkdir(exist_ok=True)
    before = numstat()
    rows = {}
    for name in NAMES:
        path = ROOT / name
        working = path.read_bytes()
        committed = git("show", "HEAD:" + name)
        assert not working.startswith(prefix), "Section already prepended"
        rows[name] = dict(working_tail=sha256(working).hexdigest(),
                          committed_tail=sha256(committed).hexdigest())
        path.write_bytes(prefix + working)
        oid = git("hash-object", "-w", "--stdin", input=prefix + committed).decode().strip()
        git("update-index", "--cacheinfo", f"100644,{oid},{name}")
    after = numstat()
    assert before == after, (before, after)
    (OUT / f"doc-prefix-{marker}.bin").write_bytes(prefix)
    (OUT / f"doc-receipt-{marker}.json").write_text(
        json.dumps(dict(marker=marker, files=rows, numstat=after), indent=2) + "\n", encoding="utf-8")
    print("staged", marker, "unstaged numstat unchanged")
    print(after)


def verify(marker):
    receipt = json.loads((OUT / f"doc-receipt-{marker}.json").read_text(encoding="utf-8"))
    prefix = (OUT / f"doc-prefix-{marker}.bin").read_bytes()
    for name, tails in receipt["files"].items():
        working = (ROOT / name).read_bytes()
        committed = git("show", "HEAD:" + name)
        assert working.startswith(prefix) and committed.startswith(prefix), name
        assert sha256(working[len(prefix):]).hexdigest() == tails["working_tail"], name
        assert sha256(committed[len(prefix):]).hexdigest() == tails["committed_tail"], name
    assert numstat() == receipt["numstat"]
    print(git("rev-parse", "HEAD", text=True).strip(), marker, "guide prefix and preserved tails PASS")


if __name__ == "__main__":
    stage(sys.argv[2], sys.argv[3]) if sys.argv[1] == "stage" else verify(sys.argv[2])

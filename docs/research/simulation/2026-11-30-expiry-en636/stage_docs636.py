"""Prefix-only staging of one owned section into the three shared guides.

Same job as `../2026-11-28-expiry-en574/stage_docs574.py`. That script compares
`git diff --numstat` before and after, which is unstable now that another
author's uncommitted copy of NEXT_AGENT_PLAN.md uses CRLF everywhere: every line
counts as changed. This one checks the bytes directly instead: the unstaged
working file must be the new section followed by exactly its old bytes, the
staged file the section followed by exactly HEAD, and the numstat ignoring line
endings must not move.

    python -B stage_docs636.py stage <MARKER> <section.md>
    python -B stage_docs636.py verify <MARKER>     # right after the commit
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


def content_numstat():
    return git("diff", "--numstat", "--ignore-space-at-eol", "--", *NAMES, text=True)


def stage(marker, section):
    staged = git("diff", "--cached", "--name-only", "--", *NAMES, text=True).strip()
    assert not staged, staged
    text = Path(section).read_text(encoding="utf-8").rstrip("\n")
    prefix = f"<!-- {marker} -->\n{text}\n\n".encode("utf-8")
    OUT.mkdir(exist_ok=True)
    old = {n: ((ROOT / n).read_bytes(), git("show", "HEAD:" + n)) for n in NAMES}
    for working, _ in old.values():
        assert not working.startswith(prefix), "Section already prepended"
    before = content_numstat()
    rows = {}
    for name, (working, committed) in old.items():
        (ROOT / name).write_bytes(prefix + working)
        oid = git("hash-object", "-w", "--no-filters", "--stdin", input=prefix + committed).decode().strip()
        git("update-index", "--cacheinfo", f"100644,{oid},{name}")
        rows[name] = dict(working_tail=sha256(working).hexdigest(), committed_tail=sha256(committed).hexdigest())
    for name, (working, committed) in old.items():
        assert (ROOT / name).read_bytes() == prefix + working, name
        assert git("cat-file", "blob", ":" + name) == prefix + committed, name
    after = content_numstat()
    assert before == after, (before, after)
    (OUT / f"doc-prefix-{marker}.bin").write_bytes(prefix)
    (OUT / f"doc-receipt-{marker}.json").write_text(
        json.dumps(dict(marker=marker, files=rows, content_numstat=after), indent=2) + "\n", encoding="utf-8")
    print("staged", marker)


def verify(marker):
    receipt = json.loads((OUT / f"doc-receipt-{marker}.json").read_text(encoding="utf-8"))
    prefix = (OUT / f"doc-prefix-{marker}.bin").read_bytes()
    for name, tails in receipt["files"].items():
        working = (ROOT / name).read_bytes()
        committed = git("show", "HEAD:" + name)
        assert working.startswith(prefix) and committed.startswith(prefix), name
        assert sha256(working[len(prefix):]).hexdigest() == tails["working_tail"], name
        assert sha256(committed[len(prefix):]).hexdigest() == tails["committed_tail"], name
    assert content_numstat() == receipt["content_numstat"]
    print("verified", marker, "unstaged tails unchanged byte for byte")


if __name__ == "__main__":
    stage(sys.argv[2], sys.argv[3]) if sys.argv[1] == "stage" else verify(sys.argv[2])

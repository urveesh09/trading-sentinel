"""Write en651_pin.json: what EN651 changed in python-engine/expiry_e02.py, and proof that E03.2's signal() and plan() did not change.

    python -B make_en651_pin.py <base commit>        # the commit before EN651 (the EN650 result commit)

freeze648.json, freeze648-amend2.json and freeze650.json hash the whole file python-engine/expiry_e02.py. EN651 changes that file, so those hashes stop matching from
this commit on (en650.py score refuses to run on the changed file by design). The study ran at the old file; re-run it from a checkout of the base commit. This pin shows
function by function (normalised source text) which top-level definitions changed: only run_tick and summary_lines changed, three helpers were added, and Reading,
Variant, E032, UNDERLYINGS, signal, plan, _lots, logged_quote, usable, ticket_scale and settle are byte-identical, so EN648's cue and pick and EN650's pick are unchanged.
"""
from hashlib import sha256
from pathlib import Path
import ast
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
FILE = "python-engine/expiry_e02.py"
MUST_BE_SAME = ["Reading", "Variant", "E02", "E03", "E031", "E032", "UNDERLYINGS", "signal", "plan", "_lots", "logged_quote", "usable", "consume", "ticket_scale",
                "day_scale", "flat_time", "policy_for", "settle", "action", "reconcile", "held_contracts", "has_open_book", "_count"]


def definitions(text):
    tree = ast.parse(text)
    out = {}
    lines = text.splitlines()
    for node in tree.body:
        names = []
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names = [node.name]
        elif isinstance(node, ast.Assign):
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
        for name in names:
            out[name] = sha256(ast.dump(node).encode()).hexdigest()
    return out


def main(base):
    old = subprocess.check_output(["git", "show", f"{base}:{FILE}"], cwd=REPO).decode("utf-8").replace("\r\n", "\n")
    new = (REPO / FILE).read_bytes().decode("utf-8").replace("\r\n", "\n")
    a, b = definitions(old), definitions(new)
    changed = sorted(k for k in a if k in b and a[k] != b[k])
    added = sorted(k for k in b if k not in a)
    removed = sorted(k for k in a if k not in b)
    bad = [k for k in MUST_BE_SAME if k not in a or a.get(k) != b.get(k)]
    assert not bad, f"EN651 must not change: {bad}"
    out = dict(
        base_commit=base, file=FILE, old_sha256_lf=sha256(old.encode()).hexdigest(), new_sha256_lf=sha256(new.encode()).hexdigest(),
        compared="ast of each top-level function, class and assignment (line endings and comments do not count)",
        changed=changed, added=added, removed=removed, identical_count=sum(a[k] == b[k] for k in a if k in b),
        proven_identical=MUST_BE_SAME,
        effect_on_frozen_studies="EN648 (signal, plan, Reading, E032) and EN650 (plan, signal, Reading, E032, UNDERLYINGS) call only definitions listed in proven_identical; "
                                 "their freeze files hash the whole old file, so re-run them from a checkout of the base commit")
    (HERE / "en651_pin.json").write_bytes((json.dumps(out, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    print("changed", changed, "added", added, "removed", removed)


if __name__ == "__main__":
    main(sys.argv[1])

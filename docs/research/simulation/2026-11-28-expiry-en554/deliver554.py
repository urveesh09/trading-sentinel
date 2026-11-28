"""Bind EN554-EN563 commits, receipts, frozen inputs and audit coverage.

    python -B -W error::RuntimeWarning deliver554.py seal | verify | replay

replay re-runs every score, verification, count check and attribution. The
immutable writer refuses any content that differs from the committed receipt,
so a clean replay is a determinism check.
"""
import subprocess
import sys

import study554 as T
from study554 import HERE, git, read, write
import money554 as M

RESULTS = {
    "REF": ("dd43eaf2", ["REF-Q.json", "REF-audit.json"]),
    "EN555": ("8b9e6ef4", ["EN555-Q.json", "EN555-audit.json", "verify554.py"]),
    "EN556": ("0314128b", ["EN556-Q.json", "EN556-audit.json"]),
    "EN557": ("bd57d251", ["EN557-Q.json", "EN557-audit.json"]),
    "EN558": ("3f2143f9", ["EN558-Q.json", "EN558-audit.json", "decompose558.py",
                           "EN558-decomposition.json"]),
    "EN559": ("4e5ab71d", ["EN559-Q.json", "EN559-audit.json"]),
    "EN560": ("ac183ab4", ["EN560-Q.json", "EN560-audit.json"]),
    "EN561": ("b0c651b8", ["EN561-Q.json", "EN561-audit.json"]),
    "EN562": ("6037ca85", ["EN562-Q.json", "EN562-audit.json", "misses562.py", "EN562-misses.json"]),
}
RECEIPTS = {
    "foundation": ("1a3d0c76", ["foundation-freeze.json", "RULES.md", "adapter554.py", "source554.py",
                                "book554.py", "study554.py", "money554.py", "compare554.py",
                                "witness554.py", "audit554.py", "harness554.py", "test554.py"]),
    "parity": ("58eec6a2", ["parity.json", "source-states.json"]),
    "counts": ("156a87af", ["EN555-counts.json", "EN556-counts.json", "EN557-counts.json",
                            "EN558-witness.json", "EN559-witness.json", "EN560-witness.json",
                            "EN561-witness.json", "EN562-harness.json", "countcheck554.py",
                            "count-witness.json"]),
    "EN563_count_only_receipt": ("81302e38", ["EN563-ledger.json"]),
    "EN554_registration_only": ("5943927a", ["EN554-registration.json", "EN554-REGISTRATION.md"]),
    "money_freezes": ("7ea67061", [f"family-freeze-{f}.json" for f in M.FAMILIES]),
}


def bound(table):
    head = T.head_blobs()
    out = {}
    for name, (revision, files) in table.items():
        commit = git("rev-parse", revision + "^{commit}").decode().strip()
        entry = {}
        for file in files:
            path = T.rel(HERE / file)
            blob = T.blobs([HERE / file])[path]
            assert git("rev-parse", f"{commit}:{path}").decode().strip() == blob, (name, file)
            assert head[path] == blob, (name, file)
            entry[file] = blob
        out[name] = dict(commit=commit, files=entry)
    return out


def manifest():
    receipts = bound(RECEIPTS)
    results = bound(RESULTS)
    records = new = 0
    coverage = {}
    for family in RESULTS:
        M.frozen(family)
        data = read(HERE / f"{family}-Q.json")
        audit = read(HERE / f"{family}-audit.json")
        assert audit["PASS"]
        assert audit["result_blob"] == T.blobs([HERE / f"{family}-Q.json"])
        assert len(data["records"]) == 12 * len(data["opened"])
        records += len(data["records"])
        new += 0 if family == "REF" else len(data["opened"])
        coverage[family] = audit["totals"]
        results[family]["opened"] = data["opened"]
    assert new <= 24 and records <= 300 and records == 12 * (new + 1)
    assert read(HERE / "parity.json")["PASS"] and read(HERE / "count-witness.json")["PASS"]
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file() and "_local" not in p.parts)
    assert size < 100 * 1024 * 1024
    return dict(
        study="EN554-EN563", base_head="4e3552be", proposal_sha256=T.sha(T.PLAN / "PROPOSAL-R2.md"),
        receipts=receipts, results=results, new_policies=new, reference_policies=1,
        whole_book_records=records, audit_totals=coverage,
        attribution=T.blobs([HERE / "attribution.json"]),
        unscored=dict(EN557_C="ALIAS_REUSE of the 2s TTL result",
                      EN554="money DATA_BLOCKED; registration only",
                      EN563="count-only ledger; integration SUPPORT_BLOCKED"),
        scope="One exposed NIFTY 2026-11-17 received-depth expiry. Offline Dev research only.")


def replay():
    """Each step in its own interpreter, as originally run."""
    commands = [["countcheck554.py"]]
    for family in RESULTS:
        commands.append(["study554.py", "score", family])
        commands.append(["study554.py", "verify", family] if family == "REF" else ["verify554.py", family])
    commands += [["study554.py", "compare"], ["decompose558.py"], ["misses562.py"]]
    for args in commands:
        done = subprocess.run([sys.executable, "-B", "-W", "error::RuntimeWarning", *args], cwd=HERE,
                              capture_output=True, text=True, timeout=900)
        tail = (done.stdout + done.stderr).strip().splitlines()[-1:]
        print(" ".join(args), "exit", done.returncode, tail[0][:150] if tail else "")
        if done.returncode:
            raise SystemExit(done.stdout + done.stderr)
    print("Replay reproduced every committed score, audit, count check and attribution receipt")


def main(command):
    path = HERE / "delivery554.json"
    if command == "seal":
        write(path, manifest())
    elif command == "verify":
        assert read(path) == manifest()
        blob = T.blobs([path])[T.rel(path)]
        assert T.head_blobs().get(T.rel(path)) == blob
    elif command == "replay":
        replay()
        return
    else:
        raise ValueError(command)
    value = read(path)
    print(command, "OK:", len(value["results"]), "result commits,", value["new_policies"], "new policies,",
          value["whole_book_records"], "records;",
          sum(v["own_audit_orders"] for v in value["audit_totals"].values()), "audited order rows")


if __name__ == "__main__":
    main(*sys.argv[1:])

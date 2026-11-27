"""Check tracked family coverage, accepted freezes, file hashes and Dev isolation."""
import ast
from collections import Counter
from pathlib import Path
import re
import subprocess

import action39 as A
import run39 as Run
from action39 import HERE, R


SOURCE_BASE = "2fabc234"
PROD = Run.ROOT.with_name("Production_Trading-sentinel")
ACCEPTED = ("first-freeze-v2.json", "structural-freeze.json", "forecast-freeze.json",
            "structural-clock-freeze.json", "filtered-wallet-freeze.json", "explicit-exit-freeze.json")


def command(*args, cwd=Run.ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def main():
    destination = HERE / "delivery.json"
    if destination.exists():
        raise FileExistsError(destination)
    statuses = {}
    delivered_cells = []
    for number, family in A.families().items():
        name = f"EN{number}"
        path = HERE / "family-results" / f"{name}.json"
        outcome = R.read(path)
        assert outcome["cells"] == family["cells"]
        delivered_cells.extend(z["id"] for z in outcome["cells"])
        sha, subject = command("git", "log", "-1", "--format=%H%n%s", "--", str(path)).splitlines()
        assert subject == f"research: record {name} family outcome"
        statuses[name] = dict(commit=sha, state=outcome["status"],
                              structural_cells=len(outcome["cells"]), sha256=R.sha(path))
    assert len(set(delivered_cells)) == len(delivered_cells) == 76
    assert len(statuses) == 15
    for freeze in ACCEPTED:
        Run.guard(HERE / freeze)
    files = [p for p in HERE.rglob("*") if p.is_file()
             and "_local" not in p.parts and "__pycache__" not in p.parts]
    for file in files:
        if file.suffix == ".py":
            ast.parse(file.read_text(encoding="utf-8"))
        if file.suffix == ".json":
            R.read(file)
    for rel in re.findall(r"\]\(([^)]+)\)", (HERE / "REPORT.md").read_text(encoding="utf-8")):
        assert (HERE / rel).exists(), rel
    command("git", "diff", "--check", SOURCE_BASE, "HEAD")
    scope = command("git", "diff", "--name-only", SOURCE_BASE, "HEAD", "--",
                    "python-engine", "agent", "node-gateway", "docker-compose.yml")
    assert not scope
    deployed = command("git", "--no-optional-locks", "rev-parse", "HEAD", cwd=PROD)
    prod_stat = command("git", "--no-optional-locks", "status", "--short", "--untracked-files=no", cwd=PROD)
    assert not prod_stat
    proof = R.read(HERE / "verification.json")
    assert proof["status"] == "PASS"
    assert R.sha(HERE / proof["archive"]["file"]) == proof["archive"]["sha256"]
    R.atomic(destination, dict(status="DELIVERED_EXPOSED_RESEARCH", outcomes=statuses,
        status_totals=Counter(z["state"] for z in statuses.values()), number_of_structural_cells=len(delivered_cells),
        accepted_freezes={f: R.sha(HERE / f) for f in ACCEPTED}, files={p.relative_to(HERE).as_posix(): R.sha(p) for p in sorted(files)},
        evidence_archive=proof["archive"]["sha256"], base=SOURCE_BASE,
        production=dict(sha=deployed, tracked_clean=True, edited=False), live_configuration_changed=False,
        migrated=False, provider_calls=0, pushed=False, deployed=False,
        verification_scope="Recorded proofs and eligible historical study. Future qualification and remaining ablations are detailed in REPORT.md."))
    print(f"Verified {len(statuses)} family commits and {len(delivered_cells)} unique cells", flush=True)


if __name__ == "__main__":
    main()

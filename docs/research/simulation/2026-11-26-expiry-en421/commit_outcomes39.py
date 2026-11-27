"""Commit one checked family receipt at a time while preserving existing guide edits."""
import subprocess
import sys

from action39 import HERE, R
from run39 import ROOT


NOTES = {
    421: "The event ledger passed the independent worst-case proof. Capital release produced no additional campaigns in the two tested sources. A SENSEX two-slot active comparison changed one ordinary path.",
    422: "Both source contexts and the corrected six-cell contract/exit matrix completed. SENSEX one-lot ITM premium management was positive under both fills and reversed under one-minute entry delay.",
    423: "One SENSEX first-passage setting reached the funded test on six dates. Both release modes were positive under both fills and lost after excluding the two best dates.",
    424: "Range, rejection and VWAP mechanisms reached the funding path. None of the six primary cells was positive under both fills in either index's PRIMARY wallet.",
    425: "The corrected opening window used 151 NIFTY sessions in 2023–25. Active primary opening approaches lost under both fills, and one case produced no funded trade. SENSEX morning data remain unavailable.",
    426: "The corrected midday source used the strict 151-date NIFTY morning cohort. The strongest ordinary wallet reversed sign under adverse fills.",
    427: "The strongest fresh-leg results came from one or two funded dates per fill. FIFO release and matched contract/exit arms are recorded.",
    428: "All four pair models stayed below the earlier-date economic gate. Pair affordability, separate fills and unbalanced leg unwind were exercised.",
    429: "The verified minute panel holds only same-day expiry symbols. All six next-expiry cells remain at the data gate.",
    430: "The competing-shock models ran on earlier dates. All six primary cells selected cash at the joint economic threshold.",
    431: "The source-triggered expanded action panel could not support any of the six path fit and calibration contracts.",
    432: "The accepted archives lack the synchronized received futures and option order-flow history needed by the four cells.",
    433: "The accepted archives lack sufficient point-in-time constituent weights and synchronized component data.",
    434: "The accepted archives lack official first-received event versions and prior recorded consensus.",
    435: "The earlier-date parent gate opened on zero dates. All six cells reduce to documented B or capital-only fallback lanes.",
}

EXTRA = {
    421: ("first-index.json", "receipts39.py", "commit_outcomes39.py"),
    422: ("explicit-exit-index.json",),
    423: ("explicit-exit-wallet-index.json",),
    425: ("legacy-controls.json", "legacy_controls39.py"),
    429: ("data_gates39.py",),
    435: ("eligibility39.py", "integration-admission.json"),
}
DOC_CYCLE = HERE.with_name("2026-11-26-expiry-en381") / "_local/doc_cycle37.py"


def command(*args, read=False):
    return subprocess.run(args, cwd=ROOT, check=True, text=True, capture_output=read).stdout


def commit(n):
    family = f"EN{n}"
    path = HERE / "family-results" / f"{family}.json"
    receipt = R.read(path)
    assert receipt["family"] == family
    assert not command("git", "diff", "--cached", "--name-only", read=True).strip()
    assert all((HERE / file).is_file() for file in EXTRA.get(n, ()))
    message = f"research: record {family} family outcome"
    assert not command("git", "log", "-1", "--format=%s", "--", str(path), read=True).strip()
    banner = HERE / "_local" / f"result-{family}.md"
    report_link = path.relative_to(ROOT).as_posix()
    banner.write_text(f"<!-- EXPIRY_{family}_RESULT39 -->\n## {family} research outcome\n\n"
                      f"Read {report_link}. {NOTES[n]}\n\n"
                      "Dev research only. No runtime configuration, migration, push or deployment.\n", encoding="utf-8")
    if n == 421:
        command(sys.executable, "scripts/build_system_code_atlas.py")
    command(sys.executable, str(DOC_CYCLE), "stage", f"{family}-outcome39", str(banner))
    command("git", "add", "--", str(path), *(str(HERE / f) for f in EXTRA.get(n, ())))
    command("git", "diff", "--cached", "--check")
    command("git", "commit", "-m", message)
    command(sys.executable, str(DOC_CYCLE), "verify", f"{family}-outcome39")
    assert command("git", "log", "-1", "--format=%s", "--", str(path), read=True).strip() == message


if __name__ == "__main__":
    assert R.read(HERE / "verification.json")["status"] == "PASS"
    for n in map(int, sys.argv[1:]):
        commit(n)

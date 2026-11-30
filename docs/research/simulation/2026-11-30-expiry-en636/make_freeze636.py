"""Write freeze636.json: the joint freeze of EN636, EN637, EN638 and EN639 (run 1, NIFTY).

Records the rules, thresholds, seeds, roster and the SHA256 of every input and script, before any
evaluation-date figure exists (the only thing read from evaluation dates so far is counts638.json, cue counts).
    python -B make_freeze636.py
"""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common636 as C  # noqa: E402
import data636 as D  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import write_new  # noqa: E402

ROOT = C.ROOT
FILES = ["common636.py", "verify636.py", "verify636.json", "verify636-run1-plan-as-written.json", "build636.py",
         "sessions636.json", "data636.py", "est636.py", "fit636.py", "fit636.json", "policy638.py", "make_study638.py",
         "study638.json", "counts638.json", "freeze638.json", "tickets636.py", "score636.py", "score638.py",
         "gate637.py", "check636.py", "test_est636.py", "test_policy638.py", "PLAN.md"]
OUTSIDE = ["../2026-11-30-expiry-en636-plan/PROPOSAL.md", "../2026-11-30-expiry-en636-plan/AMENDMENT.md",
           "../2026-11-30-expiry-en636-plan/packet.json"]


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def main():
    kept = D.kept()
    fit = json.loads((HERE / "fit636.json").read_text(encoding="utf-8"))
    out = dict(
        family="EN636-EN639 joint freeze, NIFTY, run 1 (EN640 and EN641 are not part of this run)",
        written="2026-11-30, before the EN637 gate, EN638 or EN636 was scored",
        git_head_at_freeze=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        engine_commit="422f400f engine: late calendar and cash settlement",
        plan=dict(proposal_sha256=sha(HERE / OUTSIDE[0]), amendment_sha256=sha(HERE / OUTSIDE[1])),
        roster=dict(kept_dates=kept, fit_dates=C.fit_days(kept), evaluation_dates=C.eval_days(kept),
                    dropped_by_A1=sorted(set(C.nifty_roster()) - set(kept)), counts=dict(
                        kept=len(kept), fit=len(C.fit_days(kept)), evaluation=len(C.eval_days(kept)))),
        money=dict(wallet_rupees=30000, session_loss_allowance_rupees=10000, lots=1, side="buy only",
                   lane="TRADE_BAR_PROXY, minute bars, availability_lag 0, buy order lifetime 60 s",
                   marks_ticks=dict(standard=6, double=12, quadruple=24), ceiling="highest tick price inside the allowance",
                   exercise="dated STT 0.125% / 0.15% on intrinsic value from 2026-04-01 + engine NIFTY charges, brokerage Rs 23.60"),
        EN637=dict(model="PROPOSAL EN637 TIME estimator", fit=fit["model"] | dict(fit_dates=len(fit["fit_dates"])),
                   gate=dict(clocks=["15:15", "15:20", "15:25", "15:28"], mean_z_within=0.25, sd_z_between=[0.75, 1.33],
                             coverage90_between=[0.82, 0.96]), no_refit=True),
        EN638=dict(rule="PROPOSAL EN638 as coded in policy638.py", threshold_rupees=150, other_thresholds=[75, 300],
                   candidates="expiring CE/PE within 8 strike steps of the last completed index close, decision bar traded, close >= 0.50",
                   control_a=dict(draws=1000, seed=638001), bootstrap=dict(resamples=10000, seed=638002),
                   criteria="score638.py docstring (six, PASS/LEAD/FAIL, SUPPORT_BLOCKED below 20 trades on 15 dates)",
                   arms=["main", "mark2x", "mark4x", "prompt", "thr75", "thr300"]),
        EN639=dict(rule="sell at the next bar open less the exit mark when the marked sale value >= FV x lot - expected exercise cost + Rs 100, "
                        "recomputed at each decision clock up to 15:28; otherwise settle; paired on EN638's trades",
                   code="policy638.make_filled_exit", scored="run 2, not in this run"),
        EN636=dict(arms=["R-CHEAP", "R-ATM"], runs=2000, seeds=dict(R_CHEAP=636001, R_ATM=636002, players=636003, bootstrap=636004),
                   players=dict(per_month=1_000_000, tickets=4), marks=["1x", "2x", "4x"], exits=["hold", "two_x"],
                   cheap_price_rupees=[0.5, 10.0], clocks="15:00 ... 15:25"),
        hashes={name: sha(HERE / name) for name in FILES} | {name: sha(HERE / name) for name in OUTSIDE},
        sessions_index_sha256=sha(HERE / "sessions636.json"),
        note="Session manifests, snapshot hashes, engine files and policy are also bound by freeze638.json.")
    write_new(HERE / "freeze636.json", out)
    print("freeze636.json written;", len(out["hashes"]), "hashes; head", out["git_head_at_freeze"][:8])


if __name__ == "__main__":
    main()

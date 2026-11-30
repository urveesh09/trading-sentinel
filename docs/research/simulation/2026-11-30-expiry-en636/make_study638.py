"""Write study638.json (the engine workflow manifest for EN638) from the committed fit and session index.

Arms differ only in the stated setting; decisions use the standard 6-tick mark in every arm.
    python -B make_study638.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data636 as D  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import write_new  # noqa: E402

SETTINGS = dict(delay=0, sizing="one", hold=3600, ttl=60, cooldown=60, max_intents=6, stop_percent=100,
                target_percent=None, fill_mode="ttl", sale_mode="whole", exit_same_receipt_batch=False,
                opening=3_000_000, allowance=1_000_000)


def arm(model, *, threshold=150, ticks=6, prompt=False):
    return {"policy": "policy638.py", "schedule": {"period": 60}, "settings": SETTINGS,
            "bar_rules": dict(feature_seconds=60, slippage_ticks=ticks, cash_settle=True, one_position=True,
                              fill_at_decision_open=prompt),
            "parameters": dict(model=model, threshold_rupees=threshold, mark_ticks=6, reach_steps=8,
                               min_price=0.5, exit_margin_rupees=100)}


def main():
    model = json.loads((HERE / "fit636.json").read_text(encoding="utf-8"))["model"]
    study = dict(
        family="EN638",
        registration=("EN638 buy below settlement value, NIFTY run 1, PROPOSAL.md of 2026-11-30 (SHA256 ab162689...) "
                      "with AMENDMENT.md A1-A3. 72 kept dates; evaluation = 2025-26. Main arm: edge >= Rs 150 a lot, "
                      "6-tick marks, next-bar fill, hold to cash settlement, one position per expiry. Other arms: "
                      "2x and 4x marks, prompt lane, Rs 75 and Rs 300 thresholds. Random-candidate control in "
                      "tickets636/score638."),
        sessions=[f"_local/sessions/NIFTY-{d}.json" for d in D.kept()],
        arms={"main": arm(model), "mark2x": arm(model, ticks=12), "mark4x": arm(model, ticks=24),
              "prompt": arm(model, prompt=True), "thr75": arm(model, threshold=75),
              "thr300": arm(model, threshold=300)},
        dependencies=["est636.py"])
    write_new(HERE / "study638.json", study)
    print("study638.json:", len(study["sessions"]), "sessions,", len(study["arms"]), "arms")


if __name__ == "__main__":
    main()

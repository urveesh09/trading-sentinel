"""Finite proposal registry only: no market data, labels or P&L are read."""
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def registry():
    specifications = [
        (446, "Corrected comparison and calibration schedule", "REPAIR_DIAGNOSTIC", (),
         {"parent": ["EN439:0003", "EN444:0004"], "calibration_expiries": [10, 20, 30]}),
        (447, "Legal opportunity ceilings", "ORACLE_DIAGNOSTIC", (446,),
         {"source": ["B", "ACTIVE", "EN437_CENTRAL"], "oracle": ["LEGAL_EXIT", "LEGAL_SIDE_EXIT"]}),
        (448, "Ordered path state", "M_CANDIDATE", (446, 447),
         {"lookback_minutes": [6, 12, 24], "state": ["ORDERED", "ORDER_REMOVED"]}),
        (449, "Value-area acceptance or rejection", "M_CANDIDATE", (446, 447),
         {"transition": ["ACCEPTANCE", "REJECTION"], "episode_minutes": [5, 10, 20]}),
        (450, "Direction capture and premium erosion", "M_CANDIDATE", (446, 447),
         {"horizon_minutes": [10, 20, 40], "heads": ["INDEX_ONLY", "INDEX_PLUS_RESIDUAL"]}),
        (451, "Executable underlying-option lag", "Q_CONDITIONAL", (446, 447),
         {"maximum_quote_age_seconds": [1, 2, 5], "cushion_C": [1, 2]}),
        (452, "Depletion or executed absorption", "Q_CONDITIONAL", (446, 447),
         {"window_seconds": [5, 15, 30], "transition": ["DEPLETION_FOLLOW", "ABSORPTION_FADE"]}),
        (453, "Nonlinear net payoff hurdle", "M_CANDIDATE", (446, 448, 450),
         {"model": ["REGULARIZED_HURDLE", "SHALLOW_NONLINEAR_HURDLE"],
          "features": ["OLD_AGGREGATE", "ORDERED", "ORDERED_PREMIUM"]}),
        (454, "Joint trade object", "DOWNSTREAM_CONDITIONAL", (446, 453),
         {"menu": ["FIXED_ITM1_20", "NEAR_10_20", "ALL_10_20_40"],
          "objective": ["MEAN_NET", "MEAN_MINUS_QUARTER_ES20"]}),
        (455, "Value of waiting", "DOWNSTREAM_CONDITIONAL", (446, 453),
         {"maximum_wait_minutes": [3, 6, 12], "waiting": ["PRICE_ONLY", "INFORMATION_VALUE"]}),
        (456, "Campaign-level policy", "DOWNSTREAM_CONDITIONAL", (446, 448, 450),
         {"policy": ["STATIC_RULE_LIST", "TWO_STATE_RULE_LIST"], "extra_turnover_penalty_C": [0, 1]}),
        (457, "Reachable continuation value", "DOWNSTREAM_CONDITIONAL", (446, 448),
         {"training": ["DENSE", "SOURCE_IMPORTANCE", "EARLIER_POLICY_STATES"], "review_minutes": [2, 5]}),
        (458, "Fee-efficient batch sizing", "DOWNSTREAM_CONDITIONAL", (446, 453),
         {"lots": [1, 2, 3], "admission": ["POSITIVE_MEAN", "POSITIVE_CONSERVATIVE_ESTIMATE"]}),
        (459, "Session and holding boundary", "COVERAGE_CONDITIONAL", (446, 448),
         {"entry_window": ["0930_1130", "1130_1300", "1300_1505"], "hold_minutes": [20, 40]}),
        (460, "Shared-wallet successor challenge", "INTEGRATION_CONDITIONAL", (446, 453, 454, 455, 456, 457, 458, 459),
         {"slots": [1, 2], "priority": ["B_FIRST", "INCREMENTAL_NET", "RESERVED_5000"]}),
    ]
    families = []
    for number, title, stage, needs, axes in specifications:
        cells = []
        for n, values in enumerate(product(*axes.values()), 1):
            cells.append(dict(id=f"EN{number}:{n:04}", parameters=dict(zip(axes, values))))
        families.append(dict(id=f"EN{number}", title=title, stage=stage,
                             prerequisites=[f"EN{x}" for x in needs], cells=cells))
    return dict(status="PROPOSAL_NOT_SCORED", baseline="172bb7ec", date="2026-11-27",
                primary_variations=sum(len(f["cells"]) for f in families), families=families,
                caution="Controls/stresses are separate. Prerequisites require completion/support, not automatic alpha. No cross-family Cartesian expansion.")


if __name__ == "__main__":
    target = HERE / "grid41.json"
    assert not target.exists(), "Preserve registered proposal bytes"
    data = registry()
    assert len(data["families"]) == 15 and data["primary_variations"] == 88
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("15 proposed families / 88 variants; no scoring")

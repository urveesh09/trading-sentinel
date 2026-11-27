"""Declare bounded hypotheses; no market data or strategy scores."""
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def registry():
    cases = [
        (461, "Deadline-safe liquidation", "IMPLEMENTATION_REPAIR", (),
         {"horizon_minutes": [20, 40], "reserve_minutes": [1, 2]}),
        (462, "Independent calibration gate", "VALIDATION", (461,),
         {"horizon_minutes": [20, 40], "offset_gate": ["SPLIT", "PREQUENTIAL"]}),
        (463, "Within-session latent drift", "CANDLE_INFORMATION", (462,),
         {"drift": ["RANDOM_WALK", "AR1"], "half_life_minutes": [5, 15]}),
        (464, "Physical direction asymmetry", "CANDLE_INFORMATION", (462,),
         {"features": ["SIDE_ID", "SIDE_AND_UNFOLDED_RETURNS"], "pooling": ["SHARED_INTERACTIONS", "PARTIAL_SIDE_POOLING"]}),
        (465, "Supported direct-net contract menu", "EXPRESSION", (462,),
         {"horizon_minutes": [20, 40], "score": ["EXPECTED_NET", "NET_PER_PREDICTED_DOWNSIDE"]}),
        (466, "Competing event timing", "EXIT_VALUE", (462,),
         {"target_C": [3, 6], "hazard": ["CONSTANT", "AGE_VARYING"]}),
        (467, "Post-jump information", "CANDLE_INFORMATION", (462,),
         {"shock_sigma": [4, 6], "hypothesis": ["CONTINUATION", "REVERSAL"]}),
        (468, "Constituent innovations", "NEW_DATA_INFORMATION", (462,),
         {"innovation": ["WEIGHTED_COMPONENT", "SECTOR_DISPERSION"], "lag_minutes": [1, 5]}),
        (469, "Value-based executable entry", "QUOTE_CONDITIONAL", (461, 462),
         {"ceiling": ["FIXED_1_PERCENT", "EXPECTED_NET_VALUE"], "placement": ["IMMEDIATE", "ONE_FRESH_QUOTE"]}),
        (470, "Received information event", "NEW_DATA_INFORMATION", (462,),
         {"event": ["MACRO_RELEASE", "CONSTITUENT_RELEASE"], "entry": ["SURPRISE", "FIRST_RESPONSE"]}),
        (471, "Cross-index innovations", "NEW_DATA_INFORMATION", (462,),
         {"predictor": ["COMMON_FACTOR_RESIDUAL", "RELATIVE_SECTOR_RESIDUAL"], "horizon_minutes": [20, 40]}),
        (472, "Real resolution transfer", "FIDELITY_DIAGNOSTIC", (461,),
         {"decision_seconds": [1, 5], "polling_seconds": [5, 10]}),
        (473, "Batch fee efficiency", "EXPOSURE", (461, 462),
         {"lots": [1, 2], "ticket_cap_rupees": [5000, 10000]}),
        (474, "Prospective falsification", "FORWARD_EVIDENCE", (461, 462),
         {"horizon_minutes": [20, 40], "execution_evidence": ["M", "Q"]}),
        (475, "Final modular comparison", "CONDITIONAL_INTEGRATION", (461, 462, 474),
         {"policy": ["B_ONLY", "ELIGIBLE_SOURCE_ONLY", "SHARED_FIFO", "SHARED_VALUE_RANK"]}),
    ]
    families = []
    for number, title, kind, needs, axes in cases:
        cells = [dict(id=f"EN{number}:{i:04}", parameters=dict(zip(axes, values)))
                 for i, values in enumerate(product(*axes.values()), 1)]
        assert len(cells) == 4
        families.append(dict(id=f"EN{number}", title=title, kind=kind,
                             prerequisite_work=[f"EN{x}" for x in needs], cells=cells))
    return dict(status="REVIEWED_PROPOSAL_NOT_SCORED", baseline="8fcef4e5", date="2026-11-27",
                maximum_primary_variants=60, families=families,
                caution="Prerequisite work is not an unrelated economic-parent veto. Native data/support/alias gates apply. Sixty is a ceiling, not mandatory scoring.")


if __name__ == "__main__":
    output = HERE/"grid42.json"
    assert not output.exists(), "Preserve registered proposal"
    output.write_text(json.dumps(registry(),indent=2)+"\n",encoding="utf-8",newline="\n")
    print("15 families, maximum 60 primary variants; no scoring")

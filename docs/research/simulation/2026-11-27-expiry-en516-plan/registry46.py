"""Thirty conditional work families, not an executable trading/score freeze."""
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
CONTRASTS = (
    ("FIRST_FAILURE", "ALL_FAILED_PREDICATES", "COUNT_ONLY_GATE_ABLATION"),
    ("CURRENT_CLOCKS", "ONE_SECOND_SUPPORTED_POLL", "ACTUAL_FRESH_EVENT"),
    ("FIRST_UP_FIRST_DOWN", "TWO_SPREAD_RISE", "FRICTION_SCALED"),
    ("ONE_LOT", "TWO_IF_AFFORDABLE", "FIXED_FEE_FIVE_PERCENT"),
    ("FIRST_OBSERVED_CUE", "TEN_SECONDS_LATER", "NEXT_COMPLETE_MINUTE"),
    ("BID_DISPLACEMENT", "TWO_FRESH_OBSERVATIONS", "UNDERLYING_ALIGNS"),
    ("OPENING_BREAK", "ACCEPTED_BREAK", "OPTION_BID_CONFIRMS"),
    ("RAW_E032_PULLBACK", "COMPLETED_TREND_FRESH_CROSS", "CROSS_AND_PAID_BID_RISE"),
    ("OPPOSITE_FIRST_MOVE", "REENTER_OLD_LEVEL", "OPPOSING_BID_CONFIRMS"),
    ("RANGE_TOUCH", "FRESH_RANGE_REJECTION", "REJECTION_AND_OPTION_BID"),
    ("REALIZED_EXPANSION", "QUOTED_IMPLIED_CONTEXT", "REMAINING_VALUE_INNOVATION"),
    ("FIRST_BREAK", "FIRST_CAUSAL_RETEST", "BID_HOLDS_DURING_RETEST"),
    ("SINGLE_DISPLACEMENT", "TWO_DEPTH_STATES", "OBSERVED_REPLENISHMENT"),
    ("LTP_DIRECTION", "BID_DIRECTION", "SUPPORTED_MICROPRICE"),
    ("UNDERLYING_ONLY", "LEAVE_OWN_OUT_PEERS", "PEER_AND_TERM"),
    ("INDEX_FUTURES_ONLY", "DATED_BASKET", "BASKET_SECTOR_RESIDUAL"),
    ("ORIGINAL_LIMIT", "LOCAL_VALUE_LIMIT", "CANCEL_DISAPPEARED_LAG"),
    ("SCHEDULE_ONLY", "AUTHENTIC_SURPRISE", "FIRST_RECEIVED_REACTION"),
    ("HARD_CONJUNCTION", "NATIVE_DIRECT_NET", "SOURCE_CALIBRATED_NET"),
    ("FIXED_POLICY", "CAUSAL_STATE", "INDEPENDENT_CHANNEL_STATE"),
    ("P21_NATIVE", "NEW_ENTRY_C0", "NEW_ENTRY_SUPPORTED_EXIT"),
    ("NATIVE_LOSS_CLOCK", "FRESH_BID_LOSS_CLOCK", "TWO_FRESH_LOSS_READS"),
    ("TWO_SPREAD_TRAIL", "PRIOR_NOISE_TRAIL", "NATIVE_SOURCE_TRAIL"),
    ("NATIVE_TARGET_RUNNER", "CONFIRMED_OUTLAY_RECOVERY", "SELL_ALL_SAME_THRESHOLD"),
    ("NATIVE_HOLD", "ARCHIVED_STALL", "STALL_AND_INFORMATION_DAMAGE"),
    ("PREMIUM_STOP", "FRESH_STRUCTURAL_FAILURE", "FAILURE_AND_INDEPENDENT_REVERSAL"),
    ("CURRENT_SELL_POLICY", "BOUNDED_DEPTH_SWEEP", "BOUNDED_REPRICE_RETRY"),
    ("ORIGINAL_SIZE", "ONE_LOT", "CALIBRATED_BOUNDED_SIZE"),
    ("ORIGINAL_GAIN_ADD", "NO_ADD", "SUPPORTED_MARGINAL_ADD"),
    ("P21_ONLY", "ONE_ACTIVE_POLICY", "ONE_SHARED_WALLET_COMPOSITION"),
)


def registry():
    text = (HERE / "FAMILIES46.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## (EN\d+) — (.+)$", text, re.M)
    assert [i for i,_ in headings] == [f"EN{i}" for i in range(516,546)]
    assert len(CONTRASTS) == 30
    families = []
    for idx, ((ident,title), variants) in enumerate(zip(headings,CONTRASTS,strict=True)):
        role = ("ACTIVITY_CLOCK_ECONOMICS" if idx<5 else "NATIVE_ENTRY_INFORMATION" if idx<20
                else "JOINT_ACTION_AND_EXITS" if idx<27 else "CAPITAL_AND_COMPOSITION")
        families.append(dict(id=ident,title=title,role=role,status="PROPOSED_NOT_RUN",
            contrasts=[dict(id=f"{ident}:{j:04d}",name=name,status="NOT_RUN")
                       for j,name in enumerate(variants,1)]))
    return dict(baseline="e43e83d9", families=families, maximum_primary_contrasts=90,
                mandatory_all_family_scoring=False, new_strategies_scored=0,
                initial_entry_mechanism_budget=3, prospective_primary_hypotheses_maximum=2)


if __name__=="__main__":
    result=registry()
    target=HERE/"families46.json"
    if target.exists():
        assert json.loads(target.read_text(encoding="utf-8"))==result
    else:
        target.write_text(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2)+"\n",
                          encoding="utf-8",newline="\n")
    print("30 proposed families, 90 maximum contrasts, no strategy score")

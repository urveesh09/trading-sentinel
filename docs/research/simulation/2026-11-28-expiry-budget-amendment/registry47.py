"""Effective owner-amended proposal: 30 existing plus seven new families."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.with_name("2026-11-27-expiry-en516-plan")
ADDED=(
    (546,"Shared session allocation",("FULL_REMAINING","HALF_FIRST","CALIBRATED_FRACTION")),
    (547,"Effective-cap propagation",("LEGACY_REFERENCE","SESSION_EXPRESSION","SESSION_EXPRESSION_AND_SIZE")),
    (548,"Newly affordable contracts",("ORIGINAL_OTM","AFFORDABLE_ATM","SUPPORTED_NEARER_ITM")),
    (549,"One-second coherent decisions",("MINUTE","TEN_SECONDS","ONE_SECOND")),
    (550,"One-second loss and trail checks",("NATIVE_MINUTE","SUPPORTED_SECOND","TWO_OBSERVATIONS")),
    (551,"Matched native resolution",("GENUINE_ONE_SECOND","DERIVED_TEN_SECONDS","DERIVED_MINUTE")),
    (552,"Budget and timing integration",("BUDGET_ONLY","BUDGET_AND_FASTER_POLICY","STAGED_AND_FASTER_POLICY")),
)


def registry():
    source=BASE/"families46.json"
    old=json.loads(source.read_text(encoding="utf-8"))
    families=old["families"]
    assert len(families)==30 and all(f["status"]=="PROPOSED_NOT_RUN" for f in families)
    for family in families:
        family["effective_amendment"]="OWNER_SESSION_RISK_20261128"
    for n,title,contrasts in ADDED:
        families.append(dict(id=f"EN{n}",title=title,role="BUDGET_AND_ONE_SECOND_EXTENSION",
            status="PROPOSED_NOT_RUN",effective_amendment="OWNER_SESSION_RISK_20261128",
            contrasts=[dict(id=f"EN{n}:{i:04d}",name=name,status="NOT_RUN") for i,name in enumerate(contrasts,1)]))
    assert [f["id"] for f in families]==[f"EN{n}" for n in range(516,553)]
    return dict(baseline="c67cefae",prior_proposal_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        amendment="OWNER_SESSION_RISK_20261128",families=families,maximum_primary_contrasts=111,
        new_strategies_scored=0,mandatory_all_family_scoring=False,
        candidate=dict(opening_wallet_paise=3_000_000,shared_session_loss_max_paise=1_000_000,
            fixed_ticket_cap_paise=None,initial_and_add_share_one_budget=True,
            permanent_wallet_floor_paise=None,inherited_three_lot_cap=False,
            inherited_one_third_free_cash_cap=False,
            default_allocation="REMAINING_SESSION_ALLOWANCE",sweep_fraction=.5,
            one_lot_controls_are_not_candidate_limits=True,
            trade_bar_seconds_supported_without_depth_claim=True),
        historical_controls="Keep exact original caps, clocks, fees and ledger; never silently overwrite")


if __name__=="__main__":
    data=registry()
    path=HERE/"families47.json"
    if path.exists():
        assert json.loads(path.read_text(encoding="utf-8"))==data
    else:
        path.write_text(json.dumps(data,sort_keys=True,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("37 effective proposed families; 111 maximum contrasts; fixed candidate ticket cap absent")

"""Generate a bounded work registry, not strategies or financial outcomes."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
SPECS=[
 (486,"Native evidence normalization","EVIDENCE_REPAIR",[],"parser",["LEGACY","DECLARED_SCHEMA","STRICT_INTERVAL"]),
 (487,"Recorded-date source recomputation","LIFECYCLE_VALIDATION",[486],"source",["B","L","P21"]),
 (488,"Physical economic uncertainty","ECONOMIC_VALIDITY",[],"volume_basis",["RAW_UNITS","RAW_LOTS","VERIFIED_ONLY"]),
 (489,"Thesis and expression separation","SOURCE_ARCHITECTURE",[486,488],"policy",["LEGACY_COUPLED","SEPARATED_B","SEPARATED_P21"]),
 (490,"Sparse asymmetric evidence","INFERENCE_DIAGNOSTIC",[],"method",["LEGACY_SIGN_FLIP","LOSS_BOUND_PROFIT","BOUNDED_UTILITY_PAIR"]),
 (491,"Actual affordable expression","EXPRESSION_POLICY",[488,489],"route",["ORIGINAL","NEAREST_AFFORDABLE_ATM","FRICTION_PER_RESPONSE"]),
 (492,"Received-clock source orders","EXECUTION_POLICY",[486,487,488],"order",["SOURCE_LIMIT","FIRST_FRESH_ASK_LIMIT","ONE_REFRESH_SOURCE_CEILING"]),
 (493,"Noncompeting source sleeves","PORTFOLIO_DIAGNOSTIC",[487,488],"pair",["P21_L","P21_B","B_L"]),
 (494,"Observe beyond funded orders","LEARNING_DIAGNOSTIC",[490],"mask",["FUNDED_ONLY","THESIS_INTENTS","MATCHED_OPPORTUNITIES"]),
 (495,"Received option information","CONDITIONAL_INFORMATION",[486,488,490],"input",["BASELINE","OWN_RESPONSE_RESIDUAL","PEER_EXCLUDING_STRIKE"]),
 (496,"Remaining flow information","CONDITIONAL_INFORMATION",[486,488,490],"input",["PRICE_RESPONSE","PRICE_PLUS_SAMPLED_OFI","PRICE_OFI_REPLENISHMENT"]),
 (497,"Cross-sectional lead","CONDITIONAL_INFORMATION",[488,490],"basket",["DATED_WEIGHTED","FIXED_FIT_START","SECTOR_RESIDUAL"]),
 (498,"Received event surprise","CONDITIONAL_INFORMATION",[488,490],"event",["SCHEDULE_ONLY","AUTHENTICATED_SURPRISE","FIRST_RESPONSE"]),
 (499,"Supported management and risk","CONDITIONAL_MANAGEMENT",[487,490],"policy",["NATIVE","ONE_VALUE_CHECK","CHECK_AND_ONE_PAID_ADD"]),
 (500,"Minimal prospective challenge","CONDITIONAL_INTEGRATION",[487,488,490],"identity",["AUDITED_P21","AUDITED_L","SIMPLEST_ELIGIBLE_COMPOSITION"]),
]


def main():
    target=HERE/"families44.json"
    assert not target.exists()
    families=[]
    for n,title,kind,requires,key,values in SPECS:
        cells=[dict(id=f"EN{n}:{i:04d}",parameters={key:value}) for i,value in enumerate(values,1)]
        families.append(dict(id=f"EN{n}",title=title,kind=kind,requires=requires,cells=cells))
    out=dict(baseline="4f109aea",status="PROPOSAL_NOT_SCORED",specification="FAMILIES44.md",protocol="PROTOCOL44.md",
             maximum_primary_contrasts=45,new_trading_policies_scored=0,families=families,
             not_fifteen_new_alphas=True,conditional_information_reopenings=[495,496,497,498])
    target.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("15 bounded work families; maximum 45 primary contrasts; no candidate scored")


if __name__=="__main__": main()

"""Create a bounded proposal registry. No price data, models or scores."""
from itertools import product
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
SPECS=[
 (476,"Historical economic basis","VALIDITY",[],{"lot_basis":["NORMALIZED","DATED"],"tariff_basis":["NORMALIZED","DATED"]}),
 (477,"Known-answer pipeline challenge","FALSIFICATION",[],{"world":["NULL","MODERATE_PAID_EDGE","RARE_CONVEX_EDGE","CONTEMPORANEOUS_ONLY"]}),
 (478,"Source versus management kernel","ATTRIBUTION",[476,477],{"source":["P21","B"],"exit_kernel":["P21","B"]}),
 (479,"Sparse-source gate power","SELECTION_DESIGN",[477],{"gate":["CALENDAR10_LEGACY","CALENDAR60","EVENT5_CAP120","EVENT10_CAP120"]}),
 (480,"Executable reference transfer","EXECUTION_VALIDATION",[476],{"source":["B","L"],"order":["IMMEDIATE_MARKETABLE_LIMIT","ORIGINAL_SOURCE_CAP"]}),
 (481,"Received constituent innovations","CONDITIONAL_INFORMATION",[476,477],{"basket":["DATED_WEIGHTS","FIXED_TOP10"],"seconds":[30,60]}),
 (482,"Received option residual repricing","CONDITIONAL_INFORMATION",[476,477],{"statistic":["PARITY_FORWARD_INNOVATION","PEER_PREMIUM_RESIDUAL"],"max_age_seconds":[2,5]}),
 (483,"Information after price impact","CONDITIONAL_INFORMATION",[476,477],{"window_seconds":[5,15],"input":["FUTURES_SAMPLED_OFI","FUTURES_OFI_PLUS_OPTION_RESIDUAL"]}),
 (484,"New-information continuation management","CONDITIONAL_MANAGEMENT",[477],{"horizon_minutes":[1,3],"input":["SUPPORTED_EN482","SUPPORTED_EN483"]}),
 (485,"Single-wallet prospective challenge","CONDITIONAL_INTEGRATION",[476,477,480],{"policy":["AUDITED_B_ONLY","ELIGIBLE_SOURCE_ONLY","SHARED_FIFO","SHARED_B_RESERVED"]}),
]


def main():
    target=HERE/"families43.json"
    assert not target.exists()
    families=[]
    for number,title,kind,requires,axes in SPECS:
        keys=list(axes)
        cells=[dict(id=f"EN{number}:{n:04d}",parameters=dict(zip(keys,values,strict=True)))
               for n,values in enumerate(product(*(axes[k] for k in keys)),1)]
        assert len(cells)==4
        families.append(dict(id=f"EN{number}",title=title,kind=kind,requires=requires,cells=cells))
    out=dict(baseline="da24b3c1",status="PROPOSAL_NOT_SCORED",maximum_primary_contrasts=40,
             evidence_contract="PROTOCOL43.md",specification="FAMILIES43.md",families=families,
             management_requires_supported_new_input=True,not_ten_new_alphas=True,
             previously_blocked_research_continuations=["EN481","EN482","EN483"])
    target.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("10 work families, maximum 40 primary contrasts, no strategy scoring")


if __name__=="__main__":
    main()

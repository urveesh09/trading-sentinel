"""Write/validate proposal parameters only;never load prices or score a strategy."""
from pathlib import Path
from itertools import product
import hashlib,json,re,subprocess,sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def families():
    specs=[
        (366,'forecast_to_fill_waterfall','DIAGNOSTIC',dict(horizon_minutes=[2,4,8],population=['EC2','GRID3'])),
        (367,'underlying_then_option','MODEL',dict(horizon_minutes=[2,4,8],estimator=['RIDGE','HUBER'])),
        (368,'joint_path_payoff','MODEL',dict(horizon_minutes=[4,8,12],barrier_pair=['TP025_SL020','TP050_SL025'])),
        (369,'separate_tail_head','MODEL',dict(horizon_minutes=[8,12,20],tail_premium_gain=[1.,2.])),
        (370,'cross_strike_repricing','MODEL',dict(response_minutes=[5,10],confirm_minutes=[2,3])),
        (371,'shock_persistence','MODEL',dict(state_fit_expiries=[20,40],switch_margin=[0.,.15])),
        (372,'subminute_feasibility','DIAGNOSTIC_NATIVE',dict(service_seconds=[5,15,30],receipt_seconds=[2,5])),
        (373,'payoff_contract_selection','STRATEGY',dict(rank=['NET','NET_PER_RESERVE'],initial_cap=[2500,5000])),
        (374,'executable_value_cap','NATIVE_STRATEGY',dict(cap_mode=['FIXED_1PCT','CONSERVATIVE_VALUE'],validity_seconds=[5,15,30])),
        (375,'incremental_winner_exit','STRATEGY',dict(arm_R=[.25,.5],trigger=['STALL','VALUE_NEGATIVE','BOTH'])),
        (376,'conditional_runner','STRATEGY',dict(checkpoint_gain=[.5,1.],runner_fraction=[.25,.5],retain=['MEAN','CUSHIONED'])),
        (377,'entry_invalidation','STRATEGY',dict(damage_sigma=[.5,1.],persistent_reviews=[2,3])),
        (378,'marginal_addition','STRATEGY',dict(gain_R=[.125,.25],add_value=['MEAN','CUSHIONED'])),
        (379,'confidence_allocation','CAPITAL',dict(kelly_fraction=[.125,.25],campaign_cap=[2500,5000])),
        (380,'fixed_shared_wallet','PORTFOLIO',dict(bundle=['B_PLUS_V0','S15_MG05_PLUS_V0'],quota=['PARENT_RESERVED','EQUAL_SLEEVES'],risk=['FIXED2500','EN379_0004'])),
    ]
    out=[]
    for number,name,kind,axes in specs:
        cells=[dict(id=f'EN{number}:{i:04}',parameters=dict(zip(axes,values))) for i,values in enumerate(product(*axes.values()),1)]
        out.append(dict(id=f'EN{number}',name=name,kind=kind,axes=axes,cells=cells))
    return out


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    fs=families();grid=dict(status='PROPOSAL_NOT_EXECUTABLE_FREEZE',families=fs,V0='EN368:0004',
        held_tail_reference='EN369:0003',integration_risk_reference='EN379:0004',
        main_parameter_settings=82,diagnostic_settings=12,monetary_settings=70,
        named_controls_additional=True,native_core_dates=['2026-11-03','2026-11-09'],
        user_wallet=30000,user_max_day_risk=10000,default_cash_floor=22000,
        research_only_authorized_cash_floor=20000,results_read_or_computed=False)
    assert len(fs)==15 and [int(f['id'][2:]) for f in fs]==list(range(366,381))
    assert sum(len(f['cells']) for f in fs)==82
    assert sum(len(f['cells']) for f in fs if f['kind'].startswith('DIAGNOSTIC'))==12
    cells={c['id']:c for f in fs for c in f['cells']};assert len(cells)==82
    assert cells['EN368:0004']['parameters']==dict(horizon_minutes=8,barrier_pair='TP050_SL025')
    assert cells['EN369:0003']['parameters']==dict(horizon_minutes=12,tail_premium_gain=1.)
    assert cells['EN379:0004']['parameters']==dict(kelly_fraction=.25,campaign_cap=5000)
    text=(HERE/'FAMILIES36.md').read_text(encoding='utf-8')
    assert re.findall(r'^## (EN\d+) ',text,re.M)==[f['id'] for f in fs]
    p=HERE/'grids36.json';p.write_text(json.dumps(grid,indent=2)+'\n',encoding='utf-8',newline='\n')
    prior=ROOT/'docs/research/simulation/2026-11-25-expiry-en359'
    acceptance=json.loads((prior/'acceptance35.json').read_text(encoding='utf-8'));assert acceptance['status']=='PASS'
    for name,h in acceptance['deliverables'].items():assert sha(prior/name)==h,name
    docs=['PLAN36.md','DIAGNOSIS36.md','CONTRACT36.md','FAMILIES36.md','PROTOCOL36.md','SOURCES36.md',
          'README.md','BANNER_PLAN36.md','grids36.json','make_grid36.py','.gitattributes']
    receipt=dict(status='PASS_PROPOSAL_STRUCTURE_ONLY',families=15,settings=82,diagnostic=12,monetary=70,
        unique_ids=82,predecessor_sha256=sha(prior/'acceptance35.json'),predecessor_artifacts_checked=len(acceptance['deliverables']),
        proposal_hashes={n:sha(HERE/n) for n in docs},source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        python=sys.version,new_financial_scores=0,production_edited=False,executable_strategy_freeze=False)
    (HERE/'validation36.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PROPOSAL36 STRUCTURE PASS:15families,82settings(12diagnostic/70monetary);predecessor artifacts valid;no new scores')


if __name__=='__main__':main()

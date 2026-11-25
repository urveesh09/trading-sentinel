"""Validate the proposed grid and prior evidence bindings. No new backtest."""
from pathlib import Path
import hashlib,json,re,subprocess
from grid34 import HERE,make_grid

ROOT=HERE.parents[3]
P32=HERE.parent/'2026-11-25-expiry-en329'
P33=HERE.parent/'2026-11-25-expiry-en339'
FILES=['PLAN.md','CONTRACT34.md','FAMILIES34.md','PROTOCOL34.md','LESSONS_AND_DATA34.md','SOURCES34.md','README.md','BANNER_PLAN34.md','grid34.py','validate34.py','grids34.json','.gitattributes']


def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,z):p.write_text(json.dumps(z,indent=2)+'\n',encoding='utf-8',newline='\n')


def main():
    z=read(HERE/'grids34.json');assert z==make_grid();fs=z['families']
    assert [f['family'] for f in fs]==[f'EN{i}' for i in range(344,359)]
    counts=[len(f['primary_cells']) for f in fs];assert counts==[6,4,4,4,4,4,4,4,6,4,4,4,4,4,8]
    ids=[c['id'] for f in fs for c in f['primary_cells']];assert len(ids)==len(set(ids))==68
    assert z['total_primary_settings']==68 and z['new_financial_scores']==0
    for name in ('EC2','EARLY60','REPAIR75_TWO'):assert z['fixed_components'][name] in ids
    cells={c['id']:c for f in fs for c in f['primary_cells']}
    assert cells['EN344:0004']['parameters']==dict(horizon_minutes=2,futures_agreement='ON')
    assert cells['EN346:0003']['parameters']==dict(setup_ER10=.60,placement='EARLY_INSIDE')
    assert cells['EN348:0004']['parameters']==dict(shock_retracement=.75,acceptance_minutes=2)
    assert cells['EN358:0002']['parameters']==dict(auxiliary_MG='OFF',parent_exit='B',parent_A50_add='ON')
    assert cells['EN358:0006']['parameters']==dict(auxiliary_MG='ON',parent_exit='B',parent_A50_add='ON')
    supported=sum(c['minute_support']=='CONDITIONAL_INPUTS' for c in cells.values());assert supported==44
    inv=z['invariants'];assert inv['own_cash']-inv['protected_floor_initial']==inv['initial_authorization_upper_bound']==8000
    assert inv['absolute_day_risk_ceiling']==10000 and inv['reload_wait_replaces_default_cooldown']
    assert not any(inv[k] for k in ('profits_recycle_day_risk','short_options','production_change'))
    for budget in (0,1250,4000,5000,8000,10000):
        aux=min(2500,max(0,budget-5000));parent=budget-aux
        assert parent+aux==budget and parent>=min(5000,budget) and 0<=aux<=2500
    md=(HERE/'FAMILIES34.md').read_text(encoding='utf-8')
    assert re.findall(r'^## (EN\d+)',md,re.M)==[f['family'] for f in fs]
    for n in FILES:assert (HERE/n).is_file() and (HERE/n).stat().st_size>0
    # Read-only prior receipts/reports,not a rerun of their strategy engines.
    a=read(P33/'acceptance32_33.json');assert a['status']=='PASS' and not a['qualified']
    bindings={}
    for rel,h in a['receipts'].items():
        p=HERE.parent/rel;assert sha(p)==h,rel;assert read(p)['status']=='PASS';bindings[rel]=h
    for folder,names in [(P32,['summary32.json','freeze32.json']),
                         (P33,['summary33.json','freeze33.json','TRADE_CASE32_33.md','REPORT32_33.md'])]:
        for n in names:
            rel=folder.name+'/'+n;p=folder/n;assert sha(p)==a['deliverables'][rel],rel;bindings[rel]=sha(p)
    rows=read(P33/'summary33.json')['rows']
    def book(cid,lane):return next(r for r in rows if (r['config'],r['lane'],r['index'],r['controller'])==(cid,lane,'NIFTY','PRIMARY'))
    B=book('REF32:EN319:0007','MINUTE');BN=book('REF32:EN319:0007','SECOND')
    MG=book('EN342:0002','SECOND');U=book('EN331:0001','SECOND');S=book('EN340:0001','SECOND')
    assert B['continuous']['ordinary']['P']==36885.32
    assert MG['continuous']['ordinary']['P']==166.28 and MG['continuous']['adverse']['P']==52.64
    assert U['continuous']['adverse']['P']==78.25 and S['continuous']['ordinary']['P']==2309.72
    assert BN['continuous']['ordinary']['P']==1268.47
    facts=dict(B_minute=B,B_native=BN,MG_native=MG,ungated_micro_native=U,S15_native=S,
        caution='All old evidence exposed. Native NIFTY onlytwo request-complete sessions. MG adverse money fell25.61;ordinary and drawdown improvement are not universal dominance.')
    write(HERE/'references34.json',facts)
    # Check relative prose links,with the banner interpreted at its root-guide destination.
    for p in HERE.glob('*.md'):
        base=ROOT/'docs' if p.name.startswith('BANNER_') else HERE
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if '://' not in target and not target.startswith('#'):assert (base/target.split('#')[0]).exists(),(p.name,target)
    receipt=dict(status='PASS',scope='PLAN_AND_PRIOR_REPORT_BINDINGS_ONLY',families=15,primary_settings=68,
        minute_conditional_settings=supported,native_only_settings=68-supported,primary_counts=dict(zip([f['family'] for f in fs],counts)),
        source={n:sha(HERE/n) for n in FILES},prior_bindings=bindings,references_sha256=sha(HERE/'references34.json'),
        prior_delivery='a934588cddbd50c67b1fe063036f712f0ed8a4ac',head_at_validation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        new_strategy_implementation=False,new_scores=0,provider_calls=0,production_edits=False,
        limits='Does not establish strategy feasibility,activation,correct implementation or profit;those require later source/data/settings freeze and score.')
    write(HERE/'validation34.json',receipt);print('PLAN34 PASS:15families/68settings,44conditional minute/24native-only;no new scores')


if __name__=='__main__':main()

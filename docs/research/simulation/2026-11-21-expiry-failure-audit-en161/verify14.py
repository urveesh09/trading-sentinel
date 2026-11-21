"""Independent receipt arithmetic, hypothesis grid and preserved-source checks."""
from collections import Counter
import audit14 as A
R=A.R

def main():
    R.verify_freeze();x=R.read(A.HERE/'audit-results.json');m=R.read(A.HERE/'mechanics-results.json');c=R.read(A.HERE/'cache-probe.json')
    checked=events=0
    for key,arms in x['references'].items():
        sp=R.E.L4.Spec if hasattr(R.E.L4,'Spec') else None
        lot=65 if key.endswith('|NIFTY') else 20
        for sc,a in arms.items():
            assert round(sum(p['net'] for p in a['parents']),2)==a['net']
            assert abs(sum(p['fees'] for p in a['parents'])-a['fees'])<.03
            assert abs(a['winning_net']+a['losing_net']-a['net'])<.03
            for p in a['parents']:
                cash=0.;fees=0.;q=0
                for e in p['events']:
                    value=e['price']*e['lots']*lot;cash+=value*(-1 if e['side']=='BUY' else 1)-e['fees'];q+=e['lots']*(1 if e['side']=='BUY' else -1);fees+=e['fees'];events+=1
                    assert q>=0
                assert q==0 and abs(cash-p['net'])<.04,(key,sc,p['day'],cash,p['net']);checked+=1
                assert abs(p['proceeds']/p['premium']-p['cashout_multiple'])<.000051
    assert x['classifications']['scored_cells']==120 and x['classifications']['positive_adverse_wallet']==119
    for u,ds in x['oracle'].items():
        assert len(ds)==(197 if u=='NIFTY' else 63)
        for a in ds:
            if a['best']:
                b=a['best'];assert b['exit_i']>b['entry_i'];assert b['multiple']>0
                assert b['entry_i']+556>=780 and b['entry_i']+556<900 and b['exit_i']+556<=914
    assert m['status']=='PASS' and len(m['prefix_samples'])==12
    assert len(c['corrected_prefix_checks'])==66 and c['stale_results']>0
    assert m['march28']['E032_native']['independent']['net']==11770.72
    assert m['march28']['E032_native']['wallet']['scale']==0
    for a in m['positive_controls']:
        assert a['result']['cashout_multiple']>10 if a['tail'] else a['result']['cashout_multiple']<3
    grid=R.read(A.HERE/'family-grid.json');ids=[a['id'] for a in grid['families']]
    assert ids==['EN'+str(n) for n in range(161,171)]
    import math
    counts={a['id']:math.prod(len(v) for v in a['axes'].values()) for a in grid['families']}
    assert sum(counts.values())==80 and all(counts[a['id']]==a['cells'] for a in grid['families'])
    assert grid['status']=='PROPOSED_NOT_SCORED'
    for name in ('audit14.py','mechanics14.py','cache_probe14.py'):
        obj=R.read(A.HERE/({'audit14.py':'audit-results.json','mechanics14.py':'mechanics-results.json','cache_probe14.py':'cache-probe.json'}[name]))
        assert R.source_sha(A.HERE/name)==obj.get('source_sha',obj.get('source_audit_sha')),name
    A.save('verification14.json',dict(status='PASS',parent_cashflows=checked,event_cashflows=events,corrected_prefixes=66,feature_prefixes=12,families=counts,candidate_cells=80,prior_freeze_valid=True,prior_financial_results_changed=False,limitations='Focused arithmetic and sampled causal controls; not exhaustive code correctness, live execution or profitable strategies.',source_sha=R.source_sha(__file__)))
    print('VERIFY14 PASS',checked,events,'cashflows;80 proposed cells')

if __name__=='__main__':main()

"""Independent vectorized cross-check of the new descriptive diagnosis."""
from collections import Counter,defaultdict
import statistics
import sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.with_name('2026-11-26-expiry-en411')))
import round38c as C
from round38c import Q
import label37


def main():
    C.guard()
    z=Q.read(HERE/'diagnostic.json');f=Q.read(HERE/'feasibility.json')
    contract=Q.read(HERE/'diagnostic-contract.json')
    assert contract['source']==Q.sha(HERE/'investigate39.py') and contract['plan']==Q.sha(HERE/'PLAN_SLICE.md')
    ix=Q.read(Q.PREV/'action-label-index.json');proof=Counter()
    for u,book in Q.Run.books().items():
        counts=Counter();fees=defaultdict(list);values=defaultdict(list);dates=defaultdict(set)
        for t in book:
            item=ix[u+'|'+t.day];p=label37.CACHE/item['file']
            assert Q.sha(p)==item['sha256']==z['input_label_hashes'][str(p.relative_to(Q.ROOT))]
            proof['hashed_label_files']+=1
            for a in Q.read(p)['actions']:
                if not a['grid']:continue
                counts['grid_actions']+=1
                for arm in ('ordinary','adverse'):
                    r=a['outcomes']['H20'][arm];pre=arm+'|'
                    if r['label']=='NOT_FILLED':counts[pre+'not_filled']+=1;continue
                    counts[pre+'filled']+=1;proof['filled_actions_checked']+=1
                    counts[pre+'positive_gross']+=int(r['gross']>0);counts[pre+'positive_net']+=int(r['net']>0)
                    counts[pre+'gross_positive_net_nonpositive']+=int(r['gross']>0 and r['net']<=0)
                    fees[arm].append(r['fees']);values[arm].append(r['net'])
                    i,j=r['buy_bar'],a['j'];end=np.searchsorted(t.minute,min(t.minute[i]+20,914),side='right')
                    close=t.q[i:end,j,3];low=t.q[i:end,j,2];valid=np.isfinite(close)&np.isfinite(low)
                    h=lambda q:np.where(q<10,.025,np.where(q<50,.05,np.where(q<100,.1,.525)))
                    bid=np.round(np.floor(np.round((close-h(close))/.05,6))*.05,2)
                    lo=np.round(np.floor(np.round((low-h(low))/.05,6))*.05,2)
                    stop=np.flatnonzero(valid&(lo<=.65*r['buy_price']))
                    stop_at=int(stop[0]) if len(stop) else None
                    for m in (1.2,1.5,2.,5.,10.):
                        touch=np.flatnonzero(valid&(bid>=m*r['buy_price']))
                        hit=int(touch[0]) if len(touch) else None
                        counts[pre+str(m)+'|touch']+=int(hit is not None)
                        counts[pre+str(m)+'|before_stop']+=int(hit is not None and (stop_at is None or hit<stop_at))
                        if arm=='ordinary' and hit is not None:dates[str(m)].add(t.day)
                        proof['first_passage_comparisons']+=1
        expected=z['overall'][u]
        for key,value in counts.items():assert expected['counts'].get(key,0)==value,(u,key,value,expected['counts'].get(key))
        for a,vs in fees.items():
            assert statistics.median(vs)==expected['median_round_trip_fees'][a]
            assert abs(statistics.mean(values[a])-expected['mean_H20_net'][a])<1e-10
        assert {m:len(v) for m,v in dates.items()}==f[u]['dates_with_observed_ordinary_multiplier']
        c=f[u]['counts']
        for mode in ('ATM','ITM1'):
            assert c.get(mode+'|fits_2500',0)<=c.get(mode+'|fits_5000',0)<=c.get(mode+'|fits_10000',0)<=c[mode+'|current_observed_with_capacity']
    # Exact prior-delivery integrity, without pretending to rederive all its alpha logic.
    manifest=Q.read(Q.HERE/'FINAL_MANIFEST.json')
    for n,h in manifest['files'].items():assert Q.sha(Q.HERE/n)==h,n
    proof['prior_delivery_files_hashed']=len(manifest['files'])
    Q.atomic(HERE/'verification39.json',dict(status='PASS',counts=proof,
        scope='Independent vectorized target/stop order, exact label accounting summaries, date counts, input/old-delivery hashes and affordability monotonicity. Does not independently reproduce all old action-label management or a future strategy.',
        diagnostics_only=True,new_candidate_scored=False))
    print('Diagnostic verification PASS',dict(proof),flush=True)


if __name__=='__main__':main()

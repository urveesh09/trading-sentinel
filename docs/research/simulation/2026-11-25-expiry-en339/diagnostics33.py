"""Post-score descriptive diagnostics,not a prespecified significance test."""
from collections import Counter
import numpy as np
import run33 as R
from report33 import comparator


def main():
    R.verify_freeze();ix=R.V.read(R.HERE/'ledger-index33.json');rng=np.random.default_rng(339343)
    rows=[];fits=[]
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');c=R.REG[cid]
        if cid not in R.OWN:continue
        ref=comparator(c)+'|'+lane+'|'+u+'|'+ctl
        if ref not in ix:ref=comparator(c)+'|'+lane+'|'+u+'|PRIMARY'
        a=R.V.read(R.CACHE/item['file']);b=R.V.read(R.CACHE/ix[ref]['file'])
        for sc in ('ordinary','adverse'):
            aa={d['day']:d for d in a['days'][sc]};bb={d['day']:d for d in b['days'][sc]};dates=sorted(aa)
            assert aa.keys()==bb.keys();delta=np.array([aa[d]['net']-bb[d]['net'] for d in dates]);n=len(dates)
            sampled=rng.integers(0,n,size=(10000,n),dtype=np.int32);totals=delta[sampled].sum(1)
            year={y:dict(candidate=round(sum(aa[d]['net'] for d in dates if d.startswith(y)),2),
                         control=round(sum(bb[d]['net'] for d in dates if d.startswith(y)),2),
                         funded_union=sum(bool(aa[d]['groups'] or bb[d]['groups']) for d in dates if d.startswith(y))) for y in sorted({d[:4] for d in dates})}
            sorted_net=sorted((aa[d]['net'] for d in dates),reverse=True)
            rows.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,comparator=ref,
                changed_dates=int(np.count_nonzero(abs(delta)>.005)),delta_fresh=round(float(delta.sum()),2),
                date_bootstrap_delta_interval=np.quantile(totals,[.025,.975]).tolist(),
                net_without_best2=round(sum(sorted_net[2:]),2),years=year,qualified=False,formal_significance=False))
    R.V.atomic(R.HERE/'diagnostics33.json',dict(rows=rows,status='DESCRIPTIVE_POST_SCORE',formal_significance=False,
        limits='Added after outcomes read. Whole-date10k resampling;no selection adjustment or exchangeability/independent-years claim. Not a prospective test or qualification.'))
    print('DIAGNOSTICS33',len(rows),'model comparisons;no formal significance')


if __name__=='__main__':main()

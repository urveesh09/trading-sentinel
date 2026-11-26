"""Additional independent label-cost and all-date calibration checks;no scores."""
from collections import Counter
import math
import numpy as np
import run35 as Q
import labels35 as L
from verify35 import independent_coefficient


def main():
    Q.verify_freeze();data=L.getdata();n=Counter()
    tapes={('MINUTE',u,t.day):t for u,b in Q.R.P.R.Q32.minute_books().items() if u in ('NIFTY','SENSEX') for t in b}
    for u,b in Q.R.P.native_books():
        for t in b:tapes['NATIVE_MINUTE',u,t.day]=t.minute_tape24
    for r in data['rows']:
        t=tapes[r['lane'],r['cohort'],r['day']];i,j=r['i'],r['j'];raw=float(t.q[i,j,3]);sp=Q.R.P.R.V.L4.spec_of(t);lib=Q.R.P.R.V.L4
        ask,bid=lib.ask_of(raw),lib.bid_of(raw)
        assert ask==r['ask'] and bid==r['bid'] and sp.lot==r['lot']
        cost=(ask-bid)*sp.lot+lib.fee(sp,ask,sp.lot,True)+lib.fee(sp,bid,sp.lot,False)
        assert abs(cost-r['cost'])<1e-9;n['source_costs']+=1
        for H in (1,2,4):
            y=r['labels'][str(H)];k=i+H
            known=k<t.n and np.isfinite(t.q[k,j,3]) and t.q[k,j,3]>0
            assert (y is not None)==bool(known)
            if not known:n['unknown_labels']+=1;continue
            end=lib.bid_of(float(t.q[k,j,3]));net=round((end-ask)*sp.lot-lib.fee(sp,ask,sp.lot,True)-lib.fee(sp,end,sp.lot,False),2)
            assert abs(y['mark_net']-net)<.001
            assert abs(y['bid']-end)<1e-9
            z=None if not np.isfinite([t.close[i],t.close[k]]).all() else r['direction']*float(t.close[k]-t.close[i])
            assert y['index_directional_move']==z;n['endpoint_cost_labels']+=1
    dates={u:set(ds) for u,ds in data['dates'].items()}
    for u,b in Q.R.P.native_books():
        for t in b:dates[t.und].add(t.day)
    status=Counter()
    for c in Q.REG.values():
        if c.family!=363 or c.kind!='CELL':continue
        for u,ds in dates.items():
            for date in sorted(ds):
                v=L.learned(u,date,c.x['calibration']);alt=independent_coefficient(data,u,date,c.x['calibration'])
                assert (v['value'] is None)==(alt is None)
                if alt is not None:assert abs(alt-v['value'])<1e-12
                assert all(d<date for d in v['training_dates'])
                expected=sorted(d for d in data['dates'][u] if d<date)[-c.x['calibration']['window']:]
                assert v['training_dates']==expected
                status['UNKNOWN' if alt is None else 'ZERO' if alt==0 else 'POSITIVE']+=1;n['calibration_dates']+=1
    Q.R.atomic(Q.HERE/'supplement35.json',dict(status='PASS',checks=dict(n),calibration_status=dict(status),
        source=Q.R.sha(Q.HERE/'supplement35.py'),scope='Independent endpoint/cost identities and calibration on every date,including abstentions;no strategy rescore'))
    print('SUPPLEMENT35 PASS',dict(n),dict(status))


if __name__=='__main__':main()

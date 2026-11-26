"""V3 verifier bootstrap plus independent planned-fee and arrival-damage checks."""
import sys
import math
from collections import Counter
import numpy as np
import round38c as V
import verify38 as Old


def supplemental():
    counts=Counter()
    index=V.Q.read(V.Q.HERE/'ledger-index.json')
    books={u:{t.day:t for t in b} for u,b in V.Q.Run.books().items()}
    for key,z in index.items():
        ledger=V.Run.read_case(z['id'],z['underlying'])
        panels=list(ledger['independent'].values())+[rows for ctls in ledger['wallets'].values() for rows in ctls.values()]
        for rows in panels:
            for row in rows:
                t=books[z['underlying']][row['day']];s=V.Q.R.L4.spec_of(t)
                c=V.Q.REG[row['effective_case']];a=V.Q.actions(c)
                for e in row['trace']:
                    i=e['i']
                    if e['event']=='AGE_CHECK38':
                        k=e['origin'];x=a[413];valid=k>=21 and t.minute[k-1]-t.minute[k-21]==20
                        values=t.close[k-21:k]
                        sigma=float(np.sqrt(np.mean(np.diff(values)**2))) if valid and np.isfinite(values).all() else None
                        if sigma==0:sigma=None
                        assert sigma is None and e['sigma'] is None or sigma is not None and abs(sigma-e['sigma'])<1e-9
                        vals=[t.x[i,0],t.f[i,0],t.close[k],t.f[k,3]];d=e['side']
                        damage=bool(sigma is not None and np.isfinite(vals).all() and d*(vals[0]-vals[2]) < -x['damage']*sigma and d*(vals[1]-vals[3])<0)
                        assert damage==e['damage']
                        counts['independent_arrival_damage']+=1
                    if e['event']=='FEE_CAP38':
                        def reserve(n):return round(e['limit']*n*s.lot*100)+Old.charge(s,e['limit'],n,True)+n*(round(s.order*100)+1)
                        top=min(e['lotcap'],int(min(e['room'],e['cash'])/max(1,round(e['limit']*s.lot*100))))
                        fit=next((n for n in range(top,0,-1) if reserve(n)<=min(e['room'],e['cash'])),0)
                        n=min(fit,e['capacity'])
                        assert n==e['base_lots']
                        raw=t.q[i,e['j'],3];ask=Old.up(raw+Old.half(raw));assert ask==e['ask']
                        cost=(Old.charge(s,ask,n,True)+Old.charge(s,ask,n,False))/100
                        ratio=cost/(ask*n*s.lot)
                        assert abs(ratio-e['fee_ratio'])<1e-8
                        expected=max(e['base_cap'],min(e['max_cap'],reserve(n+1))) if ratio>=e['hurdle'] else e['base_cap']
                        assert e['cap']==expected
                        counts['independent_fee_quantity']+=1
    V.Q.atomic(V.Q.HERE/'supplemental-verification.json',dict(status='PASS',counts=counts))


if __name__=='__main__':
    Old.main(int(sys.argv[1]) if len(sys.argv)>1 else 3)
    supplemental()

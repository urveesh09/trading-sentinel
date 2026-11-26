"""V3 exact-quantity fee overlay, preserving all older source and score lanes."""
from copy import deepcopy
from pathlib import Path
import math
import numpy as np
import round38b as B
from round38b import Q,Run

BASE_GUARD=B.guard
BASE_READ=Q.read
Q.LOCAL=Q.HERE/'_local/v3'
Run.LOCAL=Q.LOCAL


def read(path):
    if Path(path).resolve()==(Q.HERE/'ledger-index.json').resolve():
        path=Q.HERE/'ledger-index-v3.json'
    return BASE_READ(path)


def fee_cap(t,i,st,p,s,cap,x):
    if 'j' not in p:return cap
    plan=Q.E.entry_plan(t,i,deepcopy(p),s)
    if plan is None:return cap
    sp=Q.R.L4.spec_of(t);j=plan['j'];limit=plan['limit']
    ask=Q.R.L4.ask_of(float(t.q[i,j,3]))
    if not np.isfinite(ask) or ask<=0 or limit<ask:return cap
    bank=st['bank'];room=min(cap,Q.E.R.room(bank),Q.E.R.free(bank));cash=Q.E.R.free(bank)
    lotcap=1 if s['lot_cap']=='ONE' or s.get('initial_lots20')=='ONE' else 3 if s['lot_cap']=='THREE' else 100000
    n=Q.E.R.fit(sp,limit,room,cash,lotcap)
    capacity=min(int(t.q[i,j,4]*s.get('participation',.2))//sp.lot,int(min(Q.E.prior_capacity(t,i,j,s),100000)))
    n=min(n,capacity)
    if n<1:return cap
    cost=Q.R.L4.fee(sp,ask,n*sp.lot,True)+Q.R.L4.fee(sp,ask,n*sp.lot,False)
    ratio=cost/(ask*n*sp.lot)
    extra=Q.E.R.reserve(sp,limit,n+1)
    allowed=max(cap,min(Q.E.R.paise(x['cap']),extra)) if ratio>=x['fee_hurdle'] else cap
    Q.log(st,i,'FEE_CAP38',base_lots=int(n),fee_ratio=float(ratio),cap=int(allowed),base_cap=int(cap),j=int(j),
          ask=float(ask),limit=float(limit),raw_limit=float(p['limit']),room=int(room),cash=int(cash),capacity=int(capacity),
          lotcap=int(lotcap),hurdle=float(x['fee_hurdle']),max_cap=int(Q.E.R.paise(x['cap'])))
    return allowed


Q.fee_cap=fee_cap
Q.read=read


def guard():
    BASE_GUARD()
    z=BASE_READ(Q.HERE/'freeze-v3.json')
    for n,h in z['files'].items():assert Q.sha(Q.HERE/n)==h,n
    assert not Q.git('status','--porcelain','--',*(str(Q.HERE/n) for n in (*z['files'],'freeze-v3.json')))
    return z


Run.guard=guard

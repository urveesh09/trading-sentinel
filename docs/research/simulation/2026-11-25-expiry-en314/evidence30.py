"""Read-only packet/master feasibility and bounded quote-order mechanics; no invented fills."""
from dataclasses import dataclass,field
from pathlib import Path
import math,sys
import numpy as np
import round30 as V
import signals30 as S

@dataclass
class QuoteOrder:
    decision: float
    arrival: float
    limit: float
    lots: int
    lot_size: int
    side: str='BUY'
    filled: int=0
    terminal: bool=False
    fills: list=field(default_factory=list)
    def packet(self,q,consumed):
        if self.terminal or q['recv']<self.arrival:return 0
        if q['recv']>self.arrival+2:self.terminal=True;return 0
        if not 0<=q['recv']-q['exch']<=2:return 0
        lv=q['asks'] if self.side=='BUY' else q['bids'];left=(self.lots-self.filled)*self.lot_size
        avail=[]
        for j,(px,qty) in enumerate(lv):
            if not math.isfinite(px) or px<=0 or qty<=0:continue
            if self.side=='BUY' and px>self.limit:continue
            key=(q['id'],self.side,j);qty=max(0,int(qty)-consumed.get(key,0));avail.append((j,px,qty,key))
        n=min(left//self.lot_size,sum(z[2] for z in avail)//self.lot_size);shares=n*self.lot_size;cost=0
        for j,px,qty,key in avail:
            use=min(shares,qty);cost+=use*px;shares-=use;consumed[key]=consumed.get(key,0)+use
            if not shares:break
        if n:self.fills.append(dict(recv=q['recv'],exch=q['exch'],lots=n,average=cost/(n*self.lot_size)));self.filled+=n
        if self.filled==self.lots:self.terminal=True
        return n

def coverage():
    import run30 as Q
    lab=V.HERE.parent/'2026-11-18-expiry-en41';sys.path.insert(0,str(lab));import tr01 as T
    rows=[];binding={};native=None
    try:
        binding=T.verify()
        natives=V.V.Q27.natives()
        native=next(t for t in natives if t.und=='NIFTY' and t.day=='2026-11-17')
        m=native.minute_tape24
        ev,_=S.fixed(m,'LEVEL10_060')
        inst=T.instruments('2026-11-17');mapping={(float(a['strike']),1 if a['type']=='CE' else -1):a for a in inst
                if a.get('underlying')=='NIFTY' and a.get('expiry')=='2026-11-17' and a.get('type') in ('CE','PE')}
        caches=list((lab/'_local').glob('tr01-2026-11-17-*.npz'));assert len(caches)==1
        with np.load(caches[0],allow_pickle=False) as z:
            for i,d in ev.items():
                p=S.P.plan(m,i,d,'EN318','LEASE');pick=None if p is None else S.G.pick(m,i,p,'ORIGINAL',2500,30000)
                instrument=None if pick is None else mapping.get((float(m.strikes[pick['j']]),d))
                row=dict(day=m.day,decision_i=int(i),decision_seconds=float(m.minute[i])*60,status='NO_CONTRACT' if pick is None else 'NOT_RECORDED')
                if instrument:
                    prefix=str(instrument['token'])+'_'
                    if prefix+'recv' in z:
                        recv=T.ist_seconds(z[prefix+'recv']);exch=(z[prefix+'exch']+19800)%86400
                        at=row['decision_seconds'];j=int(np.searchsorted(recv,at,side='right')-1)
                        # Current decision reference requires a received fresh packet, not a future print.
                        good=j>=0 and 0<=at-exch[j]<=2 and np.isfinite(z[prefix+'ap'][j]).any()
                        row.update(status='REFERENCE_AVAILABLE' if good else 'NO_FRESH_DECISION_REFERENCE',token=int(instrument['token']))
                rows.append(row)
        cache_binding=dict(path=str(caches[0]),sha256=V.sha(caches[0]))
    except (FileNotFoundError,StopIteration,AssertionError) as e:
        rows.append(dict(status='UNAVAILABLE',reason=type(e).__name__+': '+str(e)[:180]));cache_binding={}
    # Only the received reference inventory is established here. No seconds candle is called a quote.
    # The current minute research book has no received order/cancel/management clock adapter.
    out=dict(status='PASS',export=binding,packet_cache=cache_binding,EN318=dict(observations=rows,
        eligible_references=sum(r['status']=='REFERENCE_AVAILABLE' for r in rows),
        financial_scope='UNAVAILABLE: no full received-packet LEASE management adapter; bounded entry policy and coverage only'),
        EN321=dict(required='Point-in-time lot/tick/fee/expiry master for all cohort dates',
            bound_archived_source='Minute source manifests use normalized lots; exported November17 master is outside the minute cohort',
            status='DATED_VERIFIED_UNAVAILABLE',normalized_scope='AVAILABLE'))
    Q.atomic(Q.HERE/'coverage30.json',out);print('COVERAGE30 references',out['EN318']['eligible_references'],'dated metadata UNAVAILABLE')

if __name__=='__main__':coverage()

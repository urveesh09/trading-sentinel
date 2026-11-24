"""Frozen candle-model stress panel. Does not claim order-queue/acknowledgement fidelity."""
from copy import copy
import hashlib,json,sys
import numpy as np
import round24 as V
import run24 as Q
import families24 as F
import data24 as D
import verify24 as VF
import engine24 as E
import signals24 as S

CASES={**{f'initial_delay_{s}s':dict(entry_delay=s,add_delay=0) for s in (1,5,15,30,60)},
       **{f'joint_delay_{s}s':dict(entry_delay=s) for s in (5,15,30,60)},
       'add_delay_15s':dict(entry_delay=0,add_delay=15),'exit_delay_15s':dict(sell_delay=15),
       'capacity_half':dict(participation_override=.1),'capacity_quarter':dict(participation_override=.05),
       'extra_spread_half':dict(spread=.5),'extra_spread_one':dict(spread=1.),'extra_spread_two':dict(spread=2.),
       'catastrophe_range':dict(scenario='catastrophe'),'execution_outage':dict(outage=True),
       'no_exit_observations':dict(no_exit=True)}

def scenario(t,c,name,kw):
    t=copy(t);kw=dict(kw);sc=kw.pop('scenario','adverse');t.spread_stress24=kw.pop('spread',0.)
    if kw.pop('outage',False):
        t.execution_q24=t.execution_q24.copy();t.execution_q24[np.arange(t.n)%60<10]=np.nan
    if kw.pop('no_exit',False):
        # Quotes are visible but sale capacity disappears. Keep buys possible: inject side-specific failure.
        import inventory24
        real=inventory24.execute
        def exe(tt,i,j,side,*a,**k):return (0,None) if side=='SELL' else real(tt,i,j,side,*a,**k)
        inventory24.execute=exe
        try:return Q.day(t,c,sc,**kw),t
        finally:inventory24.execute=real
    return Q.day(t,c,sc,**kw),t

def main():
    Q.verify_freeze();assert (Q.HERE/'ledger-index24.json').exists()
    idx={};checks=[];native=D.load_native('NIFTY','2026-11-17')
    targets=[(native,c) for c in F.registry() if c.kind=='CELL' and c.family!=259]
    central=next(c for c in F.registry() if c.id==F.find(247,F.CENTRAL[247]))
    targets += [(D.load_native(u,d,allow_reserved=True),central) for u,d in [('SENSEX','2026-11-19'),('NIFTY','2026-11-23')]]
    folder=Q.HERE/'_local/stress24';folder.mkdir(exist_ok=True)
    for t,c in targets:
        for name,kw in CASES.items():
            a,tt=scenario(t,c,name,kw);VF.finance(tt,a);VF.local_rules(tt,a,c)
            key=c.id+'|'+t.und+'|'+t.day+'|'+name;fn=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz'
            Q.atomic(folder/fn,Q.clean(a));idx[key]=dict(file=fn,sha256=Q.sha(folder/fn),settings=kw)
            checks.append(dict(key=key,net=a['net'],unresolved=a['unresolved'],budget=a['bank']['budget'],max_committed=a['bank']['max_committed']))
        # Crash roundtrip on the same immutable signal map and actual simulated inventory.
        import engine24
        s=F.settings(c);pm=dict(S.planmap(t,c));cut=int(np.searchsorted(t.minute,840))
        with Q.native_scope(t):
            full=E.run(t,s,F.signature(c),c.id,entry_delay=2,sell_delay=2,planmap=dict(pm))
            first=E.run(t,s,F.signature(c),c.id,entry_delay=2,sell_delay=2,planmap=dict(pm),stop_at=cut)
            resumed=E.run(t,s,F.signature(c),c.id,entry_delay=2,sell_delay=2,planmap=dict(pm),state=E.decode(E.encode(first['state'])))
        assert E.encode(full)==E.encode(resumed),(c.id,t.day)
        if c.kind=='CELL':print('stress complete',c.id,t.und,t.day,flush=True)
    Q.atomic(Q.HERE/'stress-index24.json',idx)
    Q.atomic(Q.HERE/'stress24.json',dict(status='PASS',cases=checks,ledgers=len(idx),restart_cases=len(targets),
          unavailable=['Depth/passive fills and exchange acknowledgement/late-fill races require event/order evidence;not established by candles.'],
          limits='No-exit scenario intentionally unresolved and valued at maximum remaining premium loss,not a sale.'))

if __name__=='__main__':main()

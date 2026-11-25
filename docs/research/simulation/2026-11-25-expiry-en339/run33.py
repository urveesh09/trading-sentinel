"""Five post-learning families; finite scopes around immutable round32 engine."""
from collections import Counter
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import hashlib,sys,time,subprocess
import numpy as np

HERE=Path(__file__).resolve().parent
P32=HERE.parent/'2026-11-25-expiry-en329'
sys.dont_write_bytecode=True;sys.path.insert(0,str(P32))
import run32 as Q
import hooks32 as H
import verify24 as V24
import verify29 as V29
F,S,V=Q.F,Q.S,Q.V
BASE_SETTINGS,BASE_NATIVE,BASE_ENGINE=F.settings,F.native_settings,Q.engine_run
CACHE=HERE/'_local/score33'
FILES=['PLAN33.md','run33.py','test33.py','verify33.py','stress33.py','report33.py']


def registry():
    grids={339:[dict(window=W,decay=d) for W in (10,30) for d in ('ZERO','MIN_NEGATIVE')],
           340:[dict(component=a,persistence_seconds=p) for a in ('STALL_ONLY','HOLD_ONLY') for p in (15,60)],
           341:[dict(arrival_seconds=a) for a in (1,3,10)],
           342:[dict(window_seconds=W,economics=e) for W in (30,60) for e in ('OFF','ON')],
           343:[dict(initial_cap=cap,paid_add=a) for cap in (1250,2500) for a in ('OFF','ON')]}
    return {f'EN{f}:{i:04}':F.Config(f'EN{f}:{i:04}',f,x) for f,xs in grids.items() for i,x in enumerate(xs,1)}


OWN=registry()
REG=dict(OWN,**{k:Q.REG[k] for k in ('REF32:EN319:0007','CTL32:333:C10','EN333:0001',
                                   'EN335:0003','EN331:0001','EN331:0003')})


def mapped(c):
    f,x=c.family,c.x
    if c.id not in OWN:return c
    if f==339:return F.Config(c.id,333,dict(model='LINEAR30',cost_hurdle=1.5))
    if f==340:return F.Config(c.id,335,dict(cadence_seconds=15,persistence_seconds=x['persistence_seconds']),x['component'])
    if f==341:return F.Config(c.id,329,dict(arrival_seconds=x['arrival_seconds'],poll_seconds=1))
    if f==342:return F.Config(c.id,331,dict(window_seconds=x['window_seconds'],standardized_move=1.5))
    if f==343:return F.Config(c.id,0,{},'EN319:0007','REFERENCE')
    raise KeyError(c.id)


def settings(c):
    if c.id not in OWN:return BASE_SETTINGS(c)
    s=BASE_SETTINGS(mapped(c))
    if c.family==341:s['initial_lots20']='ONE'
    if c.family==343:
        s['initial_cap']=c.x['initial_cap']
        if c.x['paid_add']=='OFF':s.pop('r25',None);s['r29'].pop('add29',None)
    return s


def native_settings(c):
    if c.id not in OWN:return BASE_NATIVE(c)
    s=settings(c);m=mapped(c);ad=bool(s.get('r25') or s.get('r29',{}).get('add29'))
    s.pop('r25',None);s.get('r29',{}).pop('add29',None)
    s['r32']=dict(s.get('r32',{}),family=m.family,x=dict(m.x),control=m.control,add=ad,native=True)
    s['study24']=dict(family=0,x=dict(poll=1))
    if m.family==331:s['campaign_limit24']=6
    return s


def response(t,i,j,W,decay):
    """Strictly prior fit endpoint,univariate through-origin slope and decay."""
    m=t.minute_tape24 if S.native(t) else t;k=Q.DATA.minute_index(t,i) if S.native(t) else i
    if k<W+1:return None
    px=m.q[k-W-1:k,j,3];xx=m.close[k-W-1:k]
    dp,dx=np.diff(px),np.diff(xx);good=np.isfinite(dp)&np.isfinite(dx)
    if good.sum()<int(np.ceil(.8*W)) or not np.isfinite([t.close[i],m.close[k-3]]).all():return None
    dp,dx=dp[good],dx[good];sd=float(np.std(dx,ddof=1))
    if sd<=1e-10 or float(dx@dx)<=0:return None
    beta=float(dx@dp/(dx@dx));drift=0. if decay=='ZERO' else min(0.,float(np.median(dp-beta*dx)))
    velocity=float(np.clip((t.close[i]-m.close[k-3])/3,-3*sd,3*sd))
    return 2*(beta*velocity+drift)


@contextmanager
def mechanism(c):
    old_response,old_entry=S.response,H.entry
    if c.id in OWN and c.family==339:
        S.response=lambda t,i,j,*a,**kw:response(t,i,j,c.x['window'],c.x['decay'])
    if c.id in OWN and c.family==342 and c.x['economics']=='ON':
        def entry(t,i,p,s,entry_plan):
            z=old_entry(t,i,p,s,entry_plan)
            if z is None:return None
            j=z['j'];pred=response(t,i,j,10,'MIN_NEGATIVE');raw=t.q[i,j,3];sp=V.L4.spec_of(t)
            if pred is None or not np.isfinite(raw):return None
            a,b=V.L4.ask_of(float(raw)),V.L4.bid_of(float(raw));q=sp.lot
            cost=(a-b)*q+V.L4.fee(sp,a,q,True)+V.L4.fee(sp,b,q,False)
            return z if pred*q>=1.5*cost else None
        H.entry=entry
    try:yield
    finally:S.response,H.entry=old_response,old_entry


def engine_run(t,c,s,*a,**kw):
    with mechanism(c):return BASE_ENGINE(t,mapped(c),s,*a,**kw)


def day(t,c,scenario='adverse',cash=30000,budget=None,**kw):
    s=native_settings(c) if S.native(t) else settings(c)
    return V.V.OLD.P18.trim(engine_run(t,c,s,scenario,cash,budget,**kw))


def score_one(book,c,controller='PRIMARY'):
    old=Q.engine_run,F.settings,F.native_settings
    Q.engine_run=engine_run;F.settings=settings;F.native_settings=native_settings
    try:return Q.score_one(book,c,controller)
    finally:Q.engine_run,F.settings,F.native_settings=old


def jobs(c):
    if c.family in (339,343) or c.id not in OWN and F.minute_supported(c):
        for u,b in Q.minute_books().items():
            if u in ('NIFTY','SENSEX'):yield 'MINUTE',u,b
    for u in ('NIFTY','NIFTY_PARTIAL','SENSEX'):
        yield 'SECOND',u,[Q.DATA.load(a,d) for a,d in sorted(Q.native_keys(u),key=lambda v:v[1])]


def counts():
    assert not (HERE/'freeze33.json').exists();rows={}
    for c in REG.values():
        for lane,u,b in jobs(c):
            n=Counter()
            for t in b:
                s=native_settings(c) if S.native(t) else settings(c);pm=S.planmap(t,mapped(c),s)
                d=day(t,c);n['plans']+=len(pm);n['campaigns']+=len(d['groups']);n['orders']+=len(d['bank']['events'])
            rows[c.id+'|'+lane+'|'+u]=dict(n)
        print('counted',c.id,flush=True)
    V.atomic(HERE/'phase0-33.json',dict(status='PASS',financial_results_inspected=False,rows=rows,
        source={f:V.sha(HERE/f) for f in FILES}))


def prepare():
    Q.verify_freeze();assert not (HERE/'freeze33.json').exists()
    for n in ('phase0-33.json','test33.json'):assert V.read(HERE/n)['status']=='PASS'
    assert V.read(HERE/'phase0-33.json')['source']=={f:V.sha(HERE/f) for f in FILES},'Rerun final counts on exact source'
    V.atomic(HERE/'freeze33.json',V.clean(dict(source={f:V.sha(HERE/f) for f in FILES},
        receipts={n:V.sha(HERE/n) for n in ('phase0-33.json','test33.json')},parent=V.sha(P32/'freeze32.json'),
        prior_result=V.sha(P32/'summary32.json'),settings={k:settings(c) for k,c in REG.items()},
        native_settings={k:native_settings(c) for k,c in REG.items()},prior_head=V.git('rev-parse','HEAD'),
        exposure='All history exposed,19 new cells registered after round32 results;no33 financial result read.')))


def verify_freeze():
    Q.verify_freeze();z=V.read(HERE/'freeze33.json')
    for n,h in dict(z['source'],**z['receipts']).items():assert V.sha(HERE/n)==h,n
    assert z['settings']==V.clean({k:settings(c) for k,c in REG.items()})
    assert z['native_settings']==V.clean({k:native_settings(c) for k,c in REG.items()})


def score():
    verify_freeze();assert not (HERE/'started33.json').exists();z=V.read(HERE/'freeze33.json')
    assert not V.git('status','--porcelain','--',*[str(HERE/n) for n in list(z['source'])+list(z['receipts'])+['freeze33.json']])
    V.atomic(HERE/'started33.json',dict(head=V.git('rev-parse','HEAD'),utc=time.time()));CACHE.mkdir(exist_ok=False);ix={}
    for c in REG.values():
        for lane,u,b in jobs(c):
            for ctl in ('PRIMARY','LEGACY') if c.family==343 or c.id=='REF32:EN319:0007' else ('PRIMARY',):
                key='|'.join((c.id,lane,u,ctl));name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz'
                V.atomic(CACHE/name,V.clean(score_one(b,c,ctl)));ix[key]=dict(file=name,sha256=V.sha(CACHE/name))
        V.atomic(HERE/'_local/checkpoint33.json',ix);print('scored',c.id,flush=True)
    verify_freeze();V.atomic(HERE/'ledger-index33.json',ix);V.atomic(HERE/'completed33.json',dict(status='PASS',ledgers=len(ix)))


if __name__=='__main__':{'counts':counts,'prepare':prepare,'score':score}[sys.argv[1]]()

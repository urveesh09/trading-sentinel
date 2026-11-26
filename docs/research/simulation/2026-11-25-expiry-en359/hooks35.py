"""Default-off,coherent research management;no quote or fill invention."""
from contextlib import contextmanager
import math
import numpy as np
import round35 as R
P=R.P;H=P.E.H29;DATA=P.R.DATA
BASE={n:getattr(H,n) for n in ('tick','opened','policy_due','native_decide','after','add')}
PLAN=P.S.planmap


def cfg(st):return st['settings'].get('r35') or {}
def enabled(t,st):return bool(cfg(st)) and getattr(t,'native32',False) and cfg(st)['clock']=='ELAPSED'
def due(t,i,st):
    r=cfg(st);return (int(t.seconds24[i])-r['phase'])%r['period']==0
def openlots(g):return sum(p['open'] for p in g['positions'])


def fast(st,g):
    r=cfg(st);x=r.get('x',{});f=r.get('family');role=g.get('role34','P')
    if f==362:return x['fast']
    if f==364:
        if role=='A':return x.get('aux_fast')
        return dict(arm='PRICE_2X',giveback=0.)
    if f==365:
        return dict(arm='PRICE_2X',giveback=0.) if x['subject']=='S15' else dict(arm=.5,giveback=0.) if x['subject']=='MG_NET' else None
    return None


def clock(t,g):
    if 'clock35' not in g:
        initial=int(t.seconds24[g['anchor']['entry_i']])
        g['clock35']=dict(macro=math.ceil((initial-1)/60)*60+1,fast=math.ceil(initial/15)*15,macro_due=False)
        g['profit35']=dict(armed=None,peak_bid=g['anchor']['entry'],peak_net=0.,win_since=None,last_win=None)
    return g['clock35']


def opened(t,i,st,g,o):
    BASE['opened'](t,i,st,g,o)
    r=cfg(st)
    if not r:return
    if enabled(t,st):clock(t,g)
    if r['x'].get('deadline'):
        x=r['x']['deadline'];source=float(t.minute[o['decided']]);fill=P.E.C24.open_minute(t,i)
        g['deadline35']=dict(at=(source if x['anchor']=='SOURCE' else fill)+x['H'],source=source,fill=fill,**x)


def tick(t,i,st):
    BASE['tick'](t,i,st)
    if enabled(t,st):
        for g in st['groups']:clock(t,g)['macro_due']=False


def policy_due(t,i,st,pm):
    if not enabled(t,st):return BASE['policy_due'](t,i,st,pm)
    if i in pm:return True  # Source acquisition remains independent of management sampling.
    if not due(t,i,st):return False
    now=float(t.seconds24[i])
    for g in st['groups']:
        if g['closed_i'] is not None:continue
        c=clock(t,g)
        if now>=914*60 or now>=c['macro'] or fast(st,g) and now>=c['fast']:return True
        if g.get('deadline35') and float(t.minute[i])>=g['deadline35']['at']:return True
    return False


def native_decide(t,i,st,g,bids,default):
    if not enabled(t,st):
        if cfg(st) and getattr(t,'native32',False) and (DATA.macro(t,i) or t.minute[i]>=914):
            st['trace'].append(dict(i=i,event='NATIVE_ABS_REVIEW35',gid=g['id']))
        return BASE['native_decide'](t,i,st,g,bids,default)
    c=clock(t,g)
    if c.get('native_review_i')==i:return None,openlots(g)
    c['macro_due']=False
    if not due(t,i,st):return None,openlots(g)
    now=float(t.seconds24[i])
    if now>=c['macro'] or now>=914*60:
        c['macro_due']=True;c['native_review_i']=i;c['macro']=(math.floor((now-1)/60)+1)*60+1
        st['trace'].append(dict(i=i,event='NATIVE_REVIEW35',gid=g['id']))
        return default(t,i,st,g,bids)
    return None,openlots(g)


@contextmanager
def logical_macro(t,i,value):
    old=DATA.macro
    DATA.macro=lambda a,k:bool(value) if a is t and k==i else old(a,k)
    try:yield
    finally:DATA.macro=old


def profit_review(t,i,st,g,bids,why,qty,x):
    c=clock(t,g);now=float(t.seconds24[i])
    if now<c['fast']:return why,qty
    c['fast']=(math.floor(now/15)+1)*15
    st['trace'].append(dict(i=i,event='FAST_REVIEW35',gid=g['id']))
    if why is not None or g['sell'] is not None:return why,qty
    if any(p['j'] not in bids for p in g['positions'] if p['open']):return why,qty
    a=g['anchor'];b=bids.get(a['j'])
    if b is None:return why,qty
    z=g['profit35'];net=P.E.I.net(P.R.V.L4.spec_of(t),g,bids)
    z['peak_bid']=max(z['peak_bid'],b);z['peak_net']=max(z['peak_net'],net)
    arm=z['peak_bid']>=2*a['entry'] if x['arm']=='PRICE_2X' else net>=x['arm']*g['R']
    if z['armed'] is None and arm:z['armed']=now
    if z['armed'] is None or now<=z['armed']:return why,qty
    k=P.R.S32.at(t,i,240)
    stalled=k is not None and np.isfinite([t.close[k],t.close[i]]).all() and g['d']*(t.close[i]-t.close[k])<=0
    debt=not x['giveback'] or net<=z['peak_net']*(1-x['giveback'])
    if H.OLD.persistence(z,'win',now,stalled and debt and net>0,15,16):return 'BANK_ALL29',openlots(g)
    return why,qty


def after(t,i,st,g,bids,why,qty):
    r=cfg(st)
    if not r:return BASE['after'](t,i,st,g,bids,why,qty)
    if getattr(t,'native32',False):
        if r['clock']=='ABSOLUTE':
            if fast(st,g) is not None and int(t.seconds24[i])%15==0:
                st['trace'].append(dict(i=i,event='FAST_ABS_REVIEW35',gid=g['id']))
            return BASE['after'](t,i,st,g,bids,why,qty)
        if not due(t,i,st):return why,qty
        fp=fast(st,g)
        if fp is not None:why,qty=profit_review(t,i,st,g,bids,why,qty,fp)
        else:
            with logical_macro(t,i,clock(t,g)['macro_due']):why,qty=BASE['after'](t,i,st,g,bids,why,qty)
    else:why,qty=BASE['after'](t,i,st,g,bids,why,qty)
    d=g.get('deadline35')
    if why is None and g['sell'] is None and d and float(t.minute[i])+1e-9>=d['at']:
        return 'DEADLINE_'+d['anchor']+'35',openlots(g)
    return why,qty


def add(t,i,st,submit):
    if not enabled(t,st):return BASE['add'](t,i,st,submit)
    if not due(t,i,st) or not any(g['closed_i'] is None and g.get('role34','P')=='P' and clock(t,g)['macro_due'] for g in st['groups']):return
    if st.get('add_macro35')==i:return
    st['add_macro35']=i
    with logical_macro(t,i,True):return BASE['add'](t,i,st,submit)


def planmap(t,c,s,cap=2500):
    raw=PLAN(t,c,s,cap);r=s.get('r35') or {};x=r.get('x',{})
    if not x.get('calibration'):return raw
    import labels35 as L
    fit=L.learned(t.und,t.day,x['calibration']);weight=fit['value']
    if weight is None:return {}
    if weight==1:return raw
    return {i:p for i,p in raw.items() if p.get('edge34') is not None and weight*p['edge34']['ratio']>=1.5}


@contextmanager
def install():
    old={n:getattr(H,n) for n in BASE};oldplan=P.S.planmap
    for name in BASE:setattr(H,name,globals()[name])
    P.S.planmap=planmap
    try:yield
    finally:
        for name,value in old.items():setattr(H,name,value)
        P.S.planmap=oldplan

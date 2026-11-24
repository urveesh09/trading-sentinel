"""Research hook layer; delegate exactly to ancestors when r27 is absent."""
from copy import deepcopy
import math
import numpy as np
import round27 as V
import signals27 as S
import hooks25 as OLD
import risk17 as R
import inventory24 as I
L4=V.L4;C=V.C
QUOTE=OLD.QUOTE
def cfg(s):return s.get('r27',{})
def entry_plan(t,i,z,settings):
    z=OLD.entry_plan(t,i,z,settings);r=cfg(settings)
    if r and r['family']==279 and r['control']=='COMMON_RESERVE':z['lots_limit25']=z.get('original_limit17',z['limit'])
    return z
def initial_lots(t,i,st,plan,settings,g,n0,limit,lotcap,room):
    n0=OLD.initial_lots(t,i,st,plan,settings,g,n0,limit,lotcap,room);r=cfg(settings)
    if settings.get('one_lot27') and g is None:n0=min(1,n0)
    if r and r['family']==293 and r['x']['sizing']=='FRICTION_SHRINK':
        sp=L4.spec_of(t);bid=V.R24.V.P18.D.bid(t,i,plan['j']);ask=L4.ask_of(float(t.q[i,plan['j'],3]))
        if bid is None:return 0
        for q in range(n0,0,-1):
            cost=(ask-bid)*q*sp.lot+L4.fee(sp,ask,q*sp.lot,True)+L4.fee(sp,bid,q*sp.lot,False)
            frac=cost/(ask*q*sp.lot)
            allowed=min(room,R.paise(r['x']['initial_reservation_cap'])*min(1,.05/frac)) if frac>0 else 0
            if R.reserve(sp,limit,q)<=allowed:return q
        return 0
    return n0
quote_resize=OLD.quote_resize
rejected=OLD.rejected
urgent=OLD.urgent
before=OLD.before
add=OLD.add
filled_add=OLD.filled_add

def opened(t,i,st,g,order):
    OLD.opened(t,i,st,g,order)
    if cfg(g['settings']):
        m=S.minute(t);k=S.idx(t,i);sx,_=V.G.sig(m)
        g['r27_open']=dict(x=float(t.close[i]),sigma=float(sx[k]) if k>=0 and np.isfinite(sx[k]) else None,checked=False,taken=False)

def after(t,i,st,g,bids,why,qty):
    why,qty=OLD.after(t,i,st,g,bids,why,qty);r=cfg(g['settings'])
    if not r:return why,qty
    p=g['anchor'];opened=sum(p['open'] for p in g['positions']);x=r['x'];now=float(t.minute[i]);age=now-g['entry_minute'];z=g['r27_open']
    if r['family']==290 and why is None and not z['checked'] and age>=x['checkpoint_minutes']:
        # Missing quotes do not consume the checkpoint; hard protection keeps running.
        if p['j'] not in bids:return why,qty
        z['checked']=True
        if p['peak']/p['entry']-1>=g['r'].lock_arm:return why,qty
        n=I.net(L4.spec_of(t),g,bids);progress=z['sigma'] is not None and g['d']*(float(t.close[i])-z['x'])>=x['index_progress_sigma']*z['sigma']
        hit=True if r['control']=='TIME_ONLY' else n<=0 if r['control']=='OPTION_ONLY' else progress and n<=0
        if hit:return 'NONRESPONSE27',opened
    if r['family']==291:
        if age>=x['lease_cap_minutes'] and why is None:return 'LEASE_CAP27',opened
        if why not in (None,'TARGET','TARGET21'):return why,qty
        if x['profit_policy']!='NATIVE' and not z['taken'] and bids.get(p['j'],0)>=2*p['entry']:
            z['taken']=True
            if x['profit_policy']=='SELL_ALL_AT_2X':return 'DOUBLE_ALL27',opened
            n=opened//2
            if n:return 'DOUBLE_HALF27',n
    return why,qty

def stream(plan,g=None):return g.get('stream22','P') if g else plan.get('stream22','P')
def spent(st,sp,which):
    groups={g['id']:g.get('stream22','P') for g in st['groups']}
    total=0
    for e in st['bank']['events']:
        if e['side']=='BUY' and groups.get(e['gid'],'P')==which:total+=R.reserve(sp,e['price'],e['lots'])
    for o in st['pending']:
        if stream(o['plan'])==which:total+=o['reservation']
    return total
def quota_cap(t,i,st,plan,cap,g):
    r=cfg(st['settings'])
    if not r or r['family']!=292 or r['control']=='NO_QUOTA':return cap
    if t.minute[i]>=870:return cap
    which=stream(plan,g);quota=r['x']['trend_quota'] if which=='N' else 10000-r['x']['trend_quota']
    return min(cap,max(0,R.paise(quota)-spent(st,L4.spec_of(t),which)))
def admissible(t,i,st,raw):
    r=cfg(st['settings'])
    if not r or r['family']!=292:return True
    which=stream(raw)
    return sum(v==which for v in st.get('intents27',{}).values())<2
def submitted(t,i,st,o):
    if cfg(st['settings']).get('family')==292 and not o['add']:st.setdefault('intents27',{})[o['gid']]=stream(o['plan'])

"""Causal family decisions/management; no writes to predecessor modules."""
from dataclasses import replace
import math
import numpy as np
import round12
import policies11 as OLD, families11, families10, families9, signals9
from families12 import anchor,config_rule
from engine11 import L4,lab10

def mapped_gate(t,end,calls,puts):
    m={'AGREE':'REQUIRE_AGREEMENT','VETO':'VETO_STRONG_OPPOSITION','NONE':'NONE'}
    return OLD.gate(t,end,m[calls],m[puts])

def innovation(t,w,exclude=None):
    key=(w,exclude)
    if key in t.innovation12:return t.innovation12[key]
    a=np.full(t.n,np.nan);k=int(np.searchsorted(t.minute,765))
    if k>=t.n or not np.isfinite(t.close[k]):return a
    sp=L4.spec_of(t);K=round(float(t.close[k])/sp.step)*sp.step
    lookup={(float(v),int(d)):j for j,(v,d) in enumerate(zip(t.strikes,t.kinds))}
    keys=[(K+off*sp.step,d,1/(1+abs(off))) for off in range(-4,5) for d in (1,-1)]
    if any((v,d) not in lookup for v,d,_ in keys):
        t.innovation12[key]=a;return a
    js=[lookup[v,d] for v,d,wt in keys if lookup[v,d]!=exclude]
    wt=np.array([wt for v,d,wt in keys if lookup[v,d]!=exclude])
    sign=np.array([-d for v,d,wt in keys if lookup[v,d]!=exclude])
    for i in range(max(k,w),t.n):
        lo=t.oi8[i-w,js];hi=t.oi8[i,js]
        if np.isfinite(lo).all() and np.isfinite(hi).all():
            delta=hi-lo;a[i]=float(np.dot(wt*sign,delta)/max(float(np.dot(wt,abs(delta))),1.))
    t.innovation12[key]=a;return a

def signal(t,c):
    key=(c.family,c.base,str(sorted(c.settings.items())))
    if key in t.signals12:return t.signals12[key]
    f,x=c.family,c.settings
    if f=='REF':
        return OLD.decision  # references go directly through predecessor engine
    if f=='EN136':arr=mapped_gate(t,870,x['calls'],x['puts'])
    elif f=='EN139':
        e=families10.e03w(t,870).copy();q=t.q9['REF'];S=t.S9[families9.skey(signals9.REF_REP)]
        J=innovation(t,x['innovation_minutes']);mode=x.get('innovation_control','')
        if mode=='LAGGED':J=np.r_[np.nan,J[:-1]]
        for i in np.flatnonzero(e):
            d=int(e[i]);scope=x['scope'];agreement=(d>0 or scope=='BOTH')
            if d<0 and scope=='CALLS_ONLY':continue
            if mode=='PRICE_ONLY':continue
            level=(np.isfinite(S[i]) and np.isfinite(q) and (d*S[i]>q if agreement else d*S[i]>=-q))
            jval=J[i]
            if mode=='RANDOM':jval=1. if OLD.coin('OI12',t.day,int(i))<.5 else -1.
            if mode=='LEAVE_TRADE_STRIKE':
                r=config_rule(c);pk=L4.choose4(L4.spec_of(t),t,int(i),d,r,2500.,30000.)
                jval=innovation(t,x['innovation_minutes'],pk[0])[i] if pk else math.nan
            good=(np.isfinite(jval) and (d*jval>0 if agreement else d*jval>=0))
            if mode=='LEVEL_ONLY':good=level
            elif x['condition']=='LEVEL_AND_INCREMENT':good=good and level
            if not good:e[i]=0
        arr=e
    elif f=='EN145':
        arr=OLD.gate(t,870,'REQUIRE_AGREEMENT','VETO_STRONG_OPPOSITION').copy()
        e=families10.e03w(t,870);q=t.q9['REF'];S=t.S9[families9.skey(signals9.REF_REP)];mode=x.get('side_control','')
        for i in np.flatnonzero(e):
            d=int(e[i]);i=int(i)
            if d<0 and x['scope']=='ORIGINAL_CALLS':continue
            if not np.isfinite([q,S[i]]).all() or d*S[i]>=-x['opposition_q_multiple']*q:continue
            arr[i]=0
            if mode=='CASH':continue
            nd=d if mode in ('ORIGINAL','ORIGINAL_SAME_DELAY') else -d
            if mode=='RANDOM':nd=1 if OLD.coin('SIDE12',t.day,i)<.5 else -1
            delayed=x['action']=='OPPOSITE_FUTURE_CONFIRM_2MIN' or mode=='ORIGINAL_SAME_DELAY'
            j=i
            if delayed:
                j=next((j for j in range(i+1,min(t.n,i+3)) if np.isfinite([t.f[j,3],t.f[i,3],S[j]]).all()
                    and nd*(t.f[j,3]-t.f[i,3])>0 and nd*S[j]>q and t.minute[j]<870),-1)
            if j>=0 and t.minute[j]<870 and not arr[j]:arr[j]=nd
    else:
        ac=anchor(c.base);arr=(mapped_gate(t,870,'AGREE','VETO') if c.base=='T' else t.sig11[ac.base]).copy()
    t.signals12[key]=arr;return arr

def decision(t,i,c,s,budget,model=None,direct=None):
    if c.family=='REF':return OLD.decision(t,i,anchor(c.base),s,budget,model,direct)
    if c.family=='EN144':
        from learn12 import controller_action
        if 'day_action12' not in s['controller']:
            s['controller']['day_action12']=controller_action(c,model)
        action=s['controller']['day_action12']
        if action=='CASH':return None
        ac=anchor(action);choice=OLD.decision(t,i,ac,s,budget,model,direct)
        return choice
    d=int(direct[i]) if direct is not None else int(signal(t,c)[i])
    return (d,config_rule(c),{},c.base) if d else None

def pick(sp,t,i,d,r,room,cash,meta,notes):return OLD.pick(sp,t,i,d,r,room,cash,meta,notes)
def on_close(*a):return None

def recover_quantity(sp,p,bid,floor):
    # Proceeds must cover all original premium and all fees, plus reserved later sales.
    initial=p['entry']*p['lots']*sp.lot
    proceeds=sum(e['price']*e['lots']*sp.lot for e in p['events'] if e['side']=='SELL')
    for n in range(1,p['open']+1):
        net=proceeds+bid*n*sp.lot-initial-p['fees']-L4.fee(sp,bid,n*sp.lot,False)-(p['open']-n)*sp.order
        if net>=floor-1e-9:return n
    return p['open']

def state_features(t,i,p,sp,bid):
    R=p['reserve0'];d=p['direction'];A=p['dec_atr'];j=p['j']
    if i<3 or bid is None or not np.isfinite([t.f[i,3],t.f[i-3,3],A]).all() or A<=0:return None
    old=OLD.bid_at(t,i-3,j)
    if old is None:return None
    now=lab10.liq_net(sp,p,bid)
    return np.array([now/R,d*(t.f[i,3]-t.f[i-3,3])/A,(bid-old)*p['open']*sp.lot/R])

def manage(sp,t,i,p,r,bid,row,c=None,model=None):
    if c is None or c.family=='REF':return OLD.manage(sp,t,i,p,r,bid,row)
    if c.family=='EN138':
        rr=replace(r,target=10000.) if not p.get('runner') else replace(r,split=True,mode11='NET_RUNNER',p11=(.85,4))
        reason,qty=OLD.manage(sp,t,i,p,rr,bid,row)
        if reason is not None:return reason,qty
        if not p.get('runner') and bid is not None and bid>=p['entry']*(1+r.target):
            x=c.settings;qty=p['open'] if x.get('bank_all') else (p['open']-p['open']//2 if x.get('old_half') else recover_quantity(sp,p,bid,x['realized_floor_R']*p['reserve0']))
            return ('TARGET_BASE' if qty<p['open'] else 'TARGET'),qty
        return None,p['open']
    if c.family=='EN141':
        reason,qty=OLD.manage(sp,t,i,p,r,bid,row)
        if reason not in (None,'TIME'):return reason,qty
        if i-p['entry_i']>=8 and 'continue12' not in p:
            from learn12 import continuation
            p['continue12']=continuation(c,model,t,i,p,sp,bid)
            p['checkpoint12']=i;p['extended12']=bool(p['continue12'])
        age=8+(c.settings['continuation_minutes'] if p.get('continue12') else 0)
        ctl=c.settings.get('learn_control','')
        if ctl=='HOLD12':age=12
        if i-p['entry_i']>=age:return 'CLOCK12',p['open']
        return None,p['open']
    return OLD.manage(sp,t,i,p,r,bid,row)

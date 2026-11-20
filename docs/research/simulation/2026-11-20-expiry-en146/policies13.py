"""Causal state-dependent contract/management decisions, no outcome selection."""
from dataclasses import replace
import math
import numpy as np
import round13
import families13 as F,policies12 as P12,policies11 as P11,lab9,lab10
from data8 import L7
L4=L7.L4

def signal(t,c):return t.base13[c.base]

def retry(t,i,d,c,s):
    mode=c.settings.get('retry_control',c.settings.get('retry','NATIVE'))
    if not s['closed'] or mode=='NATIVE':return True
    p=s['closed'][-1]
    if mode=='FIRST_ONLY':return False
    if mode=='DENY_AFTER_PROFIT':return p['net']<=0
    last=next((e['reason'] for e in reversed(p['events']) if e['side']=='SELL'),'')
    if mode=='STOP_RECLAIM' and last in ('STOP','STRUCTURE') and d==p['direction']:
        sig=p['decision_i'];noise=p.get('noise13',math.nan)
        return bool(np.isfinite([t.f[i,3],t.f[sig,3],noise]).all() and noise>0 and d*(t.f[i,3]-t.f[sig,3])>=.5*noise)
    return True

def decision(t,i,c,s,budget,model=None,direct=None):
    d=int(direct[i] if direct is not None else signal(t,c)[i])
    if not d or not retry(t,i,d,c,s):return None
    return d,F.rule(c),{},c.base

def scale_move(t,i,kind):
    if kind=='REALIZED_NOISE':
        value=t.noise13[i]*math.sqrt(max(0,930-t.minute[i]))
        return value if np.isfinite(value) and value>0 else math.nan
    F0=t.f[i,3]
    if not np.isfinite(F0):return math.nan
    keys={(float(k),int(d)):j for j,(k,d) in enumerate(zip(t.strikes,t.kinds))}
    pairs=[]
    for K in sorted(set(t.strikes),key=lambda K:(abs(K-F0),K)):
        a,b=keys.get((float(K),1)),keys.get((float(K),-1))
        if a is None or b is None:continue
        if np.isfinite([t.q[i,a,3],t.q[i,b,3]]).all() and min(t.q[i,a,3],t.q[i,b,3])>0:
            return float(t.q[i,a,3]+t.q[i,b,3])*math.sqrt(math.pi/2)
        # Do not substitute a farther pair after a missing nearest pair.
        return math.nan
    return math.nan

def pick(sp,t,i,d,r,room,cash,meta,notes,c):
    x=c.settings
    if c.family=='EN146':
        ctl=x.get('selector_control','')
        if ctl in ('LEGACY','ROOM_LEGACY','ONE','NEAREST'):
            rr=replace(r,chooser9='NEAREST' if ctl=='NEAREST' else '',admit9=False,max_lots=1 if ctl=='ONE' else r.max_lots)
            return P11.pick(sp,t,i,d,rr,room,cash,meta,notes)
        move=scale_move(t,i,x['move_scale']);forward=t.f[i,3]
        if not np.isfinite([move,forward]).all() or move<=0:
            notes.append(('NO_SCALE13',i));return None
        candidates=lab9.candidates(sp,t,i,d,r,room,cash);rank=[]
        for a in candidates:
            otm=d*(a['K']-forward)
            if otm<0:continue
            reserve=L4.reserve(sp,a['lim'],1)
            rank.append((abs(otm/move-x['target_z']),a['fric'],reserve,a['K'],a['j']))
        if not rank:return None
        j=min(rank)[-1];meta['contract_changed13']=True
        return lab9.size_for(sp,t,i,j,r,room,cash)
    result=P11.pick(sp,t,i,d,r,room,cash,meta,notes)
    if result is None:return None
    j,n,limit=result
    if c.family=='EN157' and x.get('size_control')!='NATIVE':
        if x.get('size_control')=='ONE':n=min(n,1)
        else:
            w=x['look'];a=t.q[max(0,i-w):i,j,4]
            if len(a)!=w or not np.isfinite(a).all():notes.append(('NO_VOLUME13',i));return None
            v=float(np.min(a) if x['stat']=='MIN' else np.median(a));cap=int(.2*v)//sp.lot
            n=min(n,cap)
            if n<1:return None
        meta['sizing13']=True
    if c.family=='EN158' and x.get('limit_control')!='NATIVE':
        ask=L4.ask_of(t.q[i,j,3]);cost=lab10.costs1(sp,t,i,j)/sp.lot
        limit=min(limit,L4.E.down(ask+x['extra_friction']*cost))
        if limit<ask:return None
        meta['limit13']=True
    return j,n,limit

def open_parent(t,i,p,c):
    z=p['decision_i'];j=p['j']
    p['noise13']=float(t.noise13[z]*math.sqrt(12))
    p['future_entry13']=float(t.f[i,0]);p['mid_entry13']=float(t.q[i,j,0])
    p['premium_noise13']=math.nan
    if z>=31:
        from data13 import sigma
        p['premium_noise13']=sigma(t.q[z-31:z,j,3],30)*math.sqrt(12)
    p['fit13']=response(t,z,j)
    p['counts13']={};p['mechanisms13']=[]

def response(t,i,j):
    key=('FIT',i,j)
    if key in t.cache13:return t.cache13[key]
    answer=None
    if i>=21:
        f=t.f[i-21:i,3];q=t.q[i-21:i,j,3]
        if np.isfinite(f).all() and np.isfinite(q).all():
            X=np.diff(f);y=np.diff(q);var=float(np.sum((X-X.mean())**2))
            if var>1e-9:
                b=float(np.sum((X-X.mean())*(y-y.mean()))/var);d=t.kinds[j]
                b=float(np.clip(b,0,1) if d>0 else np.clip(b,-1,0));a=float(y.mean()-b*X.mean())
                residual=y-a-b*X;mad=float(np.median(abs(residual-np.median(residual)))/.67449)
                answer=[a,b,max(.05,mad)]
    t.cache13[key]=answer;return answer

def whole_net(sp,p,bid):return lab10.liq_net(sp,p,bid)

def count(p,key,flag):
    p['counts13'][key]=(p['counts13'].get(key,0)+1) if flag else 0
    return p['counts13'][key]

def thesis(sp,t,i,p,bid,x):
    if bid is None:return False
    d=p['direction'];F0=p['future_entry13'];scale=p['noise13'];v=t.f[i,3]-F0
    if x.get('progress_control')=='PREMIUM':v=t.q[i,p['j'],3]-p['mid_entry13'];scale=p['premium_noise13'];d=1
    return bool(np.isfinite([v,scale]).all() and scale>0 and d*v>=x['progress_noise']*scale and whole_net(sp,p,bid)>=x['minimum_net_R']*p['reserve0'])

def transmission(sp,t,i,p,bid,x):
    if bid is None or i-p['entry_i']<3 or p['fit13'] is None:return False
    age=i-p['entry_i'];a,b,noise=p['fit13'];df=t.f[i,3]-p['future_entry13']
    residual=t.q[i,p['j'],3]-p['mid_entry13']-a*age-b*df
    if not np.isfinite([df,residual]).all():
        count(p,'transmission',False);return False
    control=x.get('transmission_control','');loss=whole_net(sp,p,bid)<0
    bad=residual<-x['residual_units']*noise*math.sqrt(age);favourable=p['direction']*df>0
    if control=='NATIVE':flag=False
    elif control=='LOSS':flag=loss
    elif control=='RESIDUAL':flag=bad
    elif control=='UNDERLYING':flag=not favourable
    elif control=='RANDOM':flag=loss and P11.coin('TRANSMISSION13',t.day,p['entry_i'],i)<.2
    else:flag=loss and favourable and bad
    return count(p,'transmission',flag)>=x['confirmation']

def stall(sp,t,i,p,bid,x):
    if bid is None or i<3:return False
    q=t.f[i-3:i+1,3];d=p['direction']
    if not np.isfinite(q).all():count(p,'stall',False);return False
    path=float(abs(np.diff(q)).sum());eff=d*(q[-1]-q[0])/path if path else 0.
    paid=whole_net(sp,p,bid)>=x['minimum_net_R']*p['reserve0']
    no_extreme=d*q[-1]<=max(d*q[-3:-1])
    ctl=x.get('stall_control','')
    if ctl=='NATIVE':flag=False
    elif ctl=='FIXED_PROFIT':return paid
    elif ctl=='EFFICIENCY':flag=eff<x['efficiency_floor'] and no_extreme
    else:flag=paid and eff<x['efficiency_floor'] and no_extreme
    return count(p,'stall',flag)>=2

def oi_exit(t,i,p,x):
    ctl=x.get('oi_control','')
    if ctl=='NATIVE':return False
    if ctl=='LEVEL':
        import families9,signals9
        S=t.S9[families9.skey(signals9.REF_REP)][i];return np.isfinite(S) and p['direction']*S<0
    w=x['innovation_window'];J=P12.innovation(t,w);value=J[i]*p['direction']
    valid=np.isfinite(value) and oi_changed(t,i,w)
    if not valid:count(p,'oi',False);return False
    if 'oi_arm13' not in p:
        if value>0:p['oi_arm13']=float(value)
        return False
    bad=value<0 if x['deterioration']=='REVERSAL' else value<.5*p['oi_arm13']
    if ctl=='RANDOM':bad=P11.coin('OIEXIT13',t.day,p['entry_i'],i)<.2
    fut=i>=3 and np.isfinite(t.f[i-3:i+1,3]).all() and p['direction']*(t.f[i,3]-t.f[i-3,3])<=0
    return count(p,'oi',bad)>=2 and (fut or ctl=='NO_FUTURE')

def oi_changed(t,i,w):
    key=('OI_CHANGED',w)
    if key not in t.cache13:
        out=np.zeros(t.n,bool);k=int(np.searchsorted(t.minute,765));sp=L4.spec_of(t)
        if k<t.n and np.isfinite(t.close[k]):
            K=round(t.close[k]/sp.step)*sp.step;look={(float(v),int(d)):j for j,(v,d) in enumerate(zip(t.strikes,t.kinds))}
            keys=[(float(K+o*sp.step),d) for o in range(-4,5) for d in (1,-1)]
            if all(a in look for a in keys):
                js=[look[a] for a in keys]
                for z in range(max(k,w),t.n):
                    a=t.oi8[z-w,js];b=t.oi8[z,js]
                    out[z]=np.isfinite(a).all() and np.isfinite(b).all() and abs(b-a).sum()>0
        t.cache13[key]=out
    return bool(t.cache13[key][i])

def manage(sp,t,i,p,r,bid,row,c,model=None):
    reason,qty=P11.manage(sp,t,i,p,r,bid,row)
    if reason is not None:return reason,qty
    if c.family=='REF' or c.settings.get('manage_control')=='NATIVE':return None,p['open']
    x=c.settings;f=c.family;why=None
    if f=='EN149' and thesis(sp,t,i,p,bid,x):why='THESIS13'
    elif f=='EN151' and oi_exit(t,i,p,x):why='OIEXIT13'
    elif f=='EN152' and transmission(sp,t,i,p,bid,x):why='TRANSMISSION13'
    elif f=='EN153' and stall(sp,t,i,p,bid,x):why='STALL13'
    elif f=='EN156' and bid is not None:
        value=(bid-p['entry'])/p['entry'] if x.get('net_control')=='PREMIUM' else whole_net(sp,p,bid)/p['reserve0']
        if value>=x['net_goal']:why='NETGOAL13'
    elif f in ('EN155','EN160'):
        if f=='EN155':mask=x['nonempty_components']
        else:mask={'THESIS':'100','TRANSMISSION':'010','STALL':'001','COMBINED':'111'}.get(x['profile'],'000')
        if mask[1]=='1' and transmission(sp,t,i,p,bid,dict(residual_units=2,confirmation=2)):why='TRANSMISSION13'
        elif mask[0]=='1' and thesis(sp,t,i,p,bid,dict(progress_noise=1.,minimum_net_R=.25)):why='THESIS13'
        elif mask[2]=='1' and stall(sp,t,i,p,bid,dict(minimum_net_R=.25,efficiency_floor=.25)):why='STALL13'
    if why:p['mechanisms13'].append(dict(i=i,reason=why));return why,p['open']
    return None,p['open']

"""Versioned policy dispatch, fixed parent bindings and bounded fresh retries."""
from dataclasses import replace
from copy import deepcopy
from functools import lru_cache
import math
import numpy as np
import round15 as V
import families15 as F
R=V.R14;L4=R.E.L4

@lru_cache(None)
def template(b):
    ids={'TAIL':'EN163:0008','CROSS':'EN166:0004','SHARED':'EN162:0006:SHARED'}
    return next(c for c in R.F.registry() if c.id==ids.get(b,'REF:'+b))

def base(c,t):return template(F.parent(c,t))
def ctl(c):return c.settings.get('control','')

@lru_cache(None)
def base_rule(b):return R.F.rule(template(b))

def rule(c,t):
    return base_rule(F.parent(c,t))

def base_signals(c,t):
    key=('BASE',F.parent(c,t))
    if key not in t.cache15:
        a=R.P.signal(t,base(c,t)).copy();a.flags.writeable=False;t.cache15[key]=a
    return t.cache15[key]

def retry_settings(c):
    if c.family=='EN175':return c.settings
    if c.family=='EN180' and c.settings['retry']:
        return dict(retry_deadline_bars=1,max_extra_cost_R=.05,retry_proof='JOINT')
    return None

def on_intent(t,i,c,s,order):
    meta=order['meta'];sp=L4.spec_of(t)
    meta.setdefault('inception15',dict(i=i,minute=float(t.minute[i]),F=float(t.f[i,3]),X=float(t.close[i]),bid=L4.bid_of(float(t.q[i,order['j'],3])),reserve=L4.reserve(sp,order['limit'],1),limit=order['limit']))

def on_reject(t,i,c,s,order):
    x=retry_settings(c)
    if not x or ctl(c)=='NO_RETRY' or order['meta'].get('retry15') or s['intents']>=2:return
    s['retry15']=dict(order=deepcopy(order),at=float(t.minute[i]-1),examined=False)

def retry_decision(t,i,c,s,budget):
    w=s.get('retry15');x=retry_settings(c)
    if not w or not x:return None
    old=w['order'];age=float(t.minute[i])-w['at']
    if age>x['retry_deadline_bars'] or t.minute[i]>=900 or s['intents']>=2:
        s['retry15']=None;return None
    if age<1:return None
    meta=old['meta'];a=meta['inception15'];j=old['j'];d=old['d'];sigma=t.sigma15[i]
    if not np.isfinite([sigma,t.close[i],t.f[i,3],t.q[i,j,3]]).all() or sigma<=0:return None
    structural=d*(t.close[i]-a['X'])>=-sigma and d*(t.f[i,3]-a['F'])>=-sigma
    if not structural or (x['retry_proof']=='JOINT' and L4.bid_of(t.q[i,j,3])<a['bid']):
        if ctl(c)!='NO_PROOF':return None
    rr=R.E.restored_rule(old['rule']);m=deepcopy(meta);m.update(retry15=True,forced_j14=j,bypass_cooldown11=True,extra_limit15=a['limit']+x['max_extra_cost_R']*a['reserve']/(L4.spec_of(t).lot*(1+L4.spec_of(t).buy_rate)))
    s['retry15']=None
    return d,replace(rr,max_lots=1),m,'RETRY15'

def decision(t,i,c,s,budget,model=None,direct=None):
    if retry_settings(c) and s.get('retry15'):
        z=retry_decision(t,i,c,s,budget)
        if z is not None:return z
        if s.get('retry15'):return None
    import signals15 as S
    b=base(c,t);r=rule(c,t);m={};tag=F.parent(c,t)
    if c.family in ('EN173','EN174'):
        a,meta=S.entries(t,c);d=int(a[i]);m.update(meta.get(i,{}))
    else:
        a=base_signals(c,t);d=int(direct[i] if direct is not None else a[i])
        if b.family=='EN166':m.update(R.P.crossing(t,b)[1].get(i,{}))
    if F.parent(c,t)=='SHARED':
        early=t.minute[i]<870;banker=c.settings.get('early_banker','S') if c.family=='EN176' else 'S'
        if early:
            d=int(t.base14[banker][i]);r=base_rule(banker);m['sleeve15']='EARLY'
            if c.family=='EN176' and ctl(c)=='LATE_ONLY':return None
            one=(c.family=='EN176' and c.settings['early_size']=='ONE') or (c.family=='EN180' and c.settings['contract_or_allocation'])
            if one:r=replace(r,max_lots=1)
        else:
            r=replace(R.F.native(),max_lots=1);m['sleeve15']='LATE'
            if c.family=='EN176':
                if ctl(c)=='EARLY_ONLY':return None
                if c.settings['late_permission']=='DAY_NONNEGATIVE' and sum(p['net'] for p in s['closed'])<0:return None
        tag=banker if early else 'N_LATE'
    if not d:return None
    if c.family=='EN180' and c.settings['contract_or_allocation'] and t.und!='NIFTY':m['rank15']=True
    return d,r,m,tag

def entry_room(t,i,c,s,room,budget,meta):return room

def pick(sp,t,i,d,r,room,cash,meta,notes,c):
    import signals15 as S
    if (c.family=='EN174' and ctl(c)!='ORIGINAL') or meta.get('rank15'):
        setting=c.settings if c.family=='EN174' else dict(shock_noise=4,objective='NET_PER_RESERVE',max_otm_steps=2)
        j=S.rank(t,i,d,setting,room,cash,r,ctl(c),c.settings.get('seed',20261123))
        if j is None:return None
        meta['forced_j14']=j;meta['rank15']=True
    if 'forced_j14' in meta:
        j=meta['forced_j14'];v=t.q[i,j,3]
        if not np.isfinite(v) or v<=0:return None
        limit=L4.E.down(L4.ask_of(float(v))*(1+r.chase));limit=min(limit,meta.get('extra_limit15',math.inf))
        if limit<L4.ask_of(float(v)) or L4.reserve(sp,limit,1)>min(room,cash)+.005:return None
        pick=(j,1,limit)
    else:pick=R.P.pick(sp,t,i,d,r,room,cash,meta,notes,base(c,t))
    if pick is None:return None
    if F.parent(c,t)=='SHARED' and t.minute[i]>=870:
        j=pick[0];p=t.q[i-2:i+1,j,3]
        if len(p)!=3 or not np.isfinite(p).all() or not np.isfinite(t.f[i-2:i+1,3]).all() or L4.bid_of(p[-1])<=L4.bid_of(p[0]) or d*(t.f[i,3]-t.f[i-2,3])<=0:return None
    return pick

def open_parent(t,i,p,c):
    R.P.open_parent(t,i,p,base(c,t));p.update(mechanisms15=[],net_history15=[],peak_net15=-p['reserve'])
    p['parent15']=F.parent(c,t)
    if p.get('meta14',{}).get('retry15'):p['mechanisms15'].append(dict(i=i,kind='RETRY_FILLED'))
    if p.get('meta14',{}).get('rank15'):p['mechanisms15'].append(dict(i=i,kind='CONTRACT_RANK'))

def after_sell(t,i,p,s,c,order,n,px):R.P.after_sell(t,i,p,s,base(c,t),order,n,px)
def after_close(t,i,p,s,c):pass
def manage(sp,t,i,p,r,bid,row,c,model=None):return __import__('manage15').manage(sp,t,i,p,r,bid,row,c)

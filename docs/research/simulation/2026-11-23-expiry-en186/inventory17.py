"""Actual per-tranche inventory and one shared paise cash/capacity ledger."""
from copy import deepcopy
from dataclasses import asdict
import math
import numpy as np
from round17 import A,L4,X
import risk17 as R
import data17 as D

def positions(state):return [p for g in state['groups'] for p in g['positions']]

def make(t,i,plan,price,n,parent,gid,part,room):
    sp=L4.spec_of(t);r=plan['r'];p=L4._open(sp,t,i,r,plan['j'],n,price,plan['i'],plan['d'],plan['atr'],R.rupees(room),plan['tag'],plan['meta'])
    p.update(rule11=asdict(r),reserve0=p['reserve'],meta14=deepcopy(plan['meta']),clock15='strict',entry_minute15=float(t.minute[i]-1),pid=f'{gid}:{part}',gid=gid,part=part)
    A.P.open_parent(t,i,p,D.config(parent,t));return p

def prices(t,i,kind='close',js=None):
    idx=3 if kind=='close' else 2;out={}
    for j in (range(len(t.strikes)) if js is None else js):
        v=t.q[i,j,idx]
        if np.isfinite(v) and v>0:out[j]=L4.bid_of(float(v))
    return out

def net(sp,group,bids):
    total=0.
    for p in group['positions']:
        total+=p['net']
        if p['open']:
            v=bids.get(p['j'])
            total+=((v or 0)-p['entry'])*p['open']*sp.lot
            if v is not None:total-=L4.fee(sp,v,p['open']*sp.lot,False)
    return round(total,2)

def execute(t,i,j,side,scenario,want,used,participation=.2,ticks=0):
    sp=L4.spec_of(t);row=t.q[i,j]
    if not np.isfinite(row).all():return 0,None
    cap=max(0,int(row[4]*participation)//sp.lot-used.get(j,0))
    if not cap:return 0,None
    n,px=L4.executable(sp,t,i,j,side,scenario,min(want,cap),share=participation)
    if n and ticks:px=round(px+ticks*.05*(1 if side=='BUY' else -1),2)
    return (n,px) if n and px>0 else (0,None)

def realized(group):return round(sum(p['net'] for p in group['positions']),2)

def record_mark(t,i,state):
    sp=L4.spec_of(t);b=state['bank'];ps=positions(state);js={p['j'] for p in ps if p['open']}
    low=R.liquidation(b,sp,ps,prices(t,i,'low',js))-b['opening']
    close=R.liquidation(b,sp,ps,prices(t,i,'close',js))-b['opening']
    state['worst']=min(state['worst'],low);state['mark_peak']=max(state['mark_peak'],close)
    state['marks'].append(dict(i=i,low=low,close=close,cash=b['cash']))
    return close

def actual_sell(t,i,state,g,p,n,px,order):
    sp=L4.spec_of(t);ev=dict(i=i,decision_i=order['decided'],pid=p['pid'],gid=g['id'],reason=order['reason'])
    R.sell(state['bank'],sp,px,n,ev);L4._sell(sp,p,i,order['decided'],order['reason'],n,px)
    if not p['open']:p['exit_i']=i
    if p is g['anchor'] and order['reason'] in ('TARGET_BASE','PUT_RUNNER'):
        p['runner']=True;p['runner_start11']=i;r=X.E.restored_rule(p['rule11'])
        p['stop']=max(round(p['entry']*r.runner_floor,2),round(p['peak']*r.runner_keep,2))

def pending_sell(state,g,i,reason,qty,delay):
    left=int(qty);allocation=[]
    for p in g['positions']:
        n=min(left,p['open'])
        if n:allocation.append(dict(pid=p['pid'],qty=n));left-=n
    assert left==0
    g['sell']=dict(decided=i,due=i+1+delay,reason=reason,remaining=allocation)
    state['trace'].append(dict(i=i,gid=g['id'],event='EXIT_INTENT',reason=reason,lots=qty))

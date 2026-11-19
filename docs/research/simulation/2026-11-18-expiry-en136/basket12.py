"""One long-parent basket, sequential children, own cash and serialized pending orders."""
from dataclasses import asdict,replace
from copy import deepcopy
import math
import numpy as np
import round12
import engine12 as E,policies12 as P
from families12 import config_rule
L4=E.L4

def plan(sp,t,i,d,c,room,cash):
    r=config_rule(c);x=c.settings;room=min(room,x['reserve_ceiling'],cash)
    def one(mode,R,cap=3):
        rr=replace(r,chooser9='' if mode=='LEGACY_ONLY' else 'NEAREST',admit9=False,max_lots=cap)
        return P.pick(sp,t,i,d,rr,R,cash,{},[])
    mode=x['allocation']
    if mode!='MIXED':
        p=one(mode,room);return [p] if p else None
    legacy=one('LEGACY_ONLY',room/2,2);near=one('NEAR_ONLY',room/2,1)
    if not legacy or not near:return None
    if near[0]==legacy[0]:
        merged=one('LEGACY_ONLY',room,3);return [merged] if merged else None
    if x.get('basket_control')=='ONE_CHILD':return [near]
    picks=[near,legacy]
    if sum(n for j,n,px in picks)>3:return None
    if sum(L4.reserve(sp,px,n) for j,n,px in picks)>room+.01:return None
    return picks

def result(t,c,s,budget):
    ps=deepcopy(s['closed']);unresolved=0
    if s['parent']:
        p=deepcopy(s['parent']);unresolved=1
        for ch in p['children']:
            if ch['open']:
                ch['assumed_writeoff']=round(ch['entry']*ch['open']*L4.spec_of(t).lot,2)
                ch['net']=round(ch['net']-ch['assumed_writeoff'],2)
        p['net']=round(sum(ch['net'] for ch in p['children']),2);p['unresolved']=True;ps.append(p)
    net=round(sum(p['net'] for p in ps),2)
    assert net>=-budget-.05,(t.day,c.id,net,budget)
    return dict(day=t.day,net=net,trades=len(ps),fees=round(sum(ch['fees'] for p in ps for ch in p['children']),2),
        positions=ps,intents=s['intents'],rejected=s['rejected'],unresolved=unresolved,marked_worst=s['worst'],
        assumed_writeoff=round(sum(ch.get('assumed_writeoff',0.) for p in ps for ch in p['children']),2),
        notes=s['notes'],state=s,complete=True)

def run_day(t,c,scenario='ordinary',cash=30000.,budget=2500.,details=True,state=None,stop_at=None,
            entry_delay=0,sell_delay=0,**kw):
    s=deepcopy(state) if state else dict(i=0,parent=None,pending=None,closed=[],cash=cash,intents=0,rejected=0,next_i=0,worst=0.,notes=[])
    sp=L4.spec_of(t);r=config_rule(c);end=t.n if stop_at is None else min(t.n,stop_at)
    for i in range(s['i'],end):
        s['i']=i+1;used={};p=s['parent']
        pending=s['pending']
        if pending and i>=pending['due']:
            j,n,limit=pending['picks'][pending['at']];s['intents']+=1
            f,px=E.execute(sp,t,i,j,'BUY',scenario,n,used)
            if f and px<=limit and L4.reserve(sp,px,f)<=pending['room']+.01:
                ch=L4._open(sp,t,i,r,j,f,px,pending['decided'],pending['d'],pending['atr'],pending['room'],c.base,{})
                ch['reserve0']=ch['reserve']
                if p is None:
                    p=dict(children=[],entry_i=i,decision_i=pending['decided'],net=0.,reserved=0.,sell=None,exit_i=None)
                    s['parent']=p
                p['children'].append(ch);p['reserved']+=ch['reserve'];pending['room']-=ch['reserve']
            else:s['rejected']+=1
            pending['at']+=1
            if pending['at']>=len(pending['picks']):s['pending']=None
            else:pending['due']=i+1
        if p is not None:
            # Completed buy sequence can never use more than two submissions.
            assert sum(ch['lots'] for ch in p['children'])<=3 and p['reserved']<=budget+.01
            mandatory=False
            for ch in p['children']:
                if not ch['open']:continue
                bid=E.bid_at(t,i,ch['j']);rr=replace(r,target=1e6,no_clock=True,hold=12,split=False)
                reason,n=P.manage(sp,t,i,ch,rr,bid,t.q[i,ch['j']],c)
                if t.minute[i]>=r.flat or i-p['entry_i']>=12:reason='BASKET_FLAT12'
                if reason and ch.get('sell12') is None:
                    ch['sell12']=dict(due=i+1+sell_delay,decided=i,reason=reason)
                elif reason and ch.get('sell12',{}).get('reason')=='BASKET_TARGET12':
                    ch['sell12']=dict(due=min(ch['sell12']['due'],i+1+sell_delay),decided=i,reason=reason)
            premium=sum(ch['entry']*ch['lots']*sp.lot for ch in p['children'])
            liq=0.;known=True
            for ch in p['children']:
                bid=E.bid_at(t,i,ch['j']) if ch['open'] else 0.
                if bid is None:known=False;liq+=ch['net']-ch['entry']*ch['open']*sp.lot
                else:liq+=E.lab10.liq_net(sp,ch,bid) if ch['open'] else ch['net']
            s['worst']=min(s['worst'],sum(z['net'] for z in s['closed'])+liq)
            if known and liq>=premium and s['pending'] is None:
                for ch in p['children']:
                    if ch['open'] and ch.get('sell12') is None:ch['sell12']=dict(due=i+1+sell_delay,decided=i,reason='BASKET_TARGET12')
            for ch in p['children']:
                order=ch.get('sell12')
                if ch['open'] and order and i>=order['due']:
                    f,px=E.execute(sp,t,i,ch['j'],'SELL',scenario,ch['open'],used)
                    if f:L4._sell(sp,ch,i,order['decided'],order['reason'],f,px)
            if s['pending'] is None and all(ch['open']==0 for ch in p['children']):
                p['net']=round(sum(ch['net'] for ch in p['children']),2);p['exit_i']=i
                s['closed'].append(p);s['cash']=round(s['cash']+p['net'],2);s['parent']=None;s['next_i']=i+5
            continue
        if s['pending'] or s['intents']>=2 or i<s['next_i'] or i>=t.n-1 or (c.settings.get('no_reentry') and s['closed']):continue
        choice=P.decision(t,i,c,dict(controller={}),budget)
        if choice is None:continue
        d,rr,meta,tag=choice
        if not rr.start<=t.minute[i]<rr.end or not L4._avail(t,i,d):continue
        room=min(E.E.BUDGET/rr.slots*(rr.put_mult if d<0 else rr.call_mult)*rr.size_k,
            max(0.,budget-sum(max(0.,-z['net']) for z in s['closed'])),s['cash'])
        picks=plan(sp,t,i,d,c,room,s['cash'])
        if not picks or s['intents']+len(picks)>2:continue
        atr=float(t.features[rr.look][i,4])
        if not np.isfinite(atr) or atr<=0:continue
        s['pending']=dict(picks=picks,at=0,due=i+1+entry_delay,decided=i,d=d,atr=atr,room=room)
    if end<t.n:return dict(state=s,complete=False)
    return result(t,c,s,budget)

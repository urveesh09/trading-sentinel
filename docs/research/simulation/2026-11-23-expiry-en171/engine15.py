"""Versioned round15 single-parent replay. Orders consume capacity at actual fill clocks.

Original strategy, fee, reservation and bar-fill functions are reused. This
research engine deliberately excludes passive orders/adds; archived native
E03.2/EN55 controls are replayed by the unchanged frozen simulator separately.
"""
from dataclasses import dataclass, asdict, replace
from copy import deepcopy
import math
import numpy as np
import round13  # noqa: F401
import lab10, lab9
from data8 import L7
L4,L6,E=L7.L4,L7.L6,L7.E


@dataclass(frozen=True)
class Rule11(lab10.Rule10):
    mode11: str=''
    p11: tuple=()


def rule11(r=None,**kw):
    return replace(Rule11(**asdict(r or L7.E03_ENV)),**kw)


def restored_rule(value):
    return Rule11(**value)


def initial(cash=30000.,controller=None):
    return dict(i=0,pos=None,buy=None,sell=None,closed=[],next_i=0,
        intents=0,spent=0.,cash=cash,rejected=0,notes=[],watch=None,
        controller=deepcopy(controller or {}),accepted=0,trace=[])


def loss_used(s):
    return round(sum(max(0.,-p['net']) for p in s['closed']),2)


def remaining(s,budget):
    return max(0.,budget-loss_used(s))


def bid_at(t,i,j):
    row=t.q[i,j]
    return L4.bid_of(float(row[3])) if np.isfinite(row[3:5]).all() and row[3]>0 and row[4]*.2>=L4.spec_of(t).lot else None


def execute(sp,t,i,j,side,sc,n,used):
    cap=max(0,int(t.q[i,j,4]*.2)//sp.lot-used.get(j,0)) if np.isfinite(t.q[i,j,4]) else 0
    if not cap:
        return 0,None
    filled,px=L6._exe(sp,t,i,j,side,sc,min(n,cap))
    if filled:
        used[j]=used.get(j,0)+filled
    return filled,px


def schedule(s,i,qty,reason,delay):
    s['sell']=dict(qty=int(qty),reason=reason,decided=int(i),due=int(i+1+delay))


def run_day(t,cfg,scenario='ordinary',cash=30000.,budget=2500.,details=True,
            state=None,stop_at=None,controller=None,entry_delay=0,sell_delay=0,
            direct=None,model=None,clock="strict"):
    """stop_at is an exclusive bar boundary. Returned state can resume, including orders."""
    import policies15 as P
    if cfg.family=='EN179':raise ValueError('EN179 requires qualified quote episodes, never a minute-bar score')
    s=deepcopy(state) if state is not None else initial(cash,controller)
    s['risk_budget']=max(s.get('risk_budget',budget),budget)
    s['clock15']=clock
    s.setdefault('retry15',None)
    sp=L4.spec_of(t); end=t.n if stop_at is None else min(stop_at,t.n)
    for i in range(s['i'],end):
        s['i']=i+1; used={}
        closed=None
        if s['pos'] is None and s['buy'] is None and (t.minute[i]<780 or t.minute[i]>=900):
            continue
        if s['sell'] is not None:
            order=s['sell']
            if i<order['due']:
                continue
            p=s['pos']; r=restored_rule(p['rule11'])
            n,px=execute(sp,t,i,p['j'],'SELL',scenario,min(order['qty'],p['open']),used)
            if n:
                L4._sell(sp,p,i,order['decided'],order['reason'],n,px)
                P.after_sell(t,i,p,s,cfg,order,n,px)
                order['qty']-=n
                if order['reason'] in ('TARGET_BASE','PUT_RUNNER'):
                    p['runner']=True
                    p.setdefault('runner_start11',i)
                    p['stop']=max(round(p['entry']*r.runner_floor,2),round(p['peak']*r.runner_keep,2))
                if not p['open']:
                    p['exit_i']=i; s['closed'].append(p)
                    s['cash']=round(s['cash']+p['net'],2)
                    closed=p; s['pos']=None; s['sell']=None; s['next_i']=i+5
                    s['cooldown_until15']=float(t.minute[i]-1+5)
                    P.after_close(t,i,p,s,cfg)
                    s['trace'].append(dict(i=i,event='CLOSED',reason=order['reason']))
                    # Re-entry policy reads the actual closed parent at the next decision.
                elif order['qty']<=0:
                    s['sell']=None
                else:
                    order['due']=i+1
            if s['sell'] is not None:
                continue
        if s['buy'] is not None:
            order=s['buy']
            if i<order['due']:
                continue
            s['buy']=None; r=restored_rule(order['rule'])
            n,px=execute(sp,t,i,order['j'],'BUY',scenario,order['lots'],used)
            if not n or px is None or px>order['limit'] or (clock=='strict' and t.minute[i]-1>=r.end):
                s['rejected']+=1; s['trace'].append(dict(i=i,event='REJECTED'))
                P.on_reject(t,i,cfg,s,order)
                continue
            risk=L4.reserve(sp,px,n)
            assert risk<=order['room']+.01
            p=L4._open(sp,t,i,r,order['j'],n,px,order['decided'],order['d'],order['atr'],order['room'],order['tag'],order['meta'])
            p.update(rule11=order['rule'],tag11=order['tag'],reserve0=risk,
                economically_distinct11=bool(order['meta'].get('economically_distinct11')))
            p['meta14']=deepcopy(order['meta'])
            p['clock15']=clock
            p['entry_minute15']=float(t.minute[i]-1)
            P.open_parent(t,i,p,cfg)
            s['pos']=p; s['spent']+=risk; s['accepted']+=1
            if order['meta'].get('action11'):
                s['controller']['current']=order['meta']['action11']
                s['controller']['accepted']=s['controller'].get('accepted',0)+1
            s['trace'].append(dict(i=i,event='OPEN',tag=order['tag'],j=p['j'],lots=n))
        if s['pos'] is not None:
            p=s['pos']; r=restored_rule(p['rule11']); bid=bid_at(t,i,p['j'])
            reason,qty=P.manage(sp,t,i,p,r,bid,t.q[i,p['j']],cfg,model)
            if reason is not None and i<t.n-1:
                p.pop('pending_second12',None)
                schedule(s,i,qty,reason,sell_delay)
            continue
        if s['buy'] is not None or i>=t.n-1 or len(s['closed'])>=2 or s['intents']>=2:
            continue
        choice=P.decision(t,i,cfg,s,budget,model,direct)
        if choice is None:
            continue
        d,r,meta,tag=choice
        if (float(t.minute[i])<s.get('cooldown_until15',-1) if clock=='strict' else i<s['next_i']) and not meta.get('bypass_cooldown11'):
            continue
        if t.minute[i]<r.start or t.minute[i]>=r.end or not np.isfinite(t.close[i]) or not L4._avail(t,i,d):
            continue
        dayleft=remaining(s,budget)
        mult=r.put_mult if d<0 else r.call_mult
        room=min(E.BUDGET/r.slots*mult*r.size_k,dayleft,s['cash'])
        if r.parent_cap:
            room=min(room,r.parent_cap)
        room=P.entry_room(t,i,cfg,s,room,budget,meta)
        if room<=0:
            continue
        cap=1 if r.max_lots==1 else min(3,int(round(r.max_lots*mult*r.size_k)))
        er=replace(r,max_lots=cap)
        pick=P.pick(sp,t,i,d,er,room,s['cash'],meta,s['notes'],cfg)
        if pick is None:
            continue
        j,lots,limit=pick
        assert 1<=lots<=3
        atr=float(t.features[er.look][i,4])
        if not np.isfinite(atr) or atr<=0:
            continue
        s['buy']=dict(j=int(j),lots=int(lots),limit=float(limit),decided=i,
            due=i+1+entry_delay,d=int(d),atr=atr,room=float(room),
            rule=asdict(er),meta=meta,tag=tag)
        s['intents']+=1
        s['trace'].append(dict(i=i,event='INTENT',tag=tag,j=int(j),lots=int(lots)))
        P.on_intent(t,i,cfg,s,s['buy'])
    if end<t.n:
        return dict(state=s,complete=False)
    positions=deepcopy(s['closed']); unresolved=0
    if s['pos'] is not None:
        p=deepcopy(s['pos']); unresolved=1
        p['assumed_writeoff']=round(p['entry']*p['open']*sp.lot,2)
        p['net']=round(p['net']-p['assumed_writeoff'],2)
        p['unresolved']=True; positions.append(p)
    net=round(sum(p['net'] for p in positions),2)
    assert net>=-s['risk_budget']-.05,(t.day,cfg.id,net,s['risk_budget'])
    assert all(p['reserve']<=p['room']+.02 for p in positions)
    assert all(sum(e['side']=='SELL' for e in p['events'])<=p['lots'] for p in positions)
    assert loss_used(s)<=s['risk_budget']+.05
    return dict(day=t.day,net=net,trades=len(positions),fees=round(sum(p['fees'] for p in positions),2),
        spent=round(s['spent'],2),unresolved=unresolved,rejected=s['rejected'],intents=s['intents'],
        positions=positions if details else [],filled_closed_net=round(sum(p['net'] for p in s['closed']),2),
        filled_realized_net=round(sum(p['net'] for p in s['closed'])+(s['pos']['net'] if s['pos'] is not None else 0.),2),
        assumed_writeoff=round(sum(p.get('assumed_writeoff',0.) for p in positions),2),
        marked_worst=L6.marked_worst(sp,t,positions),state=s,
        notes=s['notes'],trace=s['trace'] if details else [],complete=True)


def allowance(cfg,cash,drawdown):
    original=lab9.scale_of(drawdown);scale=original;ceiling=2500.
    if cfg.family=='EN148':
        x=cfg.settings;mode=x.get('risk_control','')
        if mode=='STATIC':scale=original*x['fraction']
        elif mode!='STEPS':scale=min(original,max(0.,1-drawdown/4000.)**x['power'])
        ceiling=x['daily_ceiling']
    return min(cash,ceiling*scale),scale,original


def wallet(book,cfg,scenario='adverse',entry_delay=0,sell_delay=0):
    net=swept=peak=dd=0.;rows=[]
    for t in book:
        cash=30000.+net-swept;budget,scale,original=allowance(cfg,cash,peak-net)
        d=run_day(t,cfg,scenario,cash,budget,entry_delay=entry_delay,sell_delay=sell_delay)
        dd=max(dd,peak-net-min(0.,d['marked_worst']));net=round(net+d['net'],2);peak=max(peak,net)
        swept=round(max(swept,.5*max(net,0.)),2)
        rows.append(dict(day=t.day,net=d['net'],P=net,W=swept,scale=scale,base_scale=original,budget=budget,trades=d['trades'],spent=d['spent'],rejected=d['rejected']))
    return dict(P=net,swept=swept,wallet=round(30000+net-swept,2),liq_dd=round(dd,2),halted=sum(r['base_scale']==0 for r in rows),
        first_halt=next((r['day'] for r in rows if r['base_scale']==0),None),days=rows)

"""Versioned elapsed-time manager: native runners retain their original no-time-stop branch."""
from dataclasses import replace
import math
import numpy as np
import round15 as V
import families15 as F
import policies15 as P
from signals15 import at
R=V.R14

def age(t,i,p):
    return float(i-p['entry_i']) if p.get('clock15')=='legacy' else float(t.minute[i])-p['entry_minute15']

def native(sp,t,i,p,r,bid,row):
    if p.get('clock15')=='legacy':return R.P.OLD.P11.manage(sp,t,i,p,r,bid,row)
    # Reuse the exact safety/target ladder. Replace ONLY elapsed-time predicates.
    why,qty=R.P.OLD.P11.manage(sp,t,i,p,replace(r,no_clock=True,stall_minutes=0),bid,row)
    if why or bid is None:return why,qty
    if p.get('runner') and r.split:return None,qty
    elapsed=age(t,i,p)
    if r.stall_minutes and elapsed>=r.stall_minutes and bid<p['entry']*(1+r.stall_gain):return 'STALL',p['open']
    if not r.no_clock:
        old=p['entry_i'];p['entry_i']=i-elapsed
        try:timed=R.E.L4.L.timed_out(t,r,i,p,bid,p['peak']/p['entry']-1)
        finally:p['entry_i']=old
        if timed:return 'TIME',p['open']
    return None,p['open']

def mark(p,i,kind,**extra):
    p['mechanisms15'].append(dict(i=int(i),kind=kind,**extra))

def safety(sp,t,i,p,r,bid,row,extended=False):
    rr=replace(r,target=1e9,hold=100000,no_clock=True,stall_minutes=0)
    if extended:rr=replace(rr,arm=1e9,lock_arm=0.)
    return native(sp,t,i,p,rr,bid,row)

def tail(sp,t,i,p,r,bid,row,unconditional=False):
    why,qty=safety(sp,t,i,p,r,bid,row,p.get('armed14',False))
    if why or bid is None:return why,qty
    L=R.E.lab10.liq_net(sp,p,bid)
    if unconditional:p['armed14']=True
    elif L>=p['risk0_14']:p['armed14']=True
    if p.get('armed14'):
        if not unconditional and L<.25*p['risk0_14']:return 'NET_FLOOR14',p['open']
        if age(t,i,p)>=40:return 'ARMED_CAP14',p['open']
    elif bid>=2*p['entry']:return 'TARGET',p['open']
    elif age(t,i,p)>=r.hold:return 'TIME',p['open']
    return None,p['open']

def proof(t,i,p,x,L,mode=None):
    k=at(t,i,x['progress_window']);sig=t.sigma15[i]
    if k is None or not np.isfinite([sig,t.f[i,3],t.f[k,3]]).all() or sig<=0:return False
    price=p['direction']*(t.f[i,3]-t.f[k,3])>=sig
    old=next((v for m,v in reversed(p['net_history15']) if m==float(t.minute[k])),None)
    cash=old is not None and L>old
    mode=mode or x['proof']
    return price if mode=='PRICE' else cash if mode=='CASH' else price and cash

def lease(sp,t,i,p,r,bid,row,x,control=''):
    if control=='UNCONDITIONAL':return tail(sp,t,i,p,r,bid,row,True)
    why,qty=safety(sp,t,i,p,r,bid,row,p.get('lease15',False))
    if why or bid is None:return why,qty
    L=R.E.lab10.liq_net(sp,p,bid);R0=p['risk0_14'];elapsed=age(t,i,p);now=float(t.minute[i])
    mode='PRICE' if control=='PRICE_ONLY' else 'CASH' if control=='CASH_ONLY' else x['proof']
    if not p.get('lease15'):
        arm=L>=R0;timed=elapsed>=r.hold
        modest=timed and L>=.25*R0 and proof(t,i,p,x,L,mode)
        if arm or modest:
            p.update(lease15=True,lease_due15=now+x['renewal_minutes'],floor15=.25*R0 if arm else min(.25*R0,.5*L));mark(p,i,'LEASE_START',modest=bool(modest and not arm))
        elif bid>=2*p['entry']:return 'TARGET',p['open']
        elif timed:return 'TIME',p['open']
    if p.get('lease15'):
        if L>=R0:p['floor15']=max(p['floor15'],.25*R0)
        if L<p['floor15']:mark(p,i,'LEASE_FLOOR');return 'LEASE_FLOOR15',p['open']
        if elapsed>=40:mark(p,i,'LEASE_CAP');return 'LEASE_CAP15',p['open']
        if now>=p['lease_due15']:
            good=control=='ELIGIBLE_LONG' or proof(t,i,p,x,L,mode)
            if control=='BANK_CHECKPOINT':good=False
            mark(p,i,'LEASE_RENEW' if good else 'LEASE_END')
            if not good:return 'LEASE_END15',p['open']
            p['lease_due15']=now+x['renewal_minutes']
    return None,p['open']

def protect(sp,t,i,p,r,bid,row,c):
    why,qty=tail(sp,t,i,p,r,bid,row)
    if why or bid is None:return why,qty
    L=R.E.lab10.liq_net(sp,p,bid);M=p['peak_net15'];x=c.settings;d=p['direction'];sig=t.sigma15[i];fv=t.f[i,3]
    if M<.5*p['risk0_14']:return None,p['open']
    if not p.get('protect15'):p['protect15']=True;mark(p,i,'PROTECT_ARM')
    if np.isfinite(fv):p['favourable15']=max(p.get('favourable15',d*fv),d*fv)
    damage=np.isfinite([sig,fv]).all() and sig>0 and p.get('favourable15',d*fv)-d*fv>=x['failure_noise']*sig
    breach=L<=x['peak_keep']*M
    if P.ctl(c)=='UNCONDITIONAL':damage=True
    if P.ctl(c)=='STRUCTURE_ONLY':breach=True
    flag=bool(damage and breach)
    p['damage_count15']=p.get('damage_count15',0)+1 if flag and t.minute[i]-p.get('damage_last15',t.minute[i]-1)==1 else (1 if flag else 0)
    p['damage_last15']=float(t.minute[i])
    if p['damage_count15']>=x['confirmations']:mark(p,i,'PROTECTED_EXIT');return 'DAMAGE_PROFIT15',p['open']
    return None,p['open']

def regime(sp,t,i,p,r,bid,row,c):
    why,qty=safety(sp,t,i,p,r,bid,row,p.get('state15')=='CONTINUE')
    if why or bid is None:return why,qty
    x=c.settings;L=R.E.lab10.liq_net(sp,p,bid);R0=p['risk0_14'];W=x['efficiency_window'];k=at(t,i,W)
    valid=k is not None and i-k==W and np.isfinite(t.f[k:i+1,3]).all()
    path=float(abs(np.diff(t.f[k:i+1,3])).sum()) if valid else 0.
    er=abs(t.f[i,3]-t.f[k,3])/path if path>0 else math.nan
    direction=bool(valid and p['direction']*(t.f[i,3]-t.f[k,3])>0)
    if P.ctl(c)=='PERMUTED':
        er,df=t.state_null15[c.id][i];direction=bool(np.isfinite(df) and p['direction']*df>0)
    if not p.get('state15') and (age(t,i,p)>=r.hold or bid>=2*p['entry'] or L>=R0):
        good=L>=.25*R0 and direction and np.isfinite(er) and er>=x['efficiency_threshold']
        if P.ctl(c)=='BANK':good=False
        if P.ctl(c)=='CONTINUE':good=L>=.25*R0
        if P.ctl(c)=='DIRECTION_ONLY':good=L>=.25*R0 and direction
        p['state15']='CONTINUE' if good else 'BANK';mark(p,i,'STATE_'+p['state15'])
        if not good:return 'STATE_BANK15',p['open']
        p['floor15']=min(.25*R0,.5*L)
    if p.get('state15')=='CONTINUE':
        if L>=R0:p['floor15']=max(p['floor15'],.25*R0)
        if L<p['floor15']:mark(p,i,'STATE_FLOOR');return 'STATE_FLOOR15',p['open']
        if age(t,i,p)>=40:return 'STATE_CAP15',p['open']
        if x['state_mode']=='REVERSIBLE':
            bad=np.isfinite(er) and (er<x['efficiency_threshold']-.15 or not direction)
            p['state_bad15']=p.get('state_bad15',0)+1 if bad and t.minute[i]-p.get('state_last15',t.minute[i]-1)==1 else (1 if bad else 0)
            p['state_last15']=float(t.minute[i])
            if p['state_bad15']>=2:mark(p,i,'STATE_CHANGED');return 'STATE_CHANGED15',p['open']
    return None,p['open']

def manage(sp,t,i,p,r,bid,row,c):
    if p.get('clock15')=='legacy' and c.kind=='REFERENCE':return R.P.manage(sp,t,i,p,r,bid,row,P.base(c,t))
    L=R.E.lab10.liq_net(sp,p,bid) if bid is not None else None
    if L is not None:p['peak_net15']=max(p['peak_net15'],L)
    f=c.family;parent=p['parent15'];x=c.settings;why=None;qty=p['open']
    renew=f=='EN171' or (f=='EN180' and x['renewal'] and (t.und!='NIFTY' or p.get('meta14',{}).get('sleeve15')=='LATE'))
    if renew:
        settings=x if f=='EN171' else dict(progress_window=3,renewal_minutes=8,proof='JOINT')
        why,qty=lease(sp,t,i,p,r,bid,row,settings,P.ctl(c))
    elif f=='EN172':why,qty=protect(sp,t,i,p,r,bid,row,c)
    elif f=='EN177':why,qty=regime(sp,t,i,p,r,bid,row,c)
    elif parent=='TAIL':why,qty=tail(sp,t,i,p,r,bid,row)
    else:why,qty=native(sp,t,i,p,r,bid,row)
    if f=='EN178' and why is None and not p.get('probation15') and age(t,i,p)>=x['probation_minutes']:
        p['probation15']=True;mark(p,i,'PROBATION_CHECK')
        if not p.get('armed14') and bid is not None and np.isfinite([t.f[i,3],t.f[p['entry_i'],0],t.sigma15[i]]).all() and t.sigma15[i]>0:
            move=p['direction']*(t.f[i,3]-t.f[p['entry_i'],0])>=x['favourable_noise']*t.sigma15[i]
            loss=L<=-x['loss_debt_R']*p['risk0_14'];mode=P.ctl(c)
            hit=move and loss
            if mode=='TIME_ONLY':hit=True
            elif mode=='LOSS_ONLY':hit=loss
            elif mode=='MOVE_ONLY':hit=move
            if hit:mark(p,i,'PAYOFF_FAILURE');why='PAYOFF_FAILURE15'
    if L is not None:p['net_history15'].append([float(t.minute[i]),float(L)])
    return why,qty

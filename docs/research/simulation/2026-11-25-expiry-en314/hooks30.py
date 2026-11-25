"""Inert wrapper around frozen hooks29. New state is serializable per campaign."""
from hooks29 import *
import hooks29 as OLD
from copy import deepcopy
import signals30 as S

def cfg30(s): return s.get('r30') or {}
def stream30(g): return g.get('stream29') or g.get('stream22') or 'MAIN'
def source30(p): return p.get('stream29') or p.get('stream22') or 'MAIN'
def diag30(st,**x): st.setdefault('diag30',[]).append(x)

def opened(t,i,st,g,order):
    OLD.opened(t,i,st,g,order)
    r=cfg30(g['settings'])
    if not r:return
    g['exit30']=dict(bank=dict(armed=None,reads=0,done=False),hold=dict(active=None,neg=0,done=False))
    if order['plan'].get('stream29'):g['stream29']=order['plan']['stream29']

def closed_gate(t,i,st,active,blk,planmap,submit):
    r=cfg30(st['settings'])
    if not r or not(r.get('standalone') or r.get('auxiliary')):return OLD.closed_gate(t,i,st,active,blk,planmap,submit)
    if blk or st['bank']['budget']<=0:return True
    if r.get('auxiliary'):
        return sum(OLD.live(st).values()) >= st['settings']['r29']['conc29']['total']
    return bool(active or st['pending'] or len(st['groups'])>=2)

def candidate(t,i,st,planmap):
    r=cfg30(st['settings'])
    if not r or not(r.get('standalone') or r.get('auxiliary')):return OLD.candidate(t,i,st,planmap)
    p=planmap.get(i)
    if p is None:return None
    if r.get('auxiliary'):
        k=source30(p)
        if OLD.live(st).get(k,0)>=1:return None
        if sum(stream30(g)==k for g in st['groups'])>=2:return None
    return p

def quota_cap(t,i,st,p,cap,g):
    r=cfg30(st['settings'])
    if not r:return cap
    if r['family']==320 and r['x']['quota']=='FIXED_ALL_DAY':
        which=g.get('stream22','P') if g else p.get('stream22','P')
        used=V.H27.spent(st,L4.spec_of(t),which)
        out=min(cap,max(0,R.paise(5000)-used))
        if out<cap:diag30(st,i=i,kind='FIXED_QUOTA30',stream=which)
        return out
    if r.get('auxiliary'):
        which=stream30(g) if g else source30(p)
        if which=='AUX30':
            gids={g['id'] for g in st['groups'] if stream30(g)=='AUX30'}
            used=sum(R.reserve(L4.spec_of(t),e['price'],e['lots']) for e in st['bank']['events'] if e['side']=='BUY' and e['gid'] in gids)
            used+=sum(o['reservation'] for o in st['pending'] if source30(o['plan'])=='AUX30')
            leftL=2-sum(stream30(g)=='L30' for g in st['groups'])
            protect=R.paise(2500) if leftL>0 else 0
            out=min(cap,max(0,R.paise(2500)-used),max(0,R.room(st['bank'])-protect))
            if out<cap:diag30(st,i=i,kind='AUX_QUOTA30',protect=bool(protect))
            return out
    return cap

def entry(t,i,raw,s,entry_plan):
    out=OLD.entry(t,i,raw,s,entry_plan)
    r=cfg30(s)
    if out is not None and r.get('family')==316 and r.get('control')!='FULL_BASKET':
        x=r['x']; z=S.residual(t,i,x['horizon_minutes'],out['j'],r['control']=='RAW_PAIR')
        if z is None or out['d']*z<x['residual_z']:return None
    return out

def after(t,i,st,g,bids,why,qty):
    why,qty=OLD.after(t,i,st,g,bids,why,qty)
    r=cfg30(g['settings']); mode=r.get('exit','NATIVE')
    if r.get('auxiliary') and stream30(g)!='AUX30':return why,qty
    if why is not None or mode=='NATIVE' or g['sell'] is not None or i>=t.n-1:return why,qty
    if mode=='STALL4':mode='STALL4'
    z=g['exit30']; a=g['anchor']; bank=z['bank']; h=z['hold']; b_hit=False; h_hit=False
    if mode in ('STALL4','FIRST_TRUE','BOTH_NOW'):
        if bank['armed'] is None and a['peak']>=2*a['entry']:
            bank['armed']=int(i);M.mark(g,i,'BANK_ARM29')
        elif bank['armed'] is not None:
            k=i-4;v=g['d']*(t.close[i]-t.close[k]) if k>=0 and S.window(t,i,4) is not None else np.nan
            bank['reads']=bank['reads']+1 if np.isfinite(v) and v<=0 else 0
            have=all(p['j'] in bids for p in g['positions'] if p['open'])
            b_hit=bank['reads']>=2 and have and I.net(L4.spec_of(t),g,bids)>0
    if mode in ('HOLD2','FIRST_TRUE','BOTH_NOW'):
        result=OLD.hold(t,i,st,g,bids,dict(H=2,u=0,mode='BOUND'),h,float(t.minute[i])-g['entry_minute'])
        h_hit=result is not None
        # A true bound is a current condition, not a latched past exit for BOTH_NOW.
        if h_hit:h['done']=False
    hit=b_hit if mode=='STALL4' else h_hit if mode=='HOLD2' else b_hit or h_hit if mode=='FIRST_TRUE' else b_hit and h_hit
    diag30(st,i=i,kind='EXIT_READ30',gid=g['id'],bank=bool(b_hit),hold=bool(h_hit),mode=mode)
    if hit:
        reason='BANK_ALL29' if b_hit else 'HOLD_VALUE29'
        diag30(st,i=i,kind='EXIT30',gid=g['id'],mode=mode)
        return reason,opened_lots(g)
    return why,qty

"""Causal core permission plus actual campaign cash management."""
import math
import numpy as np
from round18 import M,A,L4
import data18 as D
import inventory17 as I

def mark(g,i,kind,**kw):g['mechanisms'].append(dict(i=int(i),kind=kind,**kw))

def proof(t,i,g,L,window=3):
    k=D.at(t,i,window)
    if k is None or not D.directional(t,i,g['d'],window):return False
    old=next((v for minute,v in reversed(g['history']) if minute==float(t.minute[k])),None)
    return old is not None and L>old

def add_proof(t,i,g,p,reads=2,breakout=False):
    for z in range(reads):
        a=D.at(t,i,z);b=D.at(t,i,z+1)
        if a is None or b is None:return False
        aa=D.bid(t,a,p['j']);bb=D.bid(t,b,p['j'])
        if aa is None or bb is None or aa<=bb or not D.directional(t,a,g['d'],3):return False
    if breakout:
        k=D.at(t,i,3)
        if k is None:return False
        d=g['d']
        if d*t.close[i]<=max(d*t.close[k:i]) or d*t.f[i,3]<=max(d*t.f[k:i,3]):return False
    return True

def core_net(t,i,g):
    p=g['anchor'];bid=D.bid(t,i,p['j'])
    if bid is None:return None
    # Immutable original filled exposure; additions cannot trigger themselves.
    return -g['original_buy_fee']+(bid-g['entry'])*g['original_lots']*L4.spec_of(t).lot-L4.fee(L4.spec_of(t),bid,g['original_lots']*L4.spec_of(t).lot,False)

def decide(t,i,g,bids):
    p=g['anchor'];r=g['r'];s=g['settings'];sp=L4.spec_of(t);mode=s['mode'];bid=bids.get(p['j'])
    opened=sum(z['open'] for z in g['positions']);L=I.net(sp,g,bids);R=g['R'];now=float(t.minute[i]);age=now-g['entry_minute']
    g['peak_net']=max(g['peak_net'],L)
    if bid is None:
        # Missing a premium does not suppress a scheduled hard-flat intention.
        return ('FLAT_TIME',opened) if now>=r.flat else (None,opened)
    why,qty=None,opened
    if mode in ('PARENT','TRIM','KEEP') and not g.get('force_lease') and not g.get('keeping'):
        why,q=M.manage(sp,t,i,p,r,bid,t.q[i,p['j']],D.config(s['parent'],t));qty=min(opened,int(q))
        if why and s.get('add'):qty=opened
        if mode=='KEEP' and why in ('TARGET','TIME') and L>0:
            g['keeping']=now+r.hold;mark(g,i,'KEEP_INSTEAD_BANK');why=None
    else:
        extended=bool(g.get('lease') or g.get('banked') or g.get('force_lease') or g.get('keeping'))
        why,q=M.safety(sp,t,i,p,r,bid,t.q[i,p['j']],extended);qty=min(opened,int(q))
        if why and (s.get('add') or mode!='PARENT'):qty=opened
    if g.get('keeping') and why is None:
        if now>=g['keeping']:why='KEEP_CAP17'
    if mode in ('BANK_RUNNER','NET_BANK') and why is None:
        target=s['bank_net_R']*R
        if not g.get('banked') and L>=target:
            if mode=='NET_BANK' or opened==1:return 'NET_TARGET17',opened
            qty=min(opened-1,max(1,math.ceil(g['original_lots']*s['bank_fraction'])));return 'BANK_PART17',qty
        if not g.get('banked') and age>=r.hold:return 'TIME',opened
        if g.get('banked'):
            floor=s.get('runner_floor_R',0)*R
            if L<floor:return 'RUNNER_FLOOR17',opened
            if age>=40:return 'RUNNER_CAP17',opened
            if s.get('runner_exit')=='LEASE_3_8' and now>=g.get('renew_due',now+8):
                if not proof(t,i,g,L):return 'RUNNER_NO_PROGRESS17',opened
                g['renew_due']=now+8;mark(g,i,'RUNNER_RENEW')
    if mode in ('COHERENT','MIXED') and why is None:
        target=s['net_target_R']*R;cashout=bid>=2*p['entry'] if mode=='MIXED' else L>=target
        if not g.get('lease'):
            arm=L>=target and proof(t,i,g,L)
            modest=age>=r.hold and L>=.25*R and proof(t,i,g,L)
            if s['decision']=='LEASE_AFTER_ARM' and (arm or modest):
                g.update(lease=True,lease_at=i,renew_due=now+8,custom_floor=max(.25*R,target-s['hysteresis_R']*R) if arm else min(.25*R,.5*L));mark(g,i,'NET_LEASE_ARM',modest=modest)
            elif cashout:return 'NET_TARGET17',opened
            elif age>=r.hold:return 'TIME',opened
        if g.get('lease'):
            if i>g['lease_at'] and L<g['custom_floor']:return 'NET_HYSTERESIS17',opened
            if age>=40:return 'NET_CAP17',opened
            if now>=g['renew_due']:
                if not proof(t,i,g,L):return 'NET_NO_PROGRESS17',opened
                g['renew_due']=now+8;mark(g,i,'NET_LEASE_RENEW')
    if g.get('force_lease') and why is None:
        # The separate wing is explicitly a tail even for an early banker entry.
        why,qty=M.lease(sp,t,i,p,r,bid,t.q[i,p['j']],dict(progress_window=3,renewal_minutes=8,proof='JOINT'))
    if mode=='TRIM' and why is None and g['peak_net']>=.5*R:
        sig=t.sigma15[i];f=t.f[i,3];d=g['d'];g['future_peak']=max(g.get('future_peak',-math.inf),d*f) if np.isfinite(f) else g.get('future_peak',-math.inf)
        damage=np.isfinite([sig,f]).all() and sig>0 and g['future_peak']-d*f>=sig
        debt=L<=(1-s['giveback_fraction'])*g['peak_net']
        flag=(damage if s['trigger']=='PRICE_ONLY' else debt if s['trigger']=='NET_ONLY' else damage and debt)
        count=g.get('weak',0)+1 if flag and now-g.get('weak_at',now-1)==1 else int(flag)
        g.update(weak=count,weak_at=now)
        if count>=s['weak_reads']:
            g['weak']=0;mark(g,i,'DAMAGE_TRIM')
            qty=opened if g.get('trimmed') or opened==1 or s['trim_fraction']==1 else min(opened-1,max(1,math.ceil(opened*s['trim_fraction'])))
            return 'DAMAGE_TRIM17',qty
    if g.get('anchor',{}).get('lease15') and g.get('settings',{}).get('add') and why is None:
        if L<p.get('floor15',0):return 'CAMPAIGN_FLOOR17',opened
    return why,qty

def finish_read(t,i,g,bids):
    L=I.net(L4.spec_of(t),g,bids) if all(p['j'] in bids for p in g['positions'] if p['open']) else None;g['history'].append([float(t.minute[i]),L])
    p=g['anchor'];v=D.bid(t,i,p['j'])
    if v is not None and (not p['net_history15'] or p['net_history15'][-1][0]!=float(t.minute[i])):
        p['net_history15'].append([float(t.minute[i]),A.R.E.lab10.liq_net(L4.spec_of(t),p,v)])

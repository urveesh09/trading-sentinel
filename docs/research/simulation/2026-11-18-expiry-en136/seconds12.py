"""Fine-time exit overlays. Observed candles, stressed proxies, never order-book fills."""
import math
import numpy as np
import round12
from engine11 import L4

class MissingSeconds(RuntimeError):pass

def array(t,j):
    if j not in t.sec12:raise MissingSeconds(f'{t.und}|{t.day}|{t.strikes[j]}|{t.kinds[j]}')
    quality=getattr(t,'second_quality12',{}).get(j)
    if quality and (quality['comparable']<30 or quality['ratio']<.95):
        raise MissingSeconds(f'{t.und}|{t.day}|{t.strikes[j]}|minute-second mismatch|{quality}')
    return t.sec12[j]

def price(sp,row,sc,n):
    if not np.isfinite(row).all() or row[4]*.2<sp.lot:return 0,None
    raw=float(row[2] if sc=='catastrophe' else row[0])
    slip=L4.E.half(raw)*(1 if sc=='ordinary' else 2)
    if sc=='adverse':slip+=max(.05,raw*.01)
    px=L4.E.down(raw-slip)
    return (min(n,int(row[4]*.2)//sp.lot),px) if px>0 else (0,None)

def minute_sale(sp,t,i,j,sc,n):
    a=array(t,j)
    for k in range(i*60,min((i+1)*60,len(a))):
        q,px=price(sp,a[k],sc,n)
        if q:
            t.last_minute_sale12=k;return q,px
    return 0,None

def persistent(adverse,valid,previous=None):
    """Pure continuity helper: a missing observation always breaks the episode."""
    return (previous or 0)+1 if valid and adverse else 0

def overlay(sp,t,i,p,state,c,sc):
    x=c.settings;a=array(t,p['j']);start=i*60;end=min((i+1)*60,len(a))
    delay=getattr(t,'seconds_delay12',0)
    fast_target=c.family=='EN137' and x.get('fast_target',True)
    fast_stop=(c.family=='EN142' and x['persistence_seconds']>0) or x.get('fast_stop',False)
    step={'MINUTE_CLOSE':60,'10SECOND_CLOSE':10,'1SECOND_CLOSE':1}.get(x.get('observation'),1)
    if not fast_target and not fast_stop:return
    # Minute-close target stays with the canonical minute ladder.
    if step==60:fast_target=False
    for k in range(start,end):
        pending=p.get('pending_second12')
        if pending and k>=pending['due']:
            n,px=price(sp,a[k],sc,min(p['open'],pending['qty']))
            if n:
                L4._sell(sp,p,i,i,pending['reason'],n,px)
                p['events'][-1].update(decision_second=pending['decided'],fill_second=k)
                pending['qty']-=n;p['last_sale_second12']=k
                if not p['open']:return
                if not pending['qty']:p.pop('pending_second12',None)
        valid=np.isfinite(a[k]).all();bid=L4.bid_of(a[k,3]) if valid else None
        count=persistent(valid and bid<=p['stop'],valid,p.get('below_count12'))
        p['below_count12']=count
        if not count:p.pop('below_start12',None)
        elif 'below_start12' not in p:p['below_start12']=k
        reason=None
        if fast_stop and count>=x.get('persistence_seconds',1):
            ok=True
            if x.get('confirmation')=='PREMIUM_AND_FUTURE':
                length=x['persistence_seconds'];lo=p['below_start12'];F=t.sec_future12
                ends=np.arange(lo-length,lo-21*length,-length)
                ok=lo-21*length>=0 and np.isfinite(F[lo:k+1]).all()
                if ok:
                    delta=F[ends]-F[ends-length];ok=np.isfinite(delta).all() and p['direction']*(F[k]-F[lo])<-float(np.median(abs(delta)))
            if ok:reason='PERSISTENT_STOP12'
        if reason is None and fast_target and valid and (k+1)%step==0 and bid>=p['entry']*(1+x['target_pct']/100.):reason='FAST_TARGET12'
        if reason and (not p.get('pending_second12') or reason=='PERSISTENT_STOP12'):
            p['pending_second12']=dict(decided=k+1,due=k+1+delay,qty=p['open'],reason=reason)

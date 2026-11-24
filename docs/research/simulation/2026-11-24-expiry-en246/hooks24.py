"""New risk/exit/retry/allocation hooks, inert without their declared key."""
import math
import numpy as np
import round24 as V
import clock24 as C
import signals24 as S
import data24 as DATA
import decisions24 as D
import risk17 as R
import manage18 as M

def opened(t,i,st,g):
    if not C.native(t) and not st['settings'].get('study24'):return
    if st['settings'].get('study24') and g.get('stream22')=='N':g['settings']['add']=False
    k=g['anchor']['decision_i'];a=C.valid_window(t.close,C.indices(t,k,120,S.sample_step(t),True),S.sample_step(t))
    pivot=None if a is None else float(min(a) if g['d']>0 else max(a))
    g['context24']=dict(pivot=pivot,best=float(t.close[k]),candidate=None,weak=None,last=None,quote=None)

def failure(t,i,g,bids):
    x=g['settings'].get('failure24');st=g.get('context24');p=g['anchor'];d=g['d'];now=C.seconds(t,i)
    if not x or x.get('control')=='OFF' or st is None:return False
    bid=bids.get(p['j']);z=S.feature(t,i)
    if bid is None or not np.isfinite(t.close[i]):st['weak']=None;return False
    source=i-int(t.qage24[i,p['j']]-1) if C.native(t) else i
    if st['quote']==source:return False
    st['quote']=source
    if d*(t.close[i]-st['best'])>0:
        st['best']=float(t.close[i])
        if st['candidate'] is None and st['pivot'] is not None:st['candidate']=dict(at=now,old=st['pivot'],level=st['best'])
        elif st['candidate']:st['candidate']['level']=st['best']
    candidate=st['candidate']
    if candidate:
        if d*(t.close[i]-candidate['old'])<=0:st['candidate']=None
        elif now-candidate['at']>=30:st['pivot']=candidate['level'];st['candidate']=None
    L=M.core_net(t,i,g);premium=L is not None and L<=-.25*g['R']
    damage=st['pivot'] is not None and z['sn'] is not None and d*(t.close[i]-st['pivot'])<=-.5*z['sn']
    hit=premium and (x['evidence']=='PREMIUM_ONLY' or damage)
    if x.get('control')=='TIME':hit=(now-C.seconds(t,p['decision_i']))>=x['confirm']
    if st['last'] is not None and now-st['last']>max(10,S.sample_step(t)*2):st['weak']=None
    st['last']=now
    if not hit:st['weak']=None;return False
    if st['weak'] is None:st['weak']=now
    duration=0 if x.get('control')=='INSTANT' else x['confirm']
    if now-st['weak']<duration:return False
    M.mark(g,i,'FAILURE24',pivot=st['pivot'],core_net=round(L,2) if L is not None else None,
           since=st['weak'],evidence=x['evidence']);return True

def stress_lots(t,i,st,g,plan,n):
    z=st['settings'].get('stress_add24')
    if not z or z['control'] in ('FLAT','SMALL','NO_ADD'):return n
    if not C.native(t):return 0
    j=plan['j'];ks=C.indices(t,i,300,5,True)
    if ks is None:return 0
    X=t.close[ks];P=t.q[ks,j,3];dx=np.diff(X);dp=np.diff(P);good=np.isfinite(dx)&np.isfinite(dp)
    if good.sum()<40 or len(np.unique(dx[good]))<2:return 0
    Z=np.column_stack([np.ones(good.sum()),dx[good]])
    if np.linalg.matrix_rank(Z)<2:return 0
    a,b=np.linalg.lstsq(Z,dp[good],rcond=None)[0];sigma=S.feature(t,i)['sn']
    if sigma is None or g['d']*b<=0:return 0
    raw=max(0,float(t.q[i,j,3])-g['d']*b*sigma)
    sell=max(0,V.L4.E.down(raw-2*V.L4.E.half(raw)-max(.05,raw*.01)))
    sp=V.L4.spec_of(t);out=0;allow=z['allow']
    if z['control']=='RANDOM_SIZE':allow=[500,1000,2000][int(S.G.coin('STRESS24',t.day,i)*3)]
    for q in range(1,n+1):
        loss=(plan['limit']-sell)*q*sp.lot+V.L4.fee(sp,plan['limit'],q*sp.lot,True)+V.L4.fee(sp,sell,q*sp.lot,False)
        if loss<=allow:out=q
    M.mark(g,i,'STRESS_SIZE24',requested=n,allowed=out,beta=float(b),sigma=float(sigma),stress_bid=float(sell),allow=allow)
    return out

def revalidate(t,i,st):
    if not st['settings'].get('stress_add24'):return
    keep=[]
    for o in st['pending']:
        if not o['add']:keep.append(o);continue
        z=S.feature(t,i);valid=S.directed(z)==o['plan']['d']
        if valid:keep.append(o)
        else:R.release(st['bank'],o['reservation']);st['trace'].append(dict(i=i,event='ADD_CANCEL_CONTEXT24',gid=o['gid']))
    st['pending']=keep

def new_room(t,st):
    cap=st['settings'].get('new_total24')
    if cap is None:return math.inf
    sp=V.L4.spec_of(t);ids={g['id'] for g in st['groups'] if g.get('stream22')=='N'}
    spent=sum(e['premium']+e['fees']+e['lots']*(R.paise(sp.order)+1) for e in st['bank']['events'] if e['side']=='BUY' and e['gid'] in ids)
    return max(0,R.paise(cap)-spent)

def admission(t,i,st,raw):
    cfg=st['settings'].get('study24')
    if cfg and cfg['family']==258 and st['groups'] and not raw.get('meta',{}).get('retry24'):return False
    if raw.get('stream22')!='N' or not st['settings'].get('study24'):return True
    previous=[g for g in st['groups'] if g.get('stream22')=='N']
    if not previous:return True
    last=previous[-1];old=last['anchor'].get('meta14',{}).get('evidence24',{});new=raw['meta'].get('evidence24',{})
    if old.get('episode')!=new.get('episode'):return True
    close=last.get('closed_i')
    if close is None:return False
    d=raw['d'];obs=t.close[last['anchor']['decision_i']:close+1];obs=obs[np.isfinite(obs)]
    if not len(obs):return False
    level=float(max(obs) if d>0 else min(obs));k=C.at(t,i,.5)
    return bool(k is not None and np.isfinite(t.close[k:i+1]).all() and min(d*(t.close[k:i+1]-level))>0)

def inject_retry(t,i,st,planmap):
    cfg=st['settings'].get('study24')
    if not cfg or cfg['family']!=258 or cfg['control']=='NONE' or st.get('retry_used24') or not st['groups']:return
    if any(g['closed_i'] is None for g in st['groups']) or st['pending']:return
    if C.seconds(t,i)%5 or not 780<=t.minute[i]<900:return
    g=st['groups'][0];close=g['closed_i'];now=C.seconds(t,i);x=cfg['x']
    if now-C.seconds(t,close)<x['cooldown']:return
    ctl=cfg['control'];d=g['d'];hit=False
    if ctl in ('BLIND_RETRY','BLIND_FLIP'):hit=True;d=-d if ctl=='BLIND_FLIP' else d
    elif x['proof']=='OPPOSITE_ACCEPTANCE':
        ev=S.reversal(t,dict(distance=1.,accept=15));hit=i in ev and ev[i]['d']==-d;d=-d
    else:
        z=S.feature(t,i);k=C.at(t,i,5/60)
        a=t.close[g['anchor']['decision_i']:close+1];a=a[np.isfinite(a)];level=float(max(a) if d>0 else min(a)) if len(a) else math.nan
        hit=k is not None and S.directed(z)==d and np.isfinite(t.close[k:i+1]).all() and min(d*(t.close[k:i+1]-level))>0
    if hit:
        p=S.make(t,i,d,'RETRY24',retry24=True)
        if p is not None:planmap[i]=p;st['retry_used24']=True;st['trace'].append(dict(i=i,event='RETRY_NEW_THESIS24',d=d))

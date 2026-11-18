"""Causal strategy actions and per-event opportunity construction, no score access."""
from dataclasses import replace
import hashlib
import math
import numpy as np
import round11  # noqa: F401
import families9,signals9,lab9,lab10
import families10
from engine11 import rule11,bid_at,remaining
from families11 import base_rule,config_rule
from data8 import L7
L4,E=L7.L4,L7.E


def gate(t,end,calls,puts):
    e=families10.e03w(t,end).copy()
    S=t.S9[families9.skey(signals9.REF_REP)]; q=t.q9['REF']
    for i in np.flatnonzero(e):
        d=int(e[i]); mode=calls if d>0 else puts
        if mode=='NONE': continue
        if not np.isfinite([S[i],q]).all(): e[i]=0; continue
        if mode=='REQUIRE_AGREEMENT' and not d*S[i]>q: e[i]=0
        if mode=='VETO_STRONG_OPPOSITION' and d*S[i]<-q: e[i]=0
    return e


def coin(*p):
    return int.from_bytes(hashlib.sha256('|'.join(map(str,p)).encode()).digest()[:8],'big')/2**64


def signal132(t,W,hurdle,future_only=False):
    sp=L4.spec_of(t); arr=np.zeros(t.n,np.int8); meta={}; seen=set(); last=-99
    r=replace(base_rule('B1'),chooser9='NEAREST',max_lots=1,admit9=False)
    for i in np.flatnonzero((t.minute>=780)&(t.minute<870)):
        i=int(i)
        if i<W or i-last<5: continue
        cand=[]
        for d in (1,-1):
            if d in seen: continue
            key=int(i),d
            if key not in t._nearest132:
                t._nearest132[key]=lab9.contract_pick(sp,t,i,d,r,2500.,30000.)
            pk=t._nearest132[key]
            if pk is None: continue
            j,n,lim=pk; f=t.f[i-W:i+1,3]; prices=t.q[i-W:i+1,j,3]
            if not np.isfinite(f).all() or not np.isfinite(prices).all(): continue
            delta=d*(f[-1]-f[0])
            if delta<=0: continue
            friction=lab10.costs1(sp,t,i,j)/sp.lot
            excess=L4.bid_of(prices[-1])-L4.ask_of(prices[0])-hurdle*friction
            if future_only:
                # Prior-only price geometry, threshold calibrated from pre100 windows.
                A=t.features[10][i,4]
                excess=delta/max(A,1e-9)-getattr(t,'fut132_threshold',{}).get((W,hurdle),math.inf)
            if excess>0:
                cand.append((excess/L4.reserve(sp,lim,1),d,j))
        if cand:
            _,d,j=max(cand,key=lambda x:(x[0],x[1]))
            arr[i]=d; meta[i]=j; seen.add(d); last=i
    return arr,meta


def prepare(B):
    for book in B.values():
        for t in book:
            t.sig11={'B0':families10.en87_dirs(t),'B1':families10.e03w(t,870),
                'B2':gate(t,900,'REQUIRE_AGREEMENT','NONE')}
            t.events132={}; t._fit11={}; t.random_progress11={}; t._nearest132={}
        # Outcome-blind prior100 futures-only trigger activity calibration.
        for W in (3,5):
            for hurdle in (2,3):
                histories=[]
                for t in book[:100]:
                    a,m=signal132(t,W,hurdle); events=int(np.count_nonzero(a)); geom=[]
                    F=t.f[:,3]
                    for i in np.flatnonzero((t.minute>=780)&(t.minute<870)):
                        A=t.features[10][i,4]
                        if i>=W and np.isfinite([F[i],F[i-W],A]).all() and A>0:
                            geom.append(abs(F[i]-F[i-W])/A)
                    histories.append((events,geom))
                for k,t in enumerate(book):
                    past=histories[:min(k,100)]; geom=[v for _,g in past for v in g]; events=sum(n for n,_ in past)
                    q=float(np.quantile(geom,max(0.,1-events/max(len(geom),1)))) if len(past)>=20 and geom else math.inf
                    if not hasattr(t,'fut132_threshold'): t.fut132_threshold={}
                    t.fut132_threshold[W,hurdle]=q
                    t.events132[W,hurdle,False]=signal132(t,W,hurdle)
                    t.events132[W,hurdle,True]=signal132(t,W,hurdle,True)
        # Random extension control rate from nominal windows, no position P&L.
        for base in ('B0','B2'):
            for h in (8,12):
                for mode in ('FUTURES','OWN_OPTION'):
                    for margin in (0,1):
                        bydate=[]
                        for t in book[:100]:
                            flags=[]
                            sp=L4.spec_of(t)
                            for i in np.flatnonzero(t.sig11[base]):
                                pk=lab9.contract_pick(sp,t,int(i),int(t.sig11[base][i]),replace(base_rule(base),chooser9='NEAREST',max_lots=1,admit9=True),2500.,30000.)
                                k=int(i)+1+h
                                if pk is None or k>=t.n: continue
                                p=dict(j=pk[0],decision_i=int(i),entry_i=int(i)+1,direction=int(t.sig11[base][i]),dec_atr=float(t.features[10][i,4]))
                                flags.append(progress(t,k,p,mode,margin))
                            bydate.append(flags)
                        for k,t in enumerate(book):
                            flags=[v for vs in bydate[:min(k,100)] for v in vs]
                            t.random_progress11[base,h,mode,margin]=sum(flags)/len(flags) if flags else 0.


def fit(t,i,j):
    key=i,j
    if key not in t._fit11:
        t._fit11[key]=lab10.response_fit(t,i,j,40,10.)
    return t._fit11[key]


def econ_pick(sp,t,i,d,r,room,cash,meta,notes):
    if r.admit9 and L4.choose4(sp,t,i,d,replace(r,max_lots=1),room,cash) is None: return None
    cs=lab9.candidates(sp,t,i,d,r,room,cash); rows=[]
    score_name,h=r.p11
    mode=meta.get('selector_control','')
    if mode in ('LEGACY','NEAREST','MINFRIC'):
        return lab9.contract_pick(sp,t,i,d,replace(r,chooser9=mode),room,cash)
    for c in cs:
        j=c['j']; f=fit(t,i,j)
        if f is None: continue
        a,b,mad,n=f; P=float(t.q[i,j,3]); ask=L4.ask_of(P)
        up=max(0.,P*(1+(h/3)*a+b*d)); dn=max(0.,P*(1+(h/3)*a-b*d))
        def reward(price):
            bid=max(0.,L4.bid_of(price))
            return (bid-ask)*sp.lot-L4.fee(sp,ask,sp.lot,True)-L4.fee(sp,bid,sp.lot,False)
        G=reward(up); D=max(0.,-reward(dn)); R=L4.reserve(sp,c['lim'],1); C=lab10.costs1(sp,t,i,j)
        val={'NET_PER_RESERVE':G/R,'NET_PER_RESERVE_AND_SCENARIO_LOSS':G/(R+D),'NET_PER_FRICTION':G/max(C,.05*sp.lot)}[score_name]
        if mode=='ABSOLUTE': val=G
        rows.append((-round(val,9),R,c['dist'],c['K'],j,c['lim']))
    if not rows:
        notes.append(('ECON_FALLBACK',i))
        return L4.choose4(sp,t,i,d,replace(r,chooser9=''),room,cash)
    best=min(rows); j=best[4]
    return (j,1,best[5]) if r.max_lots==1 else lab9.size_for(sp,t,i,j,r,room,cash)


def pick(sp,t,i,d,r,room,cash,meta,notes):
    if meta.get('match_reserve11'):
        legacy=L4.choose4(sp,t,i,d,replace(r,chooser9=''),room,cash)
        if legacy is None: return None
        room=min(room,L4.reserve(sp,legacy[2],legacy[1]))
    if r.mode11=='ECON':
        selected=econ_pick(sp,t,i,d,r,room,cash,meta,notes)
        near=lab9.contract_pick(sp,t,i,d,replace(r,chooser9='NEAREST'),room,cash)
        meta['economically_distinct11']=bool(selected and (near is None or selected[0]!=near[0]))
        return selected
    if 'pick11' in meta:
        return lab9.size_for(sp,t,i,int(meta['pick11']),r,room,cash)
    return lab9.choose9(sp,t,i,d,r,room,cash,{})


def progress(t,i,p,mode,margin):
    j=p['j']; k=p['decision_i']; A=p['dec_atr']; F=t.f[:,3]
    if mode=='FUTURES':
        if k<33 or i<3 or not np.isfinite(F[k-33:k+1]).all() or not np.isfinite([F[i],F[i-3],A]).all() or A<=0: return False
        scale=float(np.median(np.abs(F[k-29:k+1]-F[k-32:k-2])))/A
        return scale>0 and p['direction']*(F[i]-F[i-3])/A>margin*scale
    b0=bid_at(t,i-3,j) if i>=3 else None; b1=bid_at(t,i,j)
    if b0 is None or b1 is None: return False
    C=lab10.costs1(L4.spec_of(t),t,i,j)/L4.spec_of(t).lot
    return b1-b0>margin*C


def manage(sp,t,i,p,r,bid,row):
    reason,qty=lab10.decide10(sp,t,i,p,r,bid,row)
    if reason is not None: return reason,qty
    if r.mode11 in ('NET_RUNNER','PRICE_RUNNER') and p.get('runner'):
        keep,cap=r.p11
        if i-p.get('runner_start11',i)>=cap: return 'RUNNER_CAP11',p['open']
        if bid is not None:
            net=lab10.liq_net(sp,p,bid)
            p['net_peak11']=max(p.get('net_peak11',0.),net)
            if r.mode11=='NET_RUNNER' and p['net_peak11']>0 and net<=keep*p['net_peak11']:
                return 'NET_FLOOR11',p['open']
            if r.mode11=='PRICE_RUNNER' and bid<=keep*p['peak']: return 'PRICE_FLOOR11',p['open']
    if r.mode11=='PROGRESS':
        h,mode,margin,variant=r.p11
        if i-p['entry_i']>=h and not p.get('checkpoint11'):
            p['checkpoint11']=True
            good=progress(t,i,p,mode,margin)
            if variant=='RANDOM':
                rate=t.random_progress11[p['origin'].split(':')[0],h,mode,margin]
                good=coin('EXT11',t.day,p['decision_i'],h,mode,margin)<rate
            if variant!='NO_NET_CHECK': good=good and bid is not None and lab10.liq_net(sp,p,bid)>0
            p['extended11']=bool(good)
            if not good: return 'CHECKPOINT11',p['open']
    return None,qty


def on_close(t,i,p,s,cfg):
    if cfg.family=='EN133' and any(e.get('reason')=='TARGET' for e in p['events'] if e['side']=='SELL'):
        event=next(e for e in p['events'] if e.get('reason')=='TARGET')
        s['watch']=dict(fill=i,F=float(t.f[event['decision_i'],3]),d=p['direction'],A=p['dec_atr'])


def decision(t,i,cfg,s,budget,model=None,direct=None):
    x=cfg.settings; f=cfg.family; r=config_rule(cfg); meta={}; tag=cfg.base
    if direct is not None:
        return (int(direct[i]),r,meta,tag) if direct[i] else None
    d=0
    if f=='EN135':
        import learn11
        return learn11.choose(t,i,cfg,s,model)
    if f=='EN133' and x.get('reentry_control')!='NATIVE':
        w=s.get('watch'); control=x.get('reentry_control','')
        if w and control!='NONE' and 1<=i-w['fill']<=4:
            n=x['confirmation_bars']; F=t.f[:,3]
            ok=i>=n and np.isfinite(F[i-n+1:i+1]).all() and all(w['d']*(v-w['F'])>x['tolerance_atr']*w['A'] for v in F[i-n+1:i+1]) and w['d']*(F[i]-F[i-1])>0
            if control=='IMMEDIATE': ok=True
            if ok:
                r=replace(r,chooser9='NEAREST',admit9=False,max_lots=1,target=x['second_target'],hold=4)
                return w['d'],r,dict(bypass_cooldown11=True),'REENTRY11'
        if x.get('reentry_control')=='NONE' and s['closed']: return None
    if f=='EN134':
        ctl=x.get('reservation_control',''); early=x['early']; a=t.events132[3,3,False] if early=='EN132_LITERAL' else (t.sig11['B0'],{})
        late=int(t.sig11['B2'][i]); before=t.minute[i]<x['release']
        if ctl=='GREEDY': before=bool(a[0][i])
        if ctl=='LATE_ONLY': before=False
        if ctl=='EARLY_ONLY': before=True
        if before:
            d=int(a[0][i]); tag='EARLY11'
            if d:
                meta['early11']=ctl not in ('GREEDY','EARLY_ONLY')
                meta['early_budget11']=ctl not in ('NONE','GREEDY','EARLY_ONLY')
                if early=='EN132_LITERAL':
                    meta['pick11']=int(a[1][i]); r=replace(r,hold=8,admit9=False)
        else:
            d=late; tag='LATE11'
    elif f=='EN132':
        signal=x.get('signal_control','')
        if signal in ('B0','B1'):
            d=int(t.sig11[signal][i])
        else:
            a,m=t.events132[x['lookback'],x['friction_hurdle'],signal=='FUTURES_ONLY']; d=int(a[i])
            if d: meta['pick11']=int(m[i])
        if d and x.get('direction_control'):
            d=-d if x['direction_control']=='OPPOSITE' else (1 if coin('SIDE11',t.day,i,x['lookback'],x['friction_hurdle'])<.5 else -1)
            meta.pop('pick11',None)
    elif f=='EN129':
        key=('GATE',x['end'],x['calls'],x['puts'])
        if key not in t.sig11: t.sig11[key]=gate(t,x['end'],x['calls'],x['puts'])
        d=int(t.sig11[key][i])
    else:
        d=int(t.sig11[cfg.base][i])
    if not d: return None
    if x.get('match_reserve11'): meta['match_reserve11']=True
    if x.get('selector_control'): meta['selector_control']=x['selector_control']
    return d,r,meta,tag

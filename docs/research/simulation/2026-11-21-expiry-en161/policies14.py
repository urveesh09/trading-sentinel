"""Causal entry, lot sizing and management for the eighty frozen cells."""
from dataclasses import replace
from copy import deepcopy
import math,json,hashlib
import numpy as np
import round14
import families14 as F,policies13 as OLD,lab9,lab10
L4=OLD.L4

def key(c):return F.fingerprint(c)
def control(c):return c.settings.get('control','')
def breadth(t,c):
    x=c.settings;k=('BREADTH',x['lookback'],x['pairs'],x['agreement'],control(c)=='UNADJUSTED')
    if k in t.cache14:return t.cache14[k]
    out=np.zeros(t.n,np.int8);sp=L4.spec_of(t);at=int(np.searchsorted(t.minute,765));js=[]
    if at<t.n and np.isfinite(t.close[at]):
        K=round(t.close[at]/sp.step)*sp.step;lookup={(float(v),int(d)):j for j,(v,d) in enumerate(zip(t.strikes,t.kinds))};half=x['pairs']//2
        js=[(lookup.get((float(K+z*sp.step),1)),lookup.get((float(K+z*sp.step),-1))) for z in range(-half,half+1)]
    armed=True;missing=0;false=0
    if js and all(a is not None and b is not None for a,b in js):
        W=x['lookback']
        for i in range(max(at,W),t.n):
            if not 780<=t.minute[i]<870:continue
            values=[];votes=[];valid=True
            for a,b in js:
                old=t.q[i-W,[a,b],3];now=t.q[i,[a,b],3]
                if not np.isfinite([*old,*now]).all() or min(*old,*now)<=0:valid=False;break
                denom=float(old.sum());delta=now-old
                cost=sum((L4.ask_of(float(v))-L4.bid_of(float(v)))+(L4.fee(sp,float(v),sp.lot,True)+L4.fee(sp,float(v),sp.lot,False))/sp.lot for v in now)
                value=float(delta[0]-delta[1]);values.append(value/denom)
                if control(c)=='UNADJUSTED':
                    ca=delta[0]>cost/2;pa=delta[1]>cost/2;votes.append(1 if ca and not pa else -1 if pa and not ca else 0)
                else:votes.append(1 if value>cost else -1 if value<-cost else 0)
            if not valid or not np.isfinite(t.f[i-W:i+1,3]).all():missing+=1;d=0
            else:
                v=float(np.median(values));d=1 if v>0 else -1 if v<0 else 0
                if not d or sum(a==d for a in votes)/len(votes)<x['agreement'] or d*(t.f[i,3]-t.f[i-W,3])<=0:d=0
            if not d:
                false+=1
                if false>=2:armed=True
            else:
                false=0
                if armed:out[i]=d;armed=False
    else:missing=int(sum((t.minute>=780)&(t.minute<870)))
    t.notes14[str(k)]=dict(missing=missing,events=int(np.count_nonzero(out)));t.cache14[k]=out;return out

def crossing(t,c):
    x=c.settings;k=('CROSS',x['approach_noise'],x['premium_confirmation'],x['hold'],control(c))
    if k in t.cache14:return t.cache14[k]
    out=np.zeros(t.n,np.int8);meta={};sp=L4.spec_of(t);at=int(np.searchsorted(t.minute,780));lookup={(float(v),int(d)):j for j,(v,d) in enumerate(zip(t.strikes,t.kinds))}
    if at>=t.n or not np.isfinite(t.close[at]):t.cache14[k]=(out,meta);return out,meta
    K=round(t.close[at]/sp.step)*sp.step;contracts=[(lookup.get((float(K+d*z*sp.step),d)),d) for d in (1,-1) for z in range(3)];seen=set()
    for i in range(max(at+1,31),t.n):
        if t.minute[i]>=900:break
        choices=[]
        for j,d in contracts:
            if j is None or j in seen:continue
            noise=t.noise13[i];s=float(t.strikes[j]);basis=t.f[i-10:i,3]-t.close[i-10:i]
            if not np.isfinite([noise,t.close[i],t.close[i-1],t.f[i,3],t.f[i-1,3],*basis]).all() or noise<=0:continue
            band=x['approach_noise']*noise;B=float(np.median(basis));prev=d*(s-t.close[i-1]);cur=d*(s-t.close[i])
            if not (prev>band and cur<=band and d*(s-(t.f[i,3]-B))<=band):continue
            n=x['premium_confirmation'];prices=[L4.bid_of(float(v)) if np.isfinite(v) and v>0 else math.nan for v in t.q[i-n:i+1,j,3]]
            if control(c)!='NO_PREMIUM' and (not np.isfinite(prices).all() or not all(b>a for a,b in zip(prices,prices[1:]))):continue
            ask=L4.ask_of(float(t.q[i,j,3])) if np.isfinite(t.q[i,j,3]) else math.inf
            if L4.reserve(sp,ask,1)>1250 or not L4._avail(t,i,d):continue
            choices.append((abs(cur),s,j,d))
        if choices:
            _,_,j,d=min(choices);seen.add(j)
            if control(c)=='NATIVE_DIRECTION':
                d=int(t.base14['N'][i])
                if not d or d!=t.kinds[j]:continue
            if control(c)=='RANDOM_STRIKE':
                valid=[a for a,dd in contracts if a is not None and dd==d and np.isfinite(t.q[i,a,3]) and L4.reserve(sp,L4.ask_of(float(t.q[i,a,3])),1)<=1250]
                if valid:j=valid[int(OLD.P11.coin('STRIKE14',t.day,i)*len(valid))%len(valid)]
            out[i]=d;meta[i]=dict(forced_j14=int(j))
    t.cache14[k]=(out,meta);return out,meta

def signal(t,c):
    f=c.family;x=c.settings;ctl=control(c)
    if f=='EN165':
        if ctl in ('RANDOM','RANDOM_TIME'):return t.null14[key(c)]
        out=breadth(t,c).copy()
        if ctl=='FUTURE':
            for i in np.flatnonzero(out):out[i]=int(np.sign(t.f[i,3]-t.f[i-x['lookback'],3]))
        return out
    if f=='EN166':return crossing(t,c)[0]
    if f=='EN170' and x['entry_component']:return breadth(t,F.Config('COMP_ENTRY','EN165',dict(lookback=5,pairs=5,agreement=.8)))
    if f=='EN162':
        early=np.where((t.minute>=780)&(t.minute<870),t.base14['S'],0);late=np.where((t.minute>=870)&(t.minute<900),t.base14['N'],0)
        if ctl=='EARLY_ONLY':return early
        if ctl=='LATE_ONLY':return late
        return early+late
    out=t.base14.get(c.base,t.base14['N'])
    return np.where(t.minute<F.rule(c).end,out,0).astype(np.int8)

def decision(t,i,c,s,budget,model=None,direct=None):
    f=c.family;x=c.settings;r=F.rule(c);meta={}
    if f=='EN169' and s['closed']:
        if control(c) in ('BANK','KEEP') or s.get('replacement_examined14'):return None
        s['replacement_examined14']=True;p=s['closed'][-1]
        reason=next((e.get('reason') for e in reversed(p['events']) if e['side']=='SELL'),'')
        if reason!='TARGET' or p['net']<=0 or i<2:return None
        d=p['direction']
        if not np.isfinite([t.close[i],t.close[i-2],t.f[i,3],t.f[i-2,3]]).all() or min(d*(t.close[i]-t.close[i-2]),d*(t.f[i,3]-t.f[i-2,3]))<=0:return None
        strike=t.strikes[p['j']]+(0 if control(c)=='SAME_STRIKE' else d*x['OTM_offset']*L4.spec_of(t).step)
        js=np.flatnonzero((t.strikes==strike)&(t.kinds==d))
        if len(js)!=1:return None
        cap=min(x['replacement_reserve'],.5*p['net'])
        return d,replace(r,hold=x['hold'],target=2.,stop=.35,split=False),dict(forced_j14=int(js[0]),room_cap14=cap,replacement14=True,bypass_cooldown11=True),'REPLACEMENT14'
    d=int(direct[i] if direct is not None else signal(t,c)[i])
    if not d:return None
    if f=='EN162':
        early=t.minute[i]<870
        if early and control(c)!='SHARED' and s['intents']>=1:return None
        if early:r=F.rule(F.Config('EARLY','REF',{},'S'))
        else:r=replace(r,max_lots=1)
        meta['sleeve14']='EARLY' if early else 'LATE'
    if f=='EN166':meta.update(crossing(t,c)[1].get(i,{}))
    return d,r,meta,c.base

def entry_room(t,i,c,s,room,budget,meta):
    if c.family=='EN162' and control(c)!='SHARED':
        early=t.minute[i]<870;allocation=1250. if control(c)=='EQUAL' else c.settings['early_budget']
        if not early:allocation=2500-allocation
        used=sum(max(0.,-p['net']) for p in s['closed'] if p.get('meta14',{}).get('sleeve14')==('EARLY' if early else 'LATE'))
        room=min(room,max(0,allocation*budget/2500-used))
    return min(room,meta.get('room_cap14',room))

def sizing_parameters(c):
    x=c.settings;f=c.family
    if f=='EN164':return x['planned_loss'],x['residual_quantile'],x['barrier_padding_ATR'],True
    if f=='EN170' and x['risk_component']:return 450.,.9,0.,True
    if f=='EN167' and control(c)!='NATIVE_SIZE':return 450.,.9,0.,False
    if c.base=='N_RISK450':return 450.,.9,0.,False
    return None

def pick(sp,t,i,d,r,room,cash,meta,notes,c):
    if 'forced_j14' in meta:
        j=meta['forced_j14'];v=t.q[i,j,3]
        if not np.isfinite(v) or v<=0:return None
        limit=L4.E.down(L4.ask_of(float(v))*(1+r.chase))
        if L4.reserve(sp,limit,1)>min(room,cash):return None
        result=(j,1,limit)
    else:result=OLD.P11.pick(sp,t,i,d,r,room,cash,meta,notes)
    if result is None:return None
    j,n,limit=result
    if c.family=='EN162' and t.minute[i]>=870 and c.settings['late_confirmation']=='PAYOFF_AGREES':
        p=t.q[i-2:i+1,j,3]
        if not np.isfinite(p).all() or not np.isfinite(t.f[i-2:i+1,3]).all() or L4.bid_of(float(p[-1]))<=L4.bid_of(float(p[0])) or d*(t.f[i,3]-t.f[i-2,3])<=0:return None
    ctl=control(c)
    if c.family=='EN164' and ctl in ('NATIVE','ONE'):return j,n,limit
    if c.family=='EN164' and ctl in ('HALF','QUARTER'):
        fraction=.5 if ctl=='HALF' else .25
        n=int(n*fraction)
        if n<1:return None
    spec=sizing_parameters(c)
    if spec and ctl not in ('HALF','QUARTER'):
        risk,q,padding,struct=spec;v=float(t.q[i,j,3]);per=r.stop*v
        fit=OLD.response(t,i,j)
        if struct and ctl!='STOP_ONLY':
            if fit is None:
                n=min(n,1);notes.append(('NO_FIT14',i))
            else:
                a,b,_=fit;X=np.diff(t.f[i-21:i,3]);y=np.diff(t.q[i-21:i,j,3]);res=abs(y-a-b*X)
                dist=t.features[r.look][i,4]*(r.underlying_stop+padding)
                per=max(per,abs(b)*dist+float(np.quantile(res,q)))
        ok=0
        for z in range(1,n+1):
            fees=L4.fee(sp,limit,z*sp.lot,True)+L4.fee(sp,limit,z*sp.lot,False)
            if z*sp.lot*per+fees<=risk:ok=z
        if not ok:return None
        meta['planned_loss14']=risk;meta['projected_loss14']=round(ok*sp.lot*per+L4.fee(sp,limit,ok*sp.lot,True)+L4.fee(sp,limit,ok*sp.lot,False),2);n=ok
    return j,n,limit

def open_parent(t,i,p,c):
    OLD.open_parent(t,i,p,c);p['mechanisms14']=[]
    if c.family=='EN162' and p.get('meta14',{}).get('sleeve14')=='EARLY':
        # Same explicit S entry AND its banker management, not just S's signal.
        p['rule11']=dict(__import__('dataclasses').asdict(F.rule(F.Config('EARLY','REF',{},'S'))))
    p['risk0_14']=p['reserve'];p['funded14']=False

def after_sell(t,i,p,s,c,order,n,px):
    if order['reason']=='RECOVER14':
        p['recover_intent14']=True
        receipts=sum(e['price']*e['lots']*L4.spec_of(t).lot-e['fees'] for e in p['events'] if e['side']=='SELL')
        cover=p.get('recovery_needed14',0.)
        if receipts>=cover-.005 and p['open']>0:
            p['funded14']=True;p['runner']=True;p['runner_start11']=i
            r=F.rule(c);p['stop']=max(p['stop'],round(p['entry']*r.runner_floor,2),round(p['peak']*r.runner_keep,2))

def after_close(t,i,p,s,c):pass

def features(t,i,p):
    fit=p.get('fit13');res=(float(t.q[i,p['j'],3])-p['mid_entry13']-(fit[0]*(i-p['entry_i'])+fit[1]*(t.f[i,3]-p['future_entry13']))) if fit and np.isfinite([t.q[i,p['j'],3],t.f[i,3]]).all() else 0.
    bid=OLD.P11.bid_at(t,i,p['j']);net=lab10.liq_net(L4.spec_of(t),p,bid) if bid is not None else -p['reserve']
    return [p['direction']*(t.f[i,3]-p['dec_fut'])/max(p['dec_atr'],.05),float(i-p['entry_i']),net/p['reserve'],max(0,p['peak']-p['entry'])/p['entry']-max(0,net/p['reserve']),res/max(p['entry'],.05)]

def manage(sp,t,i,p,r,bid,row,c,model=None):
    f=c.family;x=c.settings;ctl=control(c);age=i-p['entry_i'];mode=f
    if f=='EN170':mode='EN161' if x['tail_component'] else 'REF';x=dict(trigger_multiple=2.5,recovered_fraction=1.,maximum_age=40)
    if f=='EN169' and p.get('meta14',{}).get('replacement14'):mode='REF'
    if f=='EN169' and ctl=='KEEP':
        # Keep original one lot at trigger, with the SAME longer age as replacement.
        mode='KEEP14'
    if f=='EN165' and ctl=='NATIVE_EXITS':r=replace(r,hold=8,split=True)
    if mode not in ('EN161','EN163','EN168','KEEP14'):return OLD.P11.manage(sp,t,i,p,r,bid,row)
    if mode=='EN163' and ctl=='BANK':return OLD.P11.manage(sp,t,i,p,r,bid,row)
    if mode=='EN168' and p.get('forced_action14')=='BANK':return 'MODEL_BANK14',p['open']
    if mode=='EN161' and ctl=='ORIGINAL':return OLD.P11.manage(sp,t,i,p,replace(r,target=x['trigger_multiple']-1),bid,row)
    # Native hard/structural/trailing/flat exits retain priority. Only target and
    # time are delayed here; positive floors are order intents, never fill promises.
    rr=replace(r,target=1e9,hold=100000)
    if mode=='EN163' and p.get('armed14'):rr=replace(rr,arm=1e9,lock_arm=0.)
    reason,qty=OLD.P11.manage(sp,t,i,p,rr,bid,row)
    if reason:return reason,qty
    if bid is None:return None,p['open']
    value=lab10.liq_net(sp,p,bid)
    why=None;qty=p['open']
    if mode=='EN161':
        if ctl=='LONG':
            if age>=x['maximum_age']:why='LONG_CAP14'
        elif p.get('funded14'):
            if age>=x['maximum_age']:why='RUNNER_CAP14'
        elif p.get('recover_intent14'):why='RECOVERY_SHORTFALL14'
        elif bid>=p['entry']*x['trigger_multiple']:
            if ctl=='BANK':why='BANK_ALL14'
            else:
                buyfees=sum(e['fees'] for e in p['events'] if e['side']=='BUY');need=x['recovered_fraction']*(p['entry']*p['lots']*sp.lot+buyfees)
                sold=next((z for z in range(1,p['open']+1) if bid*z*sp.lot-L4.fee(sp,bid,z*sp.lot,False)>=need),p['open'])
                p['recovery_needed14']=need;qty=sold;why='RECOVER14' if sold<p['open'] else 'BANK_ALL14'
        elif age>=r.hold:why='TIME'
    elif mode=='EN163':
        if ctl=='LONG':p['armed14']=True
        elif value>=x['arm_net_R']*p['risk0_14']:p['armed14']=True
        if p.get('armed14'):
            p['net_peak14']=max(value,p.get('net_peak14',value));floor=x['floor_net_R']*p['risk0_14']
            if ctl=='PREMIUM':hit=bid<=p['entry']*(1+x['floor_net_R'])
            elif ctl=='PEAK':hit=value<.85*p['net_peak14']
            else:hit=value<floor
            if ctl!='LONG' and hit:why='NET_FLOOR14'
            elif age>=x['maximum_age']:why='ARMED_CAP14'
        elif bid>=2*p['entry']:why='TARGET'
        elif age>=r.hold:why='TIME'
    elif mode in ('EN168','KEEP14'):
        trigger=age>=8 or bid>=2*p['entry']
        if mode=='KEEP14':
            if trigger:p['model_decided14']=True;p['action14']='CONTINUE'
        elif trigger and not p.get('model_decided14'):
            obs=dict(i=i,parent=deepcopy(p),x=features(t,i,p))
            if model is not None:model.observe(obs)
            if ctl=='BANK':action='BANK'
            elif ctl=='CONTINUE':action='CONTINUE'
            else:action=model.choose(obs['x']) if model is not None else 'BANK'
            p['model_decided14']=True;p['action14']=action
        if p.get('model_decided14'):
            if p['action14']=='BANK':why='MODEL_BANK14'
            elif age>=x.get('continuation_age',x.get('hold',24)):why='MODEL_CAP14'
    if why and why not in ('TIME','TARGET'):p['mechanisms14'].append(dict(i=i,reason=why))
    return why,qty

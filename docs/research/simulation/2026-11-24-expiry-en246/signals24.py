"""Causal episode policies. Every decision uses completed observations only."""
from dataclasses import replace
import math
import numpy as np
import round24 as V
import clock24 as C
import data24 as D
import families24 as F
import signals22 as G
import plans23 as P23
CONTROL_CAL={}

def thin(t,key,i):
    label='NATIVE' if C.native(t) else 'MINUTE_'+t.und
    p=CONTROL_CAL.get(label,{}).get(key)
    return p is not None and G.coin('MATCHED_THIN24',label,key,t.day,int(i))<p

def cache(t):
    if not hasattr(t,'cache24'):t.cache24={}
    return t.cache24

def grid(t,poll=5,start=780,end=900):
    sec=np.rint(t.minute*60).astype(int)
    return np.flatnonzero((sec>=start*60)&(sec<end*60)&((sec%poll)==0))

def sample_step(t):return 5 if C.native(t) else 60
def val(a,i):return float(a[i]) if i is not None and np.isfinite(a[i]) else None

def feature(t,i,W=10):
    step=sample_step(t);key=('FEATURE',int(i),W)
    if key in cache(t):return cache(t)[key]
    a=C.at(t,i,W);dx=None if a is None else val(t.close,i)-val(t.close,a) if val(t.close,i) is not None and val(t.close,a) is not None else None
    df=None if a is None else val(t.f[:,3],i)-val(t.f[:,3],a) if val(t.f[:,3],i) is not None and val(t.f[:,3],a) is not None else None
    er=C.efficiency(t,i,W,step=step)
    sx=C.rms(t,i,300 if C.native(t) else 1200,step)
    sf=C.rms(t,i,300 if C.native(t) else 1200,step,values=t.f[:,3],ages=getattr(t,'fage24',None))
    if C.native(t):
        m=t.minute_tape24;k=int(np.searchsorted(m.minute*60+1,t.seconds24[i],side='right')-1)
        sn=None if k<0 else val(G.sig(m)[0],k)
    else:sn=val(G.sig(t)[0],i)
    z=dict(dx=dx,df=df,er=er,sx=sx,sf=sf,sn=sn)
    cache(t)[key]=z;return z

def directed(z,need_future=True):
    if z['dx'] is None or z['dx']==0:return 0
    d=int(np.sign(z['dx']))
    return d if not need_future or z['df'] is not None and d*z['df']>0 else 0

def impulse(t,poll=5,start=780,end=900,need_future=True):
    key=('IMPULSE',poll,start,end,need_future)
    if key in cache(t):return cache(t)[key]
    out={};g=[0.,0.,0.,0.];block=-1e9;step=sample_step(t)
    for i in grid(t,poll if C.native(t) else 60,start,end):
        k=C.at(t,i,step/60);z=feature(t,i);now=C.seconds(t,i)
        if k is None or z['sx'] is None or val(t.close,i) is None or val(t.close,k) is None or need_future and (z['sf'] is None or val(t.f[:,3],i) is None or val(t.f[:,3],k) is None):
            g=[0.,0.,0.,0.];continue
        x=(t.close[i]-t.close[k])/z['sx'];f=(t.f[i,3]-t.f[k,3])/z['sf'] if need_future else x
        g=[max(0,g[0]+x-.25),max(0,g[1]-x-.25),max(0,g[2]+f-.25),max(0,g[3]-f-.25)]
        if now<block:continue
        up=g[0]>=3 and g[2]>=3;dn=g[1]>=3 and g[3]>=3
        if up==dn:continue
        out[int(i)]=1 if up else -1;g=[0.,0.,0.,0.];block=now+(60 if C.native(t) else 300)
    cache(t)[key]=out;return out

def trend(t,W=10,age=300,need_future=True,poll=5,start=780,end=900,no_context=False,native_context=False):
    key=('TREND24',W,age,need_future,poll,start,end,no_context,native_context)
    if key in cache(t):return cache(t)[key]
    episodes={};direction=0;born=None;weak=None;out={};seq=0
    events=impulse(t,poll,start,end,need_future)
    for i in grid(t,poll if C.native(t) else 60,start,end):
        z=dict(feature(t,i,W));now=C.seconds(t,i)
        if C.native(t) and not native_context:
            m=t.minute_tape24;k=int(np.searchsorted(m.minute*60+1,t.seconds24[i],side='right')-1)
            z['er']=G.er(m,k,W) if k>=W else None
            z['dx']=float(m.close[k]-m.close[k-W]) if k>=W and np.isfinite([m.close[k],m.close[k-W]]).all() else None
            z['df']=float(m.f[k,3]-m.f[k-W,3]) if k>=W and np.isfinite([m.f[k,3],m.f[k-W,3]]).all() else None
        d=directed(z,need_future)
        if z['er'] is None or d==0:
            direction=0;born=None;weak=None;continue
        if direction and (d!=direction or z['er']<.35):
            if weak is None:weak=now
            if d!=direction or now-weak>=30:direction=0;born=None
        else:weak=None
        if z['er']>.55 and direction==0:
            direction=d;born=now;seq+=1
        if direction:episodes[int(i)]=dict(d=direction,born=born,episode=seq,er=float(z['er']))
        if i in events and (no_context or direction==events[i] and (age is None or now-born<=age)):
            out[int(i)]=dict(d=events[i],born=born if born is not None else now,episode=seq,er=float(z['er']))
    cache(t)[key]=(out,episodes);return out,episodes

def state246(t,x,ctl=''):
    m=t.minute_tape24 if C.native(t) else t;cu=G.cusum(m,3,.25);state=G.router_states(m,.6,.1)
    out={};stored=0;last=None;switch=0;count=0
    for i in range(m.n):
        if not 780<=m.minute[i]<900:continue
        e=G.er(m,i,10);dx=m.close[i]-m.close[i-10] if i>=10 else math.nan;df=m.f[i,3]-m.f[i-10,3] if i>=10 else math.nan
        raw=bool(e is not None and e>.7 and np.isfinite([dx,df]).all() and dx*df>0)
        d=int(np.sign(dx)) if raw else 0;now=C.seconds(m,i)
        if last is not None and now-last>x['ttl']:stored=0;last=None;switch=0;count=0
        if raw:
            if d==switch:count+=1
            else:switch=d;count=1
            if not stored and (x['policy']!='EXPLICIT_SWITCH' or count>=2):stored=d;last=now
            elif d==stored:last=now
            elif x['policy']=='EXPLICIT_SWITCH' and count>=2:stored=d;last=now
        else:switch=0;count=0
        if state.get(i)!='TREND' or i not in cu:continue
        dd=cu[i]
        if ctl=='OLD_STATE':keep=True
        elif ctl=='RAW_ONLY':keep=raw and dd==d
        else:
            keep=last is not None and now-last<=x['ttl']
            keep=keep and (np.isfinite([dx,df]).all() and dd*dx>0 and dd*df>0 if x['policy']=='CURRENT_MATCH' else dd==stored)
        if keep:
            j=int(m.minute[i]*60+1-2-33300) if C.native(t) else i
            if 0<=j<t.n:out[int(j)]=dict(d=dd,episode=int(i),born=last,state_side=stored,evidence_age=None if last is None else now-last)
    return out

def compression(t,x,ctl=''):
    out={};ep=None;block=0;step=sample_step(t)
    for i in grid(t,step):
        z=feature(t,i);now=C.seconds(t,i)
        if z['sx'] is None or val(t.close,i) is None or val(t.f[:,3],i) is None:ep=None;continue
        if ep is None:
            if now<block:continue
            k2=C.indices(t,i,120,step,True);k10=C.indices(t,i,600,step,True)
            a=C.valid_window(t.close,k2,step);b=C.valid_window(t.close,k10,step)
            ff=C.valid_window(t.f[:,3],k2,step)
            if a is None or b is None or ff is None:continue
            ra=float(np.sqrt(np.mean(np.diff(a)**2)));rb=float(np.sqrt(np.mean(np.diff(b)**2)))
            if not rb or ctl!='NO_COMPRESSION' and ra/rb>=x['ratio']:continue
            dx=1 if t.close[i]>max(a) and t.f[i,3]>max(ff) else -1 if t.close[i]<min(a) and t.f[i,3]<min(ff) else 0
            if not dx:continue
            ep=dict(d=dx,bX=float(max(a) if dx>0 else min(a)),bF=float(max(ff) if dx>0 else min(ff)),born=now,sig=z['sx'])
            if ctl=='FIRST':out[int(i)]=dict(ep,episode=now);ep=None;block=now+60
            continue
        d=ep['d'];extension=d*(t.close[i]-ep['bX']);good=extension>0 and d*(t.f[i,3]-ep['bF'])>0
        if not good and ctl!='WAIT':ep=None;block=now+60;continue
        if now-ep['born']>120:ep=None;block=now+60;continue
        if now-ep['born']>=x['accept'] and .5*ep['sig']<=extension<=2*ep['sig']:
            out[int(i)]=dict(ep,episode=ep['born']);ep=None;block=now+60
    return out

def pullback(t,x,ctl=''):
    start,contexts=trend(t);out={};ep=None;seen=set()
    for i in grid(t,sample_step(t)):
        now=C.seconds(t,i);z=feature(t,i);ctx=contexts.get(int(i))
        if i in start and start[i]['episode'] not in seen:
            d=start[i]['d'];ep=dict(d=d,onset=float(t.close[i]),extreme=float(t.close[i]),born=now,phase='IMPULSE',episode=start[i]['episode'],sig=z['sx'],cross=None)
            seen.add(start[i]['episode'])
            if ctl=='FIRST':out[int(i)]=dict(ep);ep=None;continue
        if not ep or z['sx'] is None or ctx is None or ctx['d']!=ep['d']:continue
        d=ep['d'];v=t.close[i]
        if ctl.startswith('WAIT'):
            if now-ep['born']>=int(ctl[4:]):out[int(i)]=dict(ep);ep=None
            continue
        if d*(v-ep['extreme'])>0:ep['extreme']=float(v)
        excursion=d*(ep['extreme']-ep['onset']);retr=d*(ep['extreme']-v)
        if excursion<2*ep['sig']:continue
        if ctl!='NO_HOLD' and d*(v-ep['onset'])<=0 or retr>x['depth']*excursion or now-ep['born']>180:ep=None;continue
        if retr>=.5*ep['sig'] and ep['cross'] is None:ep['cross']=now
        if ep['cross'] is None or now-ep['cross']<5:continue
        ks=C.indices(t,i,15,sample_step(t),True);a=C.valid_window(t.close,ks,sample_step(t))
        target=ep['onset']+d*2*ep['sig'] if x['reclaim']=='BREAK_LEVEL' else float(max(a) if d>0 else min(a)) if a is not None else None
        if target is not None and d*(v-target)>0:out[int(i)]=dict(ep);ep=None
    return out

def reversal(t,x,ctl=''):
    start,_=trend(t);out={};ep=None;seen=set()
    for i in grid(t,sample_step(t)):
        now=C.seconds(t,i);z=feature(t,i);v=val(t.close,i)
        if i in start and start[i]['episode'] not in seen and v is not None and z['sn'] is not None:
            ep=dict(d=start[i]['d'],onset=v,extreme=v,born=now,sig=z['sn'],candidate=None,episode=start[i]['episode']);seen.add(start[i]['episode'])
        if not ep or v is None:continue
        d=ep['d']
        if d*(v-ep['extreme'])>0:ep['extreme']=v;ep['candidate']=None
        if d*(ep['extreme']-ep['onset'])<2*ep['sig']:continue
        if ctl=='BLIND_FADE' and i in impulse(t):out[int(i)]=dict(ep,d=-d);ep=None;continue
        a=C.valid_window(t.close,C.indices(t,i,120,sample_step(t),True),sample_step(t))
        if a is None:continue
        if ep['candidate'] is None and d*(ep['extreme']-v)>=x['distance']*ep['sig'] and d*(v-(max(a)+min(a))/2)<0:
            ep['candidate']=dict(at=now,mid=float((max(a)+min(a))/2),since=None)
        q=ep['candidate']
        if q is None:continue
        k=C.at(t,i,.5)
        valid=k is not None and np.isfinite([t.close[k],t.f[k,3],t.f[i,3]]).all() and min(-d*(v-t.close[k]),-d*(t.f[i,3]-t.f[k,3]))>0 and -d*(v-q['mid'])>0
        if not valid:q['since']=None
        elif q['since'] is None:q['since']=now
        accept=0 if ctl=='NO_CONFIRM' else x['accept']
        if valid and now-q['since']>=accept:
            dd=d if ctl=='CONTINUATION' else (1 if G.coin('REVERSE24',t.day,int(i))<.5 else -1) if ctl=='RANDOM' else -d
            out[int(i)]=dict(ep,d=dd);ep=None
        elif now-q['at']>60:ep=None
    return out

def option_response(t,i,d,W=60,hurdle=1,ctl='',age=5):
    k=C.at(t,i,W/60)
    if k is None or not np.isfinite(t.close[i]):return False,None
    sp=V.L4.spec_of(t);atm=round(float(t.close[i])/sp.step)*sp.step
    cols={(float(K),int(side)):j for j,(K,side) in enumerate(zip(t.strikes,t.kinds))};cs=[];ps=[]
    for off in (-1,0,1):
        if (atm+off*sp.step,1) not in cols or (atm+off*sp.step,-1) not in cols:continue
        c,p=cols[atm+off*sp.step,1],cols[atm+off*sp.step,-1]
        if C.native(t) and max(t.qage24[i,c],t.qage24[i,p],t.qage24[k,c],t.qage24[k,p])>age:continue
        v=t.q[[k,i]][:,[c,p],3]
        if not np.isfinite(v).all() or np.any(v<=0):continue
        cs.append(float(np.log(v[1,0]/v[0,0])));ps.append(float(np.log(v[1,1]/v[0,1])))
    if len(cs)<2:return False,None
    dr=(float(np.median(cs))-float(np.median(ps)))/2;vr=(float(np.median(cs))+float(np.median(ps)))/2
    pl=make(t,i,d,'RESPONSE24')
    picked=None if pl is None else D.original_pick(t,i,pl,2500,30000)
    if picked is None:return False,dict(pairs=len(cs),D=dr,V=vr,why='NO_CONTRACT')
    j=picked['j'];price=float(t.q[i,j,3]);bid=V.L4.bid_of(price);ask=V.L4.ask_of(price)
    frac=(ask-bid+(V.L4.fee(sp,ask,sp.lot,True)+V.L4.fee(sp,bid,sp.lot,False))/sp.lot)/ask
    if ctl=='SINGLE':
        old=t.q[k,j,3];dr=float(np.log(price/old)) if np.isfinite(old) and old>0 else 0
    if ctl=='COMMON_REPRICE':return vr>hurdle*frac,dict(pairs=len(cs),D=dr,V=vr,cost=frac)
    if ctl=='LEAVE_TRADED_OUT':
        # Leave the selected strike out using a fresh fixed paired basket, never merely its option kind.
        vals=[]
        for off in (-1,0,1):
            K=atm+off*sp.step
            if K==t.strikes[j] or (K,1) not in cols or (K,-1) not in cols:continue
            c,p=cols[K,1],cols[K,-1];v=t.q[[k,i]][:,[c,p],3]
            if np.isfinite(v).all() and np.all(v>0):vals.append((math.log(v[1,0]/v[0,0])-math.log(v[1,1]/v[0,1]))/2)
        if len(vals)<2:return False,None
        dr=float(np.median(vals))
    return d*dr>hurdle*frac,dict(pairs=len(cs),D=dr,V=vr,cost=frac)

def info_events(t,info,age,ctl=''):
    v=D.feature_view(t,age);ev,_=trend(v,need_future=info=='INDEX_FUTURES');out={}
    for i,z in ev.items():
        if C.native(v) and (v.xage24[i]>age or info=='INDEX_FUTURES' and v.fage24[i]>age):continue
        if info=='INDEX_OPTIONS' and not option_response(v,i,z['d'],age=age)[0]:continue
        if ctl=='COMMON_INPUTS' and C.native(v) and (v.fage24[i]>age or not option_response(v,i,z['d'],age=age)[0]):continue
        if ctl=='RANDOM_THIN' and not thin(t,f'251|{info}|{age}',i):continue
        out[i]=z
    return out

def oi_agree(t,i,d,rep,ctl=''):
    # Exactly EN87's OI components/sign convention for CHANGE; window explicitly3min here.
    sp=V.L4.spec_of(t);k=C.at(t,i,3)
    if k is None or t.und!='NIFTY' or not np.isfinite(t.close[i]):return None
    atm=round(t.close[i]/sp.step)*sp.step;lookup={(K,side):j for j,(K,side) in enumerate(zip(t.strikes,t.kinds))}
    plan=make(t,i,d,'OI24');pick=None if plan is None else D.original_pick(t,i,plan,2500,30000)
    if pick is None:return None
    traded=t.strikes[pick['j']];num=den=0.;pairs=0
    for off in (-2,-1,0,1,2):
        if atm+off*sp.step==traded:continue
        if (atm+off*sp.step,1) not in lookup or (atm+off*sp.step,-1) not in lookup:continue
        c,p=lookup[atm+off*sp.step,1],lookup[atm+off*sp.step,-1]
        a,b,cc,dd=t.oi8[k,c],t.oi8[k,p],t.oi8[i,c],t.oi8[i,p]
        if not np.isfinite([a,b,cc,dd]).all():continue
        pairs+=1
        if rep=='LEVEL':num+=dd-cc;den+=dd+cc
        else:num+=max(a-cc,0)-max(b-dd,0)+max(dd-b,0)-max(cc-a,0);den+=a+b
    if pairs<3 or den<=0:return None
    score=num/den
    return d*score*( -1 if ctl=='OPPOSITE_OI' else 1)>0

def frozen_oi(t,i,d):
    import families9,signals9
    m=t.minute_tape24 if C.native(t) else t
    k=int(np.searchsorted(m.minute*60+1,t.seconds24[i],side='right')-1) if C.native(t) else i
    if k<0:return False
    score=m.S9[families9.skey(signals9.REF_REP)][k];q=m.q9['REF']
    return np.isfinite([score,q]).all() and d*score>q

def make(t,i,d,label,exit_='LEASE',**meta):
    if not np.isfinite(t.close[i]):return None
    template=P23.LATE[t.und] if exit_=='LEASE' else G.TEMPLATE[t.und];r=template['rule']
    atr=t.features[r.look][i,4]
    if not np.isfinite(atr) or atr<=0:return None
    return dict(i=int(i),d=int(d),r=r,meta=dict(template['meta'],entry22=label,**meta),tag=template['tag'],
                atr=float(atr),parent='LEASE',mult=1.,raw22=True)

def mapped_reference(t,s):
    if not C.native(t):return P23.planmap(t,s)
    m=t.minute_tape24;pm=P23.planmap(m,s);out={}
    for i,p in pm.items():
        k=int(m.minute[i]*60+1-2-33300)
        if 0<=k<t.n:out[k]=dict(p,i=k,minute_reference24=int(i))
    return out

def events(t,c):
    f,x,z=c.family,c.x,c.control
    if f==246:return state246(t,x,z)
    if f==247:return trend(t,x['W'],None if z=='NO_AGE' else x['age'],no_context=z=='NO_CONTEXT',native_context=z=='NATIVE_CONTEXT')[0]
    if f==248:return compression(t,x,z)
    if f==249:return pullback(t,x,z)
    if f==250:return reversal(t,x,z)
    if f==251:return info_events(t,x['info'],x['age'],z)
    if f==252:
        return {i:dict(e,response24=rs) for i,e in trend(t)[0].items()
                for ok,rs in [option_response(t,i,e['d'],x['W'],x['hurdle'],z)] if z=='NO_OPTION' or ok}
    if f==256:return trend(t,start=x['start'] if z!='AFTERNOON' else 780,end=x['end'])[0]
    if f==257:
        return {i:e for i,e in trend(t)[0].items() if z=='NO_OI' or x['affected']=='CALLS' and e['d']<0 or x['affected']=='PUTS' and e['d']>0
                or (thin(t,f"257|{x['affected']}|{x['rep']}",i) if z=='RANDOM_THIN' else frozen_oi(t,i,e['d']) if z=='FROZEN_OI' else oi_agree(t,i,e['d'],x['rep'],z))}
    return trend(t,poll=x.get('poll',5))[0]

def planmap(t,c):
    s=F.settings(c);key=('PLANMAP',F.signature(c))
    if key in cache(t):return cache(t)[key]
    if c.family==0:out=mapped_reference(t,s)
    elif c.family in (253,254) and c.control!='NEW_ENTRIES':out={i:dict(p) for i,p in D.parent_plans(t).items()}
    elif c.family==260 and not c.x['stream'] or c.family==255 and c.control=='PARENT_ONLY':out={i:dict(p) for i,p in D.parent_plans(t).items()}
    else:
        ev=events(t,c);out={}
        for i,e in ev.items():
            d=e['d']
            if c.control=='OPPOSITE':d=-d
            if c.control=='RANDOM':d=1 if G.coin('SIDE24',t.day,i)<.5 else -1
            p=make(t,i,d,c.id,'EARLY' if c.control=='EARLY' else 'LEASE',evidence24=e)
            if p is not None:out[i]=p
        if c.family in (255,260):
            out={i:dict(p,stream22='N') for i,p in out.items()}
            if c.control!='NEW_ONLY':out.update({i:dict(p,stream22='P') for i,p in D.parent_plans(t).items()})
    cache(t)[key]=out;return out

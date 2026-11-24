"""Native second observations and causal completed-minute reference bridge; no providers."""
from copy import copy
from datetime import datetime,timedelta
from pathlib import Path
from types import SimpleNamespace
import hashlib,json,sqlite3
import numpy as np
import round24 as V
import clock24 as C

DB=V.HERE.parent/'2026-11-24-expiry-en246-review/_local/candles-1second.sqlite'
META=V.HERE.parent/'2026-11-24-expiry-en246-review/archive24.json'
RESERVED={('NIFTY','2026-11-23'),('SENSEX','2026-11-19')}
NATIVE={};OLD=None

def old():
    global OLD
    if OLD is None:OLD=V.OLD.load()[0]
    return OLD

def asof(a,age):
    """Last completed observed OHLC only; age is since interval end, including one second receipt lag."""
    out=np.full_like(a,np.nan);ages=np.full(a.shape[0],np.inf)
    good=np.isfinite(a[:,3]);ix=np.maximum.accumulate(np.where(good,np.arange(len(a)),-1000000))
    ages=np.arange(len(a))-ix+1;valid=(ix>=0)&(ages<=age)
    out[valid]=a[ix[valid]]
    return out,ages

def aggregate(a,width=60):
    n=len(a)//width;out=np.full((n,a.shape[1]),np.nan)
    for k in range(n):
        rows=a[k*width:(k+1)*width];good=np.isfinite(rows[:,:4]).all(axis=1)
        if not good.any():continue
        z=rows[good];out[k,:4]=[z[0,0],np.max(z[:,1]),np.min(z[:,2]),z[-1,3]]
        if a.shape[1]>4:out[k,4]=np.sum(z[:,4])
    return out

def prepare_minute(t):
    """Exact frozen feature/parent pipeline, OI threshold from earlier old sessions only."""
    import data8,signals9,families9,families10,policies11,data13,data15,policies12,prefix14
    import families14
    L7=data8.L7
    t.e03=signals9.e03_dirs(t,L7.E03_ENV);t.e032=signals9.e03_dirs(t,L7.E032)
    t.frame8={'components':data8.oi_series(t)}
    rep=signals9.REF_REP
    S=signals9.rep_series(t,rep) if t.und=='NIFTY' else np.full(t.n,np.nan)
    h=signals9.Threshold(20,80)
    for prev in old()[t.und]:
        if prev.day>=t.day:break
        h.update(prev,prev.S9[families9.skey(rep)])
    # Forward reference history is chronological and deterministic, not dependent on cache load order.
    meta=V.read(META)
    earlier=sorted(s['identity']['date'] for s in meta['sessions'] if s['identity']['name']==t.und
                   and s['identity']['date']<t.day and s['identity']['option_expiry']==s['identity']['date']
                   and s['identity']['request_windows_complete'])
    for date in earlier:
        p=load_native(t.und,date).minute_tape24
        h.update(p,p.S9[families9.skey(rep)])
    t.S9={families9.skey(rep):S};t.q9={'REF':h.value()}
    t.sig11={'B0':families10.en87_dirs(t),'B1':families10.e03w(t,870)}
    t.sig11['B2']=policies11.gate(t,900,'REQUIRE_AGREEMENT','NONE')
    t.signals12={};t.innovation12={};t.sec12={};t.active_second12=False
    data13.attach(t)
    t.cache14={};t.events14={};t.notes14={}
    t.base14={'N':prefix14.signal_for_prefix(t,families14.native()),'S':t.base13['S'],'B1':t.base13['B1']}
    data15.attach(t);t.cache16={};t.null16={};t.cache17={};t.null17={};t.sess22=999
    return t

def load_native(und,day,allow_reserved=False):
    key=und,day
    if key in RESERVED and not allow_reserved:raise ValueError('Reserved outcome requires committed score authorization')
    if key in NATIVE:return NATIVE[key]
    meta=V.read(META);s=next(s['identity'] for s in meta['sessions'] if s['identity']['name']==und and s['identity']['date']==day)
    if s['option_expiry']!=day:raise ValueError('NOT_APPLICABLE: not expiry day')
    with sqlite3.connect(DB.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as con:
        rows=con.execute("SELECT kind,expiry,strike,opt,datetime,open,high,low,close,volume,oi FROM candles WHERE underlying=? AND substr(datetime,1,10)=? AND interval='1second' ORDER BY datetime",(und,day)).fetchall()
    contract=meta['contracts'][f'contracts-{und}-{day}.json']
    cols=sorted((float(k),1 if opt=='CE' else -1) for k in contract['strikes'] for opt in contract['rights'])
    lookup={v:j for j,v in enumerate(cols)};n=22500
    x=np.full((n,4),np.nan);fu=np.full((n,4),np.nan);q=np.full((n,len(cols),5),np.nan);oi=np.full((n,len(cols)),np.nan)
    for kind,exp,K,opt,stamp,o,h,l,cl,vol,interest in rows:
        sec=int(stamp[11:13])*3600+int(stamp[14:16])*60+int(stamp[17:19])-33300
        if not 0<=sec<n:continue
        if kind=='index':x[sec]=[o,h,l,cl]
        elif kind=='future' and exp==s['future_expiry']:fu[sec]=[o,h,l,cl]
        elif kind=='option' and exp==day and (float(K),1 if opt=='CE' else -1) in lookup:
            j=lookup[float(K),1 if opt=='CE' else -1];q[sec,j]=[o,h,l,cl,vol];oi[sec,j]=interest
    # Existing Tape's minute conventions are completed-minute labels, not raw opening timestamps.
    from data import Tape
    mq=np.stack([aggregate(q[:,j]) for j in range(len(cols))],axis=1)
    m= Tape(day,aggregate(x),aggregate(fu),mq,np.array([a[0] for a in cols]),np.array([a[1] for a in cols]),
            [f'{und}:{day}:{k}:{d}' for k,d in cols],
            [datetime.fromisoformat(day)+timedelta(minutes=556+i) for i in range(375)],np.arange(556,931),0)
    m.und=und;m.oi8=np.full((375,len(cols)),np.nan)
    for k in range(375):
        for j in range(len(cols)):
            z=oi[k*60:(k+1)*60,j];z=z[np.isfinite(z)]
            if len(z):m.oi8[k,j]=z[-1]
    # SENSEX OI is not silently treated as capable just because a zero field is present.
    if und=='SENSEX':m.oi8[:]=np.nan
    m.oi_source8=dict(available=und=='NIFTY',identity='full-seconds-20261124 derived actual minute closes')
    prepare_minute(m)
    ax,xa=asof(x,5);af,fa=asof(fu,5);aq=np.full_like(q,np.nan);qa=np.full(q.shape[:2],np.inf)
    for j in range(len(cols)):aq[:,j],qa[:,j]=asof(q[:,j],5)
    oiknown=np.full_like(oi,np.nan)
    for j in range(len(cols)):
        known=np.isfinite(qa[:,j])&(qa[:,j]<=5);k=np.arange(n)-qa[:,j]+1
        take=np.flatnonzero(known);oiknown[take,j]=oi[k[take].astype(int),j]
    raw=np.arange(33300,55800,dtype=int);ready=raw+2
    t=SimpleNamespace(day=day,und=und,n=n,native24=True,raw_seconds24=raw,seconds24=ready,
         minute=ready.astype(float)/60,x=ax,f=af,q=aq,close=ax[:,3],strikes=m.strikes,kinds=m.kinds,symbols=m.symbols,
         execution_q24=q,index_obs24=x,future_obs24=fu,option_obs24=q,xage24=xa,fage24=fa,qage24=qa,
         oi8=oiknown,oi_obs24=oi,minute_tape24=m,cache24={},cache17={},cache22={},null17={},invalid=0)
    k=np.searchsorted(m.minute*60+1,ready,side='right')-1;good=k>=0
    t.features={}
    for W,a in m.features.items():
        v=np.full((n,a.shape[1]),np.nan);v[good]=a[k[good]];t.features[W]=v
    t.sigma15=np.full(n,np.nan);t.sigma15[good]=m.sigma15[k[good]]
    t.now=[datetime.fromisoformat(day)+timedelta(seconds=int(v)) for v in ready]
    t.parent_plans24={}
    for i,z in V.P18.D.plans(m,'LEASE').items():
        j=int(m.minute[i]*60+1-2-33300)
        if 0<=j<n:t.parent_plans24[j]=dict(z,i=j,minute_reference24=i,stream22='P')
    NATIVE[key]=t
    return t

def view(t,i):
    """Completed-minute picker view plus the latest known prices; no future minute data."""
    if not C.native(t):return t,i
    m=t.minute_tape24;k=int(np.searchsorted(m.minute*60+1,t.seconds24[i],side='right')-1)
    if k<21:return None,None
    z=copy(m);z.native24=False;z.n=k+1
    for a in ('x','f','q','minute'):
        v=getattr(m,a)[:k+1].copy();v[-1]=getattr(t,a)[i];setattr(z,a,v)
    z.close=z.x[:,3];z.features={W:a[:k+1] for W,a in m.features.items()}
    return z,k

def parent_plans(t):return t.parent_plans24 if C.native(t) else V.P18.D.plans(t,'LEASE')

def feature_view(t,age):
    if not C.native(t) or age==5:return t
    key=('AGE_VIEW24',age)
    if key in t.cache24:return t.cache24[key]
    z=copy(t);z.cache24={};z.cache22={}
    z.x,z.xage24=asof(t.index_obs24,age);z.close=z.x[:,3]
    z.f,z.fage24=asof(t.future_obs24,age)
    z.q=np.full_like(t.q,np.nan);z.qage24=np.full(t.q.shape[:2],np.inf)
    for j in range(t.q.shape[1]):z.q[:,j],z.qage24[:,j]=asof(t.option_obs24[:,j],age)
    t.cache24[key]=z;return z

def original_pick(t,i,plan,cap,cash):
    import signals22 as G
    v,k=view(t,i)
    if v is None:return None
    p=dict(plan,i=k)
    return G.pick_original(v,k,p,cap,cash)

def binding():
    meta=V.read(META)
    return dict(db=str(DB.resolve()),sha256=meta['member_hashes']['candles-1second.sqlite'],
      zip_sha256=meta['zip_sha256'],clock='raw candle c; completed c+1; uncertain receipt c+2; arrival >= decision+1s',
      native='1second OHLC,5second decisions; as-of feature ages explicit; no depth',
      normalized_lots={'NIFTY':65,'SENSEX':20},dated_master_fidelity='UNAVAILABLE')

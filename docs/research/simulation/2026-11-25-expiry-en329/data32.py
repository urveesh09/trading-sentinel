"""New immutable input adapter. Never repoints an old adapter's DB or reads live state."""
from datetime import datetime,timedelta
from types import SimpleNamespace
import sqlite3
from copy import copy
import numpy as np
import round32 as V
import data24 as OLD

DB=V.PROPOSAL/'_local/candles-1second.sqlite'
META=V.read(V.PROPOSAL/'archive32.json')
NATIVE={}


def asof(raw,age=2):
    n=len(raw);known=np.isfinite(raw[:,3]);ks=np.maximum.accumulate(np.where(known,np.arange(n),-1000000))
    ages=np.arange(n)-ks+1;out=np.full_like(raw,np.nan);good=(ks>=0)&(ages<=age)
    out[good]=raw[ks[good]]
    return out,ages


def minute_index(t,i):
    return int(np.searchsorted(t.minute_tape24.minute*60+1,t.seconds24[i],side='right')-1)


def macro(t,i):return not getattr(t,'native32',False) or int(t.seconds24[i])%60==1


def load(und,day):
    key=und,day
    if key in NATIVE:return NATIVE[key]
    V.memory_guard(600)
    s=next(s for s in META['sessions'] if (s['name'],s['date'])==key)
    with sqlite3.connect(DB.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as con:
        front=[r[0] for r in con.execute("SELECT DISTINCT expiry FROM candles WHERE underlying=? AND datetime>=? AND datetime<? AND kind='future'",(und,day,day+' 23:59:59'))]
        assert len(front)<=1,'Ambiguous front contract;never merge futures series'
        cols=con.execute("SELECT DISTINCT strike,opt FROM candles WHERE underlying=? AND expiry=? AND kind='option' ORDER BY strike,opt",key).fetchall()
        cols=[(float(k),1 if d=='CE' else -1) for k,d in cols];cols.sort()
        lut={v:j for j,v in enumerate(cols)};n=22500
        x=np.full((n,4),np.nan);f=np.full((n,4),np.nan);q=np.full((n,len(cols),5),np.nan);oi=np.full(q.shape[:2],np.nan)
        cur=con.execute("SELECT kind,expiry,strike,opt,datetime,open,high,low,close,volume,oi FROM candles WHERE underlying=? AND datetime>=? AND datetime<? AND interval='1second' ORDER BY datetime",(und,day,day+' 23:59:59'))
        for kind,exp,k,d,stamp,o,h,l,c,vol,interest in cur:
            i=int(stamp[11:13])*3600+int(stamp[14:16])*60+int(stamp[17:19])-33300
            if not 0<=i<n:continue
            if kind=='index':x[i]=o,h,l,c
            elif kind=='future' and front and exp==front[0]:f[i]=o,h,l,c
            elif exp==day and (float(k),1 if d=='CE' else -1) in lut:
                j=lut[float(k),1 if d=='CE' else -1];q[i,j]=o,h,l,c,vol;oi[i,j]=interest
    from data import Tape
    mq=np.stack([OLD.aggregate(q[:,j]) for j in range(len(cols))],axis=1)
    m=Tape(day,OLD.aggregate(x),OLD.aggregate(f),mq,np.array([k for k,d in cols]),np.array([d for k,d in cols]),
           [f'{und}:{day}:{k}:{d}' for k,d in cols],
           [datetime.fromisoformat(day)+timedelta(minutes=556+i) for i in range(375)],np.arange(556,931),0)
    m.und=und;m.cache17={};m.cache22={};m.cache30={};m.oi8=np.full(mq.shape[:2],np.nan)
    m.sigma15=V.G.sig(m)[1];m.sess22=999
    raw=np.arange(33300,55800);ready=raw+2
    ax,xa=asof(x);af,fa=asof(f);aq=np.full_like(q,np.nan);qa=np.full(q.shape[:2],np.inf)
    for j in range(len(cols)):aq[:,j],qa[:,j]=asof(q[:,j])
    t=SimpleNamespace(day=day,und=und,n=n,native24=True,native32=True,raw_seconds24=raw,seconds24=ready,
        minute=ready/60,x=ax,f=af,q=aq,close=ax[:,3],strikes=m.strikes,kinds=m.kinds,symbols=m.symbols,
        execution_q24=q,index_obs24=x,future_obs24=f,option_obs24=q,xage24=xa,fage24=fa,qage24=qa,
        minute_tape24=m,cache24={},cache17={},cache22={},cache32={},invalid=0)
    ks=np.searchsorted(m.minute*60+1,ready,side='right')-1;good=ks>=0
    t.features={}
    for w,a in m.features.items():
        b=np.full((n,a.shape[1]),np.nan);b[good]=a[ks[good]];t.features[w]=b
    t.sigma15=np.full(n,np.nan);t.sigma15[good]=m.sigma15[ks[good]]
    t.now=[datetime.fromisoformat(day)+timedelta(seconds=int(v)) for v in ready]
    t.coverage32=s
    NATIVE[key]=t
    return t


def view(t,i):
    if not getattr(t,'native32',False):return t,i
    k=minute_index(t,i)
    if k<21:return None,None
    m=t.minute_tape24;v=copy(m);v.n=k+1
    for name in ('x','f','q','minute'):
        a=getattr(m,name)[:k+1].copy();a[-1]=getattr(t,name)[i];setattr(v,name,a)
    v.close=v.x[:,3];v.features={w:a[:k+1] for w,a in m.features.items()};v.cache22={}
    return v,k


def lift(t,pm):
    if not getattr(t,'native32',False):return pm
    out={};m=t.minute_tape24
    for i,p in pm.items():
        k=int(m.minute[i]*60+1-2-33300)
        if 0<=k<t.n:out[k]=dict(p,i=k,minute_reference24=int(i))
    return out

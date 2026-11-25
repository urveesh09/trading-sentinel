"""Received-depth execution around frozen LEASE management; no exchange queue-fill claims.

One-second decision polling; individual fills retain their actual packet receipt. Candles supply
completed index/future context. No interpolation of option depth or passive resting fills.
"""
from contextlib import contextmanager
from copy import copy
from pathlib import Path
from collections import defaultdict
import math,sys
import numpy as np
HERE=Path(__file__).resolve().parent
P30=HERE.parent/'2026-11-25-expiry-en314';sys.path.insert(0,str(P30))
import run30 as Q
import signals30 as S
from evidence30 import QuoteOrder

CURRENT=None

class Adapter:
    def __init__(self, native, arrays, mapping, delay, cap, lot=65):
        self.t=copy(native);self.t.q=np.full_like(native.q,np.nan);self.t.qage24=np.full(native.qage24.shape,np.inf)
        self.t.raw_seconds24=native.seconds24.copy()  # cash recognition/age is the received-information poll clock
        self.arrays=arrays;self.mapping=mapping;self.delay=delay;self.cap=cap;self.lot=lot;self.st=None;self.current=None
        for j,tok in mapping.items():
            a=arrays[tok];recv=a['recv'];ks=np.searchsorted(recv,native.seconds24,side='right')-1
            good=ks>=0;at=np.flatnonzero(good);kk=ks[at];age=native.seconds24[at]-a['exch'][kk]
            at=at[(age>=0)&(age<=2)];kk=ks[at]
            for ii,k in zip(at,kk):
                bid=self.walk(a,k,'SELL',1,float('inf'),{})[1]
                if bid is not None:
                    self.t.q[ii,j,:4]=bid;self.t.q[ii,j,4]=max(np.sum(a['bq'][k]),np.sum(a['aq'][k]));self.t.qage24[ii,j]=native.seconds24[ii]-a['exch'][k]

    def now(self,i):return float(self.t.seconds24[i])

    def latest(self,j,now):
        tok=self.mapping.get(j)
        if tok is None:return None
        a=self.arrays[tok];k=int(np.searchsorted(a['recv'],now,side='right')-1)
        return (tok,k) if k>=0 and 0<=now-a['exch'][k]<=2 else None

    def first(self,j,arrival,now):
        tok=self.mapping.get(j)
        if tok is None:return None
        a=self.arrays[tok];start=int(np.searchsorted(a['recv'],arrival,side='left'))
        for k in range(start,len(a['recv'])):
            if a['recv'][k]>min(now,arrival+2):break
            if 0<=a['recv'][k]-a['exch'][k]<=2:return tok,k
        return None

    def walk(self,a,k,side,want,limit,debits):
        prices=a['ap'][k] if side=='BUY' else a['bp'][k];qty=a['aq'][k] if side=='BUY' else a['bq'][k]
        valid=[]
        for n,(px,q) in enumerate(zip(prices,qty)):
            if not np.isfinite(px) or px<=0 or q<=0 or side=='BUY' and px>limit:continue
            key=f"{a['token']}:{k}:{side}:{n}";left=max(0,int(q)-debits.get(key,0));valid.append((px,left,key))
        lots=min(int(want),sum(q for _,q,_ in valid)//self.lot);left=lots*self.lot;value=0
        for px,q,key in valid:
            n=min(left,q);value+=n*px;left-=n;debits[key]=debits.get(key,0)+n
            if left==0:break
        return lots,value/(lots*self.lot) if lots else None

    def bid(self,t,i,j):
        if t is not self.t:return self.fallback_bid(t,i,j)
        q=self.latest(j,self.now(i))
        if q is None:return None
        tok,k=q;return self.walk(self.arrays[tok],k,'SELL',1,math.inf,{})[1]

    def ask(self,j,i):
        q=self.latest(j,self.now(i))
        if q is None:return math.inf
        tok,k=q;a=self.arrays[tok];vals=[float(p) for p,v in zip(a['ap'][k],a['aq'][k]) if np.isfinite(p) and p>0 and v>0]
        return min(vals) if vals else math.inf

    def buy_ready(self,i,o):
        arrival=float(self.t.seconds24[o['decided']])+self.delay;now=self.now(i)
        q=self.first(o['plan']['j'],arrival,now)
        if q is None:return 'DROP' if now>arrival+2 else 'WAIT'
        self.current=(o,arrival,q);return 'READY'

    def execute(self,t,i,j,side,scenario,want,used,participation=.2,ticks=0):
        now=self.now(i);state=self.st;debits=state.setdefault('quote31_debits',{})
        if side=='BUY':
            o,arrival,q=self.current;limit=o['plan']['limit']
        else:
            group=next((g for g in state['groups'] if g['sell'] is not None and any(p['j']==j and p['open'] for p in g['positions'])),None)
            if group is None:return 0,None
            o=group['sell'];key=group['id']+':'+str(o['decided']);z=state.setdefault('quote31_sells',{}).setdefault(key,dict(arrival=float(t.seconds24[o['decided']])+self.delay))
            arrival=z['arrival'];q=self.first(j,arrival,now);limit=math.inf
            if q is None:
                if now>arrival+2:z['arrival']=now+self.delay
                return 0,None
        tok,k=q;a=self.arrays[tok];n,px=self.walk(a,k,side,want,limit,debits)
        if side=='SELL':z['arrival']=now+self.delay  # a new marketable retry, never a passive fill
        if n:
            state.setdefault('quote31_fills',[]).append(dict(i=i,side=side,j=int(j),token=int(tok),packet=int(k),arrival=arrival,
                recv=float(a['recv'][k]),exch=float(a['exch'][k]),recognized=now,lots=int(n),price=float(px)))
        return n,px

    def plans(self):
        m=self.t.minute_tape24;ev=S.fixed(m,'LEVEL10_060')[0];out={}
        for k,d in ev.items():
            # Conservative archived feature-availability bridge: minute close plus one second.
            sec=float(m.minute[k])*60+1;i=int(np.searchsorted(self.t.seconds24,sec))
            if i>=self.t.n:continue
            raw=S.P.plan(m,k,d,'EN318_QUOTE31','LEASE');q=None if raw is None else S.G.pick(m,k,raw,'ORIGINAL',2500,30000)
            if q is None:continue
            ask=self.ask(q['j'],i)
            if not math.isfinite(ask):continue
            raw=dict(raw,**q);raw.update(i=i,minute_reference24=k,limit=Q.V.L4.E.down(ask*(1+self.cap)))
            out[i]=raw
        return out

    @contextmanager
    def scope(self):
        global CURRENT
        import data18
        old=(Q.V.I.execute,Q.V.D.bid,data18.bid,Q.V.I.record_mark.__globals__['prices'],CURRENT)
        self.fallback_bid=old[1]
        Q.V.I.execute=self.execute;Q.V.D.bid=self.bid;data18.bid=self.bid;CURRENT=self
        Q.V.I.record_mark.__globals__['prices']=lambda t,i,kind='close',js=None:{j:b for j in (js or []) if (b:=self.bid(t,i,j)) is not None}
        try:yield
        finally:
            Q.V.I.execute,Q.V.D.bid,data18.bid,Q.V.I.record_mark.__globals__['prices'],CURRENT=old

def load_inputs():
    lab=HERE.parent/'2026-11-18-expiry-en41';sys.path.insert(0,str(lab));import tr01 as T
    c=Q.read(Q.HERE/'coverage30.json');p=Path(c['packet_cache']['path']);assert Q.sha(p)==c['packet_cache']['sha256']
    native=next(t for t in Q.V.V.Q27.natives() if t.und=='NIFTY' and t.day=='2026-11-17')
    instruments=T.instruments(native.day);ins={(float(a['strike']),1 if a['type']=='CE' else -1):a for a in instruments
         if a.get('underlying')=='NIFTY' and a.get('expiry')==native.day and a.get('type') in ('CE','PE')}
    arrays={};mapping={}
    with np.load(p,allow_pickle=False) as z:
        for j,(K,d) in enumerate(zip(native.strikes,native.kinds)):
            a=ins.get((float(K),int(d)))
            if a is None:continue
            tok=int(a['token']);pre=str(tok)+'_'
            if pre+'recv' not in z:continue
            assert a['lot_size']==65
            arrays[tok]={f:z[pre+f].copy() for f in ('recv','exch','bp','bq','ap','aq')}
            arrays[tok]['recv']=T.ist_seconds(arrays[tok]['recv']);arrays[tok]['exch']=(arrays[tok]['exch']+19800)%86400;arrays[tok]['token']=tok;mapping[j]=tok
    return native,arrays,mapping

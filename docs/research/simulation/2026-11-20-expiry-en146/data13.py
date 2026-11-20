"""Pinned sealed predecessor tapes plus explicitly exposed transport cohort."""
import math
import numpy as np
import round13
import data12 as OLD,policies12,signals9,families9

def sigma(values,n):
    a=np.asarray(values,float)
    if len(a)!=n+1 or not np.isfinite(a).all():return math.nan
    return float(np.median(abs(np.diff(a)))/.67449)

def attach(t):
    t.cache13={};t.signal13={}
    t.noise13=np.full(t.n,np.nan)
    for i in range(31,t.n):t.noise13[i]=sigma(t.f[i-31:i,3],30)
    t.base13={'B0':t.sig11.get('B0',np.zeros(t.n,np.int8)),
              'S':t.sig11.get('B0',np.zeros(t.n,np.int8)),
              'B1':t.sig11['B1'],'B1BANK':t.sig11['B1']}
    if t.und=='NIFTY':t.base13['T']=policies12.mapped_gate(t,870,'AGREE','VETO')
    return t

def load():
    B,bindings=OLD.load()
    for underlying,book in B.items():
        for t in book:
            # Legacy NIFTY tapes defaulted to NIFTY without storing the field.
            t.und=underlying;attach(t)
    transport=__import__('json').loads((round13.R12/'transport12.json').read_text())
    wanted={d['day'] for d in transport['controls']['native']['days']}
    fresh,excluded=OLD.fresh_transport()
    olddays={t.day for t in B['SENSEX']};new=[]
    for t in fresh:
        if t.day not in wanted or t.day in olddays:continue
        t.S9={families9.skey(signals9.REF_REP):np.full(t.n,np.nan)};t.q9={'REF':math.nan}
        new.append(attach(t))
    # Separate cohort, never added to old SENSEX portfolio profits.
    B['SENSEX_TRANSPORT']=new
    return B,bindings

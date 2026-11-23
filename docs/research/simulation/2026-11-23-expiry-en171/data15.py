"""Frozen predecessor tapes plus strictly causal local clock/feature caches."""
import numpy as np
import round15 as V

def attach(t):
    t.cache15={};t.sigma15=np.full(t.n,np.nan)
    for i in range(21,t.n):
        a=t.f[i-21:i,3]
        if np.isfinite(a).all() and np.all(np.diff(t.minute[i-21:i])==1):
            v=float(np.median(abs(np.diff(a))))
            if v>0:t.sigma15[i]=v
    return t

def load():
    books,bindings=V.R14.D.load()
    for b in books.values():
        for t in b:attach(t)
    return books,bindings

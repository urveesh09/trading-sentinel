"""Versioned ephemeral-prefix signal cache isolation. Frozen round13 unchanged."""
from contextlib import contextmanager
import audit14 as A
R=A.R
import signals9,provisional13 as V,families9
import numpy as np

@contextmanager
def ephemeral_signal_scope(t):
    caches=(R.E.L4.M.L.CACHE,R.E.L4.M.N._DIR)
    def evict():
        for cache in caches:
            for key in list(cache):
                if isinstance(key,tuple) and key and key[0]==id(t):cache.pop(key)
    evict()
    try:yield
    finally:evict()

def signal_for_prefix(p,rule):
    with ephemeral_signal_scope(p):return signals9.e03_dirs(p,rule).copy()

def direction(t,i,at,index_partial,future_partial,option_partial,base):
    rule=R.F.base_rule(base)
    if not rule.start<=at.hour*60+at.minute<rule.end or i<1:return 0
    p=V.prefix_tape(t,i,at,index_partial,future_partial,option_partial)
    d=int(signal_for_prefix(p,rule)[-1])
    if not d:return 0
    score=t.S9[families9.skey(signals9.REF_REP)][i-1];q=t.q9['REF']
    if not np.isfinite([score,q]).all():return 0
    if base=='S' or d>0:return d if d*score>q else 0
    return d if d*score>=-q else 0

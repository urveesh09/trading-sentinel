"""Versioned original helpers; native bid is an explicitly modelled liquidation proxy."""
import math
import numpy as np
import round24 as V
import clock24 as C
import data18 as OLD
from data18 import config,plans,shifted,strong,prepare_nulls
ORIGINAL_BID=OLD.bid

def at(t,i,w):return C.at(t,i,w)
def bid(t,i,j):
    if not C.native(t):return ORIGINAL_BID(t,i,j)
    v=t.q[i,j,3]
    return V.L4.bid_of(float(v)) if np.isfinite(v) and v>0 and t.qage24[i,j]<=5 else None
def directional(t,i,d,window=3):
    k=at(t,i,window)
    return bool(k is not None and np.isfinite([t.close[i],t.close[k],t.f[i,3],t.f[k,3]]).all()
                and min(d*(t.close[i]-t.close[k]),d*(t.f[i,3]-t.f[k,3]))>0)

"""Frozen inventory and paise ledger with explicit native execution observations/clocks."""
from copy import copy
from copy import deepcopy
from dataclasses import asdict
import numpy as np
import round24 as V
import clock24 as C
import inventory17 as OLD
from inventory17 import positions,net,realized,record_mark,actual_sell,pending_sell

def make(t,i,plan,price,n,parent,gid,part,room):
    if not C.native(t):return OLD.make(t,i,plan,price,n,parent,gid,part,room)
    # Do not run obsolete index-count response hooks (31 minute rows are not31 seconds).
    sp=V.L4.spec_of(t);r=plan['r']
    p=V.L4._open(sp,t,i,r,plan['j'],n,price,plan['i'],plan['d'],plan['atr'],room/100,plan['tag'],plan['meta'])
    p.update(rule11=asdict(r),reserve0=p['reserve'],meta14=deepcopy(plan['meta']),clock15='strict',
             entry_minute15=C.open_minute(t,i),pid=f'{gid}:{part}',gid=gid,part=part,
             mechanisms14=[],mechanisms15=[],net_history15=[],peak_net15=-p['reserve'],
             parent15='SHARED' if t.und=='NIFTY' else 'CROSS',risk0_14=p['reserve'])
    return p

def prices(t,i,kind='close',js=None):return OLD.prices(t,i,kind,js)

def execute(t,i,j,side,scenario,want,used,participation=.2,ticks=0):
    if not C.native(t):return OLD.execute(t,i,j,side,scenario,want,used,participation,ticks)
    # The feature view may hold an aged observation; only a genuinely observed arrival bar can fill.
    if not np.isfinite(t.execution_q24[i,j]).all():return 0,None
    v=copy(t);v.q=t.execution_q24
    n,px=OLD.execute(v,i,j,side,scenario,want,used,participation,ticks)
    if n and getattr(t,'spread_stress24',0):
        h=V.L4.E.half(float(t.execution_q24[i,j,0]))*t.spread_stress24
        px=V.L4.E.up(px+h) if side=='BUY' else V.L4.E.down(px-h)
    return (n,px) if n and px>0 else (0,None)

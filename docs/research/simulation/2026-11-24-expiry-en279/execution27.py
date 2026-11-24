"""Acting price stresses and explicit marketable-only bounded-order mechanics. No passive fills."""
from dataclasses import dataclass,field
import math
import numpy as np
import round27 as V
L4=V.L4;C=V.C

def execute(original,t,i,j,side,scenario,want,used,participation,ticks,s):
    cfg=s.get('r27',{});x=cfg.get('x',{});f=cfg.get('family');stress=s.get('spread27',0)
    n,px=original(t,i,j,side,scenario,want,used,participation,ticks)
    if not n:return n,px
    if f==279:
        stress+=x['spread_units']
        if x['fill_model']=='OPEN_ASK_PROXY':
            row=t.execution_q24[i,j] if C.native(t) else t.q[i,j]
            raw=float(row[0]);px=L4.ask_of(raw) if side=='BUY' else L4.bid_of(raw)
    if stress:
        row=t.execution_q24[i,j] if C.native(t) else t.q[i,j]
        z=L4.E.half(float(row[0]))*stress
        px=L4.E.up(px+z) if side=='BUY' else L4.E.down(px-z)
    return (n,px) if px and px>0 else (0,None)

def walk(levels,want,lot,limit,debit):
    valid=[(float(p),int(q)) for p,q in levels if np.isfinite(p) and p>0 and q>0 and p<=limit+1e-9]
    left_debit=debit;available=[]
    for p,q in valid:
        taken=min(q,left_debit);left_debit-=taken
        if q>taken:available.append((p,q-taken))
    n=min(want,sum(q for p,q in available)//lot);left=n*lot;value=0.
    for p,q in available:
        take=min(left,q);value+=take*p;left-=take
        if not left:break
    return n,(value/(n*lot) if n else None)

@dataclass
class BoundedOrder:
    """Observation replay upper-bound for marketable fills. Cancel request retains remaining reserve
    until ACK; a packet after request/before ACK can still fill. IOC only inspects its first fresh
    post-arrival packet. A partial lot is never booked. State is JSON-compatible via asdict.
    """
    arrival:float
    limit:float
    lots:int
    lot:int
    life:float
    filled:int=0
    cancel_at:float|None=None
    terminal:bool=False
    attempted:bool=False
    fills:list=field(default_factory=list)
    last_recv:float=-math.inf

    def packet(self,packet,debits,age=2):
        now=packet['recv']
        if self.terminal or now<self.arrival or now<self.last_recv:return 0
        self.last_recv=now
        if now>self.arrival+self.life and self.cancel_at is None:
            self.cancel_at=self.arrival+self.life
        if now-packet['exch']<0 or now-packet['exch']>age:return 0
        if self.life==0 and self.attempted:return 0
        self.attempted=True
        key=str(packet['id']);n,px=walk(packet['asks'],self.lots-self.filled,self.lot,self.limit,debits.get(key,0))
        if n:
            self.filled+=n;debits[key]=debits.get(key,0)+n*self.lot
            self.fills.append(dict(recv=now,packet=key,lots=n,price=px))
        if self.filled==self.lots:self.terminal=True
        if self.life==0:self.terminal=True # exchange IOC remainder is cancelled
        return n

    def cancel_ack(self,when):
        if self.cancel_at is None or when<self.cancel_at:raise ValueError('ACK before cancel request')
        self.terminal=True

def synchronized(index,option,now,age,skew):
    return (0<=now-option['exch']<=age and 0<=now-index['exch']<=age and
            option['recv']<=now and index['recv']<=now and
            abs(option['exch']-index['exch'])<=skew)

def alternative(refs,quotes,now,age,skew,cap=.01):
    """Choose among frozen references only; caller must submit after this decision, never backdate fill."""
    good=[]
    for j,r in refs.items():
        q=quotes.get(j)
        if q and 0<=now-q['exch']<=age and q['recv']<=now:
            n,px=walk(q['asks'],1,r['lot'],L4.E.down(r['P0']*(1+cap)),0)
            if n:good.append((px/r['P0'],j))
    return min(good)[1] if good else None

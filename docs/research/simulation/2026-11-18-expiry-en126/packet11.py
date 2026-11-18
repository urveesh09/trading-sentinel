"""EN131 capped aggressive admission, packet-only; no broker/API integration.

Prices/quantities are supplied observations. Reservation survives a pending
cancel. An acknowledgement releasing the reserve is distinct from requesting it.
Depth walks are model fills, not proof of exchange execution or queue priority.
"""
from dataclasses import dataclass,asdict,field
import math


@dataclass
class Admission:
    arrival: float
    deadline: float
    ask0: float
    bid0: float
    fut0: float
    direction: int
    cap: float
    stronger: bool
    lot: int
    lots: int
    room: float
    reserve: float
    attempts: int=0
    filled: int=0
    cancel_pending: bool=False
    done: bool=False
    last_packet: str=''
    depth_used: dict=field(default_factory=dict)
    paid: list=field(default_factory=list)

    def __post_init__(self):
        assert 0<=self.reserve<=self.room and self.lot>0 and self.lots>0

    def observe(self,p,fee_reserve):
        assert fee_reserve([self.ask0*self.cap]*self.lots,2)<=self.reserve+1e-9 or self.done
        if self.done or self.cancel_pending: return []
        if not all(math.isfinite(p[k]) for k in ('received','source','future','bid')): return []
        if p['received']<self.arrival or p['source']>p['received'] or p['received']-p['source']>1.:
            return []
        if p['id']==self.last_packet: return []
        self.last_packet=p['id']
        if p['received']>self.arrival+self.deadline:
            self.cancel_pending=True; return []
        if self.direction*(p['future']-self.fut0)<=0 or (self.stronger and p['bid']<self.bid0): return []
        if self.attempts>=2: self.cancel_pending=True; return []
        need=self.lots-self.filled; limit=self.ask0*self.cap; offers=[]
        for price,qty in sorted(p['asks']):
            if price<=0 or qty<0 or not math.isfinite(price+qty): continue
            if price>limit: break
            key=str(p['source'])+'|'+str(price)
            offers.append([price,max(0,int(qty)-self.depth_used.get(key,0)),key])
        self.attempts+=1
        fill=[]
        while need and sum(q for _,q,_ in offers)>=self.lot:
            left=self.lot; consumed=[]; value=0.
            for price,qty,key in offers:
                n=min(left,qty); value+=n*price; left-=n; consumed.append((key,n))
                if not left: break
            price=value/self.lot; proposed=fill+[price]
            # Full reserved limit covers both possible buy orders and per-lot sales.
            if fee_reserve(self.paid+proposed,self.attempts)>self.room+1e-9: break
            fill=proposed; need-=1
            for key,n in consumed:
                self.depth_used[key]=self.depth_used.get(key,0)+n
                for offer in offers:
                    if offer[2]==key: offer[1]-=n; break
        self.filled+=len(fill)
        self.paid+=fill
        if self.filled==self.lots: self.done=True
        elif self.attempts>=2: self.cancel_pending=True
        return fill

    def late_fill(self,prices,fee_reserve):
        """Report an already-executed fill during cancellation; reservation is still held."""
        assert self.cancel_pending and not self.done
        assert len(prices)+self.filled<=self.lots
        assert all(0<p<=self.ask0*self.cap for p in prices)
        assert fee_reserve(self.paid+prices,max(1,self.attempts))<=self.reserve+1e-9
        self.paid+=prices; self.filled+=len(prices)

    def cancel_ack(self):
        self.cancel_pending=False; self.done=True
        self.reserve=0. if not self.filled else self.reserve

    def snapshot(self):
        return asdict(self)

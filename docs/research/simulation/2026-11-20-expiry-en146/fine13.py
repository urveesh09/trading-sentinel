"""Common cumulative-participation execution for all fine-time research arms.

Completed trade candles are a volume proxy, not displayed depth or queue fills.
No market score is permitted without the independent source/unit gates.
"""
from dataclasses import dataclass,field,asdict
import math
import round13
from data8 import L7

@dataclass
class Order:
    id:str
    instrument:str
    side:str
    lots:int
    lot:int
    arrival:float
    limit:float
    deadline:float|None=None
    status:str='PENDING'
    credit:list=field(default_factory=list)
    fills:list=field(default_factory=list)
    seen:list=field(default_factory=list)

    def snapshot(self):return asdict(self)
    @property
    def remaining(self):return self.lots-sum(f['lots'] for f in self.fills)
    def cancel(self):
        if self.remaining and self.status=='PENDING':self.status='CANCEL_PENDING'
    def acknowledge_cancel(self):
        assert self.status=='CANCEL_PENDING';self.status='CANCELLED';self.credit=[]
    def acknowledge_fill(self,lots,price,at):
        assert self.status in ('PENDING','CANCEL_PENDING') and 0<lots<=self.remaining
        assert int(lots)==lots and at>=self.arrival and math.isfinite(price) and price>0
        assert price<=self.limit+1e-9 if self.side=='BUY' else price>=self.limit-1e-9
        self.fills.append(dict(lots=lots,price=price,at=at))
        if not self.remaining:self.status='FILLED';self.credit=[]

    def observe(self,row,scenario='ordinary'):
        at=row['completed'];start=row['start'];received=row.get('received',at)
        if self.status!='PENDING' or at<=self.arrival or start<self.arrival:return []
        assert received>=at and at>start and row['volume']>=0
        if received-at>1:return []
        key=[start,at]
        if key in self.seen:return []
        if self.deadline is not None and received>self.deadline:
            self.cancel();return []
        self.seen.append(key)
        self.credit=[v for v in self.credit if v[0]>at-60]
        if not all(math.isfinite(row[k]) and row[k]>0 for k in ('open','high','low','close')):return []
        assert row['low']<=min(row['open'],row['close'])<=max(row['open'],row['close'])<=row['high']
        raw=row['close']
        if scenario=='catastrophe':raw=row['high'] if self.side=='BUY' else row['low']
        slip=L7.E.half(raw)*(1 if scenario=='ordinary' else 2)
        if scenario=='adverse':slip+=max(.05,.01*raw)
        price=L7.E.up(raw+slip) if self.side=='BUY' else L7.E.down(raw-slip)
        if price<=0 or (self.side=='BUY' and price>self.limit) or (self.side=='SELL' and price<self.limit):return []
        self.credit.append([at,.2*row['volume']])
        lots=min(self.remaining,int((sum(v[1] for v in self.credit)+1e-8)//self.lot))
        if not lots:return []
        consume=lots*self.lot
        for v in self.credit:
            take=min(v[1],consume);v[1]-=take;consume-=take
            if consume<=1e-8:break
        self.acknowledge_fill(lots,price,received)
        return [self.fills[-1]]

class Executor:
    def __init__(self,state=None):self.orders={k:Order(**v) for k,v in (state or {}).items()}
    def submit(self,order):
        assert order.id not in self.orders
        assert not any(o.instrument==order.instrument and o.status in ('PENDING','CANCEL_PENDING') for o in self.orders.values())
        self.orders[order.id]=order
    def observe(self,instrument,row,scenario='ordinary'):
        return [(o.id,f) for o in self.orders.values() if o.instrument==instrument for f in o.observe(row,scenario)]
    def snapshot(self):return {k:v.snapshot() for k,v in self.orders.items()}

def arrival_allowed(intent,now,future,valid=True):
    """EN150 consumes only known arrival information; no invented wait or retry."""
    if not valid or now-intent['at']>intent['deadline']:return False
    if not all(math.isfinite(z) for z in (future,intent['future'],intent['noise'])) or intent['noise']<=0:return False
    return intent['direction']*(future-intent['future'])<=intent['consumed']*intent['noise']

def stream(observations,policy,executor=None,scenario='ordinary'):
    """One event kernel for candidate/control: complete observations, fills, decisions.

    policy receives only the consumed prefix and active-order snapshots. Its
    returned intents run through this SAME executor. Caller owns the cash book.
    """
    ex=executor or Executor();prefix=[];fills=[];last=-math.inf
    for instrument,row in observations:
        assert row.get('received',row['completed'])>=last;last=row.get('received',row['completed'])
        fills.extend(ex.observe(instrument,row,scenario));prefix.append((instrument,dict(row)))
        for intent in policy(tuple(prefix),ex.snapshot()):ex.submit(Order(**intent))
    return ex.snapshot(),fills

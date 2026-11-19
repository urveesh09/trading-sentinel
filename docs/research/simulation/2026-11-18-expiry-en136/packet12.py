"""EN143 sale intents against supplied depth. No broker integration or resting fills."""
from dataclasses import dataclass,field,asdict
import math

@dataclass
class Exit:
    arrival:float
    deadline:float
    lot:int
    remaining:int
    walk:str
    urgent:bool=False
    used:dict=field(default_factory=dict)
    fills:list=field(default_factory=list)
    last_retry:float=-math.inf
    arrival_bid:float|None=None
    def observe(self,p,mandatory=False):
        if mandatory or p['received']>=self.arrival+self.deadline:self.urgent=True
        if self.remaining<=0:return []
        if p['received']<self.arrival or p['source']>p['received'] or p['received']-p['source']>1:return []
        if self.urgent and p['received']-self.last_retry<1:return []
        bids=[(float(px),int(q)) for px,q in p['bids'] if math.isfinite(px+q) and px>0 and q>=0]
        if not bids:return []
        bids.sort(reverse=True);best=bids[0][0]
        if self.arrival_bid is None:self.arrival_bid=best
        limit=best*.95 if self.urgent else self.arrival_bid-.05 if self.walk=='ONE_TICK' else self.arrival_bid*.99
        offers=[]
        for px,q in bids:
            key=f"{p['source']}|{px}";offers.append([px,max(0,q-self.used.get(key,0)),key])
        self.last_retry=p['received'];out=[]
        while self.remaining and sum(q for px,q,key in offers if px>=limit)>=self.lot:
            left=self.lot;value=0
            for offer in offers:
                px,q,key=offer
                if px<limit:break
                n=min(left,q);left-=n;value+=n*px;offer[1]-=n;self.used[key]=self.used.get(key,0)+n
                if not left:break
            out.append(value/self.lot);self.remaining-=1
        self.fills.extend(out);return out
    def snapshot(self):return asdict(self)

"""Conservative marketable-limit SELL kernel. Not a resting queue simulator."""
from dataclasses import dataclass,field,asdict
from pathlib import Path
import hashlib,json,importlib.util,math
import round15 as V

@dataclass
class Sell:
    lots:int
    lot:int
    decision:float
    arrival:float
    deadline:float
    limit:float|None
    instrument:str=''
    fills:list=field(default_factory=list)
    last:float=-math.inf
    consumed:dict=field(default_factory=dict)
    @property
    def remaining(self):return self.lots-sum(z['lots'] for z in self.fills)
    def observe(self,q,emergency=False):
        at=float(q['received']);ex=float(q['exchange'])
        if at<=self.last:return None
        self.last=at
        if at<self.arrival or at<=self.decision or ex>at or at-ex>2 or not self.remaining:return None
        cap=None if emergency or at>=self.deadline else self.limit
        levels=[]
        for price,shares in q['bids']:
            price=float(price);shares=int(shares)
            if not math.isfinite(price) or price<=0 or shares<=0 or (cap is not None and price<cap):continue
            available=max(0,shares-int(self.consumed.get(self.instrument+':'+str(price),0)))
            if available:levels.append((price,available))
        levels.sort(reverse=True);n=min(self.remaining,sum(a for _,a in levels)//self.lot)
        if not n:return None
        left=n*self.lot;value=0.
        for price,shares in levels:
            take=min(shares,left);value+=price*take;left-=take;key=self.instrument+':'+str(price);self.consumed[key]=self.consumed.get(key,0)+take
            if not left:break
        z=dict(lots=int(n),price=value/(n*self.lot),received=at,exchange=ex,limit_active=cap is not None)
        self.fills.append(z);return z
    def snapshot(self):return asdict(self)

class Book:
    def __init__(self,state=None):
        a=state or {};self.consumed=a.get('consumed',{});self.inventory=a.get('inventory',{});self.orders={}
        for key,row in a.get('orders',{}).items():self.orders[key]=Sell(**dict(row,consumed=self.consumed))
    def own(self,instrument,lots):
        assert isinstance(lots,int) and lots>=0;self.inventory[instrument]=lots
    def submit(self,key,order):
        assert key not in self.orders and order.lots>0 and isinstance(order.lots,int) and order.lot>0
        assert order.lots<=self.inventory.get(order.instrument,0)
        assert not any(o.instrument==order.instrument and o.remaining for o in self.orders.values())
        order.consumed=self.consumed;self.orders[key]=order
    def observe(self,key,quote,emergency=False):
        o=self.orders[key];z=o.observe(quote,emergency)
        if z:self.inventory[o.instrument]-=z['lots'];assert self.inventory[o.instrument]>=0
        return z
    def snapshot(self):return dict(consumed=self.consumed,inventory=self.inventory,orders={k:o.snapshot() for k,o in self.orders.items()})

def order(settings,lots,lot,decision,latency,bid,tick,reason,net,instrument=''):
    eligible=net>0 and (reason=='TARGET' or (settings['scope']=='ANY_POSITIVE_DISCRETIONARY' and reason in ('TIME','LEASE_END15','LEASE_CAP15','STATE_BANK15')))
    return Sell(lots,lot,decision,decision+latency,decision+settings['deadline_seconds'] if eligible else decision,
                bid-settings['giveup_ticks']*tick if eligible else None,instrument)

def availability():
    root=Path.home()/'sentinel-operations/tr01-export-20261118';days=[];files={}
    if root.exists():
        for folder in sorted(root.iterdir()):
            if not folder.is_dir() or not (folder/'manifest.json').is_file():continue
            p=folder/'manifest.json';m=json.loads(p.read_text(encoding='utf-8'))
            if not m.get('complete'):continue
            chunks=m['chunks'].items() if isinstance(m['chunks'],dict) else [(a.get('name') or a['file'],a) for a in m['chunks']]
            count=0
            for name,a in chunks:
                q=(folder/name).resolve();assert q.parent==folder.resolve();h=hashlib.sha256(q.read_bytes()).hexdigest();assert h==a['sha256'];count+=1
            for n in ('manifest.json','instruments.jsonl','events.jsonl'):
                q=folder/n;files[str(q.resolve())]=hashlib.sha256(q.read_bytes()).hexdigest()
            instruments=[json.loads(z) for z in (folder/'instruments.jsonl').read_text(encoding='utf-8').splitlines() if z]
            exp=[z for z in instruments if z.get('expiry')==folder.name and z.get('type') in ('CE','PE')]
            days.append(dict(day=folder.name,verified_chunks=count,expiring_option_contracts=len(exp)))
    expiries=sum(a['expiring_option_contracts']>0 for a in days)
    return dict(status='INCONCLUSIVE_QUOTE_COVERAGE' if expiries else 'UNAVAILABLE',completed_days=days,expiry_days=expiries,source_files=files,
                financial_score_available=False,reason='Need20 funded matching exit episodes across10 expiries, with eligible parent evidence; existing export cannot meet10 days. No synthetic P&L substituted.',
                depth_model='persistent per-price consumed size; a quote refresh alone does not replenish; no queue-fill credit')

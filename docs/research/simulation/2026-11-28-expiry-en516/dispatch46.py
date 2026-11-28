"""One-account offline Q dispatcher with confirmed FIFO capital release."""
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
import sys

from common46 import HERE
from quotes46 import OPEN,END,FLAT,LAST,LOT,ceiling

sys.path.insert(0,str(HERE.with_name("2026-11-26-expiry-en421")))
from capital39 import Ledger

@dataclass(frozen=True)
class Fee:
    fixed:int
    buy_rate:float
    sell_rate:float

    def variable(self,premium,buy):
        return round(premium*(self.buy_rate if buy else self.sell_rate))

    def all(self,premium,buy):
        return self.fixed+self.variable(premium,buy)

    def buy_reserve(self,limit):
        premium=limit*LOT
        return premium+self.all(premium,True)

    def reserve(self,limit):
        return self.buy_reserve(limit)+self.fixed

@dataclass(frozen=True)
class Cue:
    token:int
    clock:float
    packet:int
    anchor:float
    reason:str
    limit:int|None=None
    dip:int=1

class Depth:
    """Maintain debits for unchanged price/size levels between attempted executions."""
    def __init__(self):
        self.state={}

    def walk(self,q,buy,units,limit=None,commit=False):
        book=q.ask if buy else q.bid
        key=(q.token,buy)
        old_k,old=self.state.get(key,(-1,{}))
        if q.packet<old_k:
            raise ValueError("Out-of-order depth event")
        level={price:(size,old.get(price,(None,0))[1] if old.get(price,(None,0))[0]==size else 0)
               for price,size in book}
        self.state[key]=(q.packet,level)
        used=[]
        remaining=units
        for price,(size,debit) in level.items():
            if limit is not None and price>limit:
                break
            n=min(remaining,size-debit)
            if n:
                used.append((price,n))
                remaining-=n
            if not remaining:
                if commit:
                    for p,x in used:
                        visible,already=level[p]
                        level[p]=(visible,already+x)
                return used
        return []

def quantity(q,limit,fee,room,profile):
    cap=sum(n for p,n in q.ask if p<=limit)//LOT
    if profile=="one":
        lots=1
    elif profile=="two":
        lots=2
    elif profile=="efficient":
        # Fixed charges on both sides <=5% of decision ask premium.
        lots=(fee.fixed*40+q.ask[0][0]*LOT-1)//(q.ask[0][0]*LOT)
    else:
        lots=min(cap,room//fee.reserve(limit))
    return lots if 0<lots<=cap and lots*fee.reserve(limit)<=room else 0

def first_fill(tape,cue,when,delay,units,limit,depth,*,commit=True):
    arrival=when+delay
    for q in tape.events(cue.token,arrival,min(arrival+2,LAST)+1e-9):
        if q.recv<=when or q.packet<=cue.packet or q.recv>LAST:
            continue
        if legs:=depth.walk(q,True,units,limit,commit=commit):
            return q,legs
    return None

def goal(tape,entry,units,premium,buy_fee,fee,policy,dip,stop_mode="event"):
    peak=None
    close_clock=min(entry.recv+480,FLAT)
    confirmation=None
    minute=-1
    for q in tape.events(entry.token,entry.recv+1e-9,close_clock):
        if not q.bid:
            confirmation=None
            continue
        bid=q.bid[0][0]
        if peak is None:
            peak=entry.bid[0][0] if entry.bid else bid
        if policy=="dip" and peak-bid>=dip:
            return q.recv,"BID_DIP"
        peak=max(peak,bid)
        legs=Depth().walk(q,False,units)
        if not legs:
            confirmation=None
            continue
        gross=sum(p*n for p,n in legs)
        net=gross-fee.all(gross,False)-premium-buy_fee
        if policy!="dip" and 2*net>=premium:
            return q.recv,"NET_TARGET"
        if q.recv//60!=minute:
            minute=q.recv//60
            minute_due=True
        else:
            minute_due=False
        if 100*net<=-35*premium:
            if stop_mode=="event" or (stop_mode=="minute" and minute_due):
                return q.recv,"NET_STOP"
            if stop_mode=="confirm":
                if confirmation is not None and q.recv-confirmation>=1:
                    return q.recv,"CONFIRMED_NET_STOP"
                if confirmation is None:
                    confirmation=q.recv
        else:
            confirmation=None
    return close_clock,"FLAT" if close_clock==FLAT else "H480"

def sale(tape,entry,decided,delay,units,depth):
    for q in tape.events(entry.token,decided+delay,LAST+1e-9):
        if q.recv<=decided or q.recv>LAST:
            continue
        if legs:=depth.walk(q,False,units,commit=True):
            return q,legs
    return None

def replay(tape,cues,fee,delay,policy="c0",profile="one",buy_delay=lambda now:now,
           stop_mode="event",opening=3_000_000):
    bank=Ledger(opening,min(1_000_000,opening),"FIFO_LOT",1,fee.fixed,"ARCHIVED_PROXY","NFO")
    depth=Depth()
    attempts=Counter()
    orders=[]
    trace=[]
    risk_peak=0
    attempts_total=0
    available=OPEN
    last_reset=OPEN
    for cue in cues:
        when=buy_delay(cue.clock)
        if when<available or cue.anchor<last_reset or not OPEN<=when<END:
            continue
        if attempts_total==6:
            break
        q=tape.at(cue.token,when)
        if q is None or not q.ask or not q.bid:
            attempts["NO_FRESH_TWO_SIDED_QUOTE"]+=1
            continue
        limit=cue.limit if cue.limit is not None else ceiling(q)
        if q.ask[0][0]>limit:
            attempts["QUOTE_ABOVE_LIMIT"]+=1
            continue
        amounts=bank.amounts()
        room=min(amounts["free"],bank.allowance-amounts["used"])
        n=quantity(q,limit,fee,room,profile)
        if not n:
            attempts["SIZE_CASH_OR_DEPTH_REFUSAL"]+=1
            continue
        units=n*LOT
        attempts_total+=1
        key=str(attempts_total)
        bank.record("buy_intent","B"+key,key,n,fee.buy_reserve(limit))
        risk_peak=max(risk_peak,bank.amounts()["used"])
        got=first_fill(tape,cue,when,delay,units,limit,depth)
        entry_trace=dict(cue=asdict(cue), key=key, decision=when, limit=limit, lots=n,
                         arrival=when+delay, ttl=when+delay+2)
        trace.append(entry_trace)
        if got is None:
            bank.record("cancel","B"+key)
            attempts["ENTRY_NONFILL"]+=1
            available=when+delay+2
            last_reset=available
            entry_trace["result"]="NONFILL"
            continue
        entry,legs=got
        premium=sum(p*u for p,u in legs)
        costs=fee.all(premium,True)
        bank.record("buy_fill","B"+key,n,premium,costs)
        orders.append(order("BUY",key,entry,when,when+delay,legs,costs,bank))
        entry_trace["result"]="FUNDED"
        decided,reason=goal(tape,entry,units,premium,costs,fee,policy,cue.dip,stop_mode)
        bank.record("sell_intent","S"+key,key,n)
        result=sale(tape,entry,decided,delay,units,depth)
        entry_trace["exit"]=dict(decided=decided,reason=reason)
        if result is None:
            attempts["UNRESOLVED_EXIT"]+=1
            break
        q,legs=result
        gross=sum(p*u for p,u in legs)
        variable=fee.variable(gross,False)
        bank.record("sell_fill","S"+key,n,gross,variable,fee.fixed)
        orders.append(order("SELL",key,q,decided,decided+delay,legs,variable+fee.fixed,bank,reason))
        last_reset=q.recv
        available=q.recv+60
    open_count=sum(len(c.lots) for c in bank.campaigns.values())
    realized=sum(c.realized for c in bank.campaigns.values())
    sweep=max(realized,0)//2 if not open_count else 0
    return dict(cash=bank.cash,opening=opening,confirmed_cash_delta=bank.cash-opening,
                realized_net=realized,open_lots=open_count,orders=orders,
                gross_premium_flow=sum((1 if z["side"]=="SELL" else -1)*z["premium"] for z in orders),
                total_fees=sum(z["fees"] for z in orders),sweep=sweep,retained_cash=bank.cash-sweep,
                risk_peak=risk_peak,closed_campaigns=sum(not c.lots for c in bank.campaigns.values()),
                final_risk=bank.amounts(),attempts=dict(attempts),attempts_total=attempts_total,
                journal=bank.snapshot(),trace=trace)

def order(side,key,q,decision,arrival,legs,fees,bank,reason=None):
    return dict(side=side,key=key,token=q.token,packet=q.packet,recv=q.recv,exch=q.exch,
                decision=decision,arrival=arrival,levels=legs,reason=reason,
                premium=sum(p*n for p,n in legs),units=sum(n for _,n in legs),
                fees=fees,cash=bank.cash,risk=bank.amounts()["used"])

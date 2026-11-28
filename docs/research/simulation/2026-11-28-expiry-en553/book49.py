"""Whole-lot quote simulation. Causal requests and confirmed FIFO cash."""
from collections import Counter
from dataclasses import asdict
from math import ceil, isfinite
from heapq import merge

from dispatch46 import Depth, Ledger, first_fill, order
from quotes46 import END, FLAT, LAST, LOT, OPEN
from sources49 import MORNING, MORNING_END, usable

OPENING = 3_000_000
ALLOWANCE = 1_000_000

class SellDepth(Depth):
    """Observed levels, debit repeats, optionally count only net increments."""
    def __init__(self, incremental=False):
        super().__init__()
        self.incremental = incremental

    def observe(self, q):
        key = (q.token, False)
        previous, old = self.state.get(key, (-1, {}))
        if q.packet < previous:
            raise ValueError("Out-of-order sale book")
        if q.packet == previous:
            return old
        def debit(price, size):
            old_size, used = old.get(price,(0,0))
            if old_size == size:
                return used
            if self.incremental:
                return min(size, used)
            return 0
        levels = {p:(n,debit(p,n)) for p,n in q.bid}
        self.state[key] = (q.packet,levels)
        return levels

    def sell(self, q, units, slicing=False, commit=False):
        levels = self.observe(q)
        capacity = sum(n-d for n,d in levels.values())//LOT*LOT
        requested = min(units,capacity) if slicing else units
        if not 0 < requested <= capacity:
            return []
        remaining, legs = requested, []
        for p,(n,d) in levels.items():
            fill = min(n-d,remaining)
            if fill:
                legs.append((p,fill))
                if commit:
                    levels[p] = (n,d+fill)
                remaining -= fill
            if not remaining:
                break
        return legs

    def snapshot(self):
        return [(token,packet,list(levels.items())) for (token,_), (packet,levels) in self.state.items()]

    @classmethod
    def restore(cls, rows, incremental=False):
        instance = cls(incremental)
        for token,packet,levels in rows:
            instance.state[(token,False)] = (packet,{p:tuple(x) for p,x in levels})
        return instance

def value(q, units, fee):
    if q is None:
        return None
    legs = SellDepth().sell(q,units)
    if not legs:
        return None
    gross = sum(p*n for p,n in legs)
    return gross-fee.all(gross,False)

def reserve(lots, limit, fee):
    premium = limit*LOT*lots
    return (premium+fee.all(premium,True)+lots-1)//lots

def size(q, limit, fee, room, profile):
    cap = min(sum(n for p,n in q.ask if p<=limit)//LOT, room//(limit*LOT+fee.fixed))
    if profile == "one":
        cap = min(cap,1)
    while cap and cap*(reserve(cap,limit,fee)+fee.fixed)>room:
        cap -= 1
    return cap

def noise(tape, entry, units, fee):
    values = []
    end = int(ceil(entry.recv))
    for i in range(end-60,end-3):
        a,b = tape.at(entry.token,i,strict=True),tape.at(entry.token,i+3,strict=True)
        va,vb = value(a,units,fee),value(b,units,fee)
        if va is not None and vb is not None and a.packet != b.packet:
            values.append(max(0,va-vb))
    values.sort()
    return (values[ceil(.9*len(values))-1] if len(values)>=20 else None,len(values))

def manage(tape, thesis, entry, units, premium, buy_fee, fee, policy, flat=FLAT):
    end = min(entry.recv+480,flat)
    initial_value = value(entry,units,fee)
    at_decision = tape.at(entry.token,thesis.cue.clock)
    one_friction = None
    if usable(at_decision):
        from reactive46 import friction
        one_friction = units*friction(at_decision,fee)
    ltp_peak = entry.trade if isfinite(entry.trade) else 0
    bid_peak = initial_value
    mid_peak = sum((entry.bid[0][0],entry.ask[0][0]))/2 if usable(entry) else None
    spread = entry.ask[0][0]-entry.bid[0][0] if usable(entry) else None
    net_peak = 0
    pairs = None
    noise_value = None
    if policy == "noise":
        noise_value,pairs = noise(tape,entry,units,fee)
    pending = None
    missing = marks = 0
    def result(clock, reason):
        return dict(decided=clock,reason=reason,usable_marks=marks,missing_depth_marks=missing,
                    noise_pairs=pairs,prior_noise=noise_value)
    if policy=="noise" and noise_value is None:
        return result(None,"UNSUPPORTED_NOISE")
    if policy in ("ltp","bid","spread","trail_friction","noise","friction_dip") and one_friction is None:
        return result(None,"UNSUPPORTED_ENTRY_FRICTION")
    if policy in ("boundary","boundary_confirm","midpoint") and thesis.boundary is None:
        return result(None,"UNSUPPORTED_BOUNDARY")
    last_ltp = ltp_peak
    option_events = ((q.recv,0,q) for q in tape.events(entry.token,entry.recv+1e-9,end))
    market_events = (((x.recv,1,x) for x in tape.events(tape.spot,entry.recv+1e-9,end))
                     if policy in ("boundary","boundary_confirm","midpoint") else ())
    for when,kind,q in merge(option_events,market_events,key=lambda z:z[:2]):
        if kind==1:
            x = q
            if not isfinite(x.trade):
                pending = None
                continue
            if policy=="midpoint" and thesis.side*(x.trade-thesis.midpoint)>=0:
                return result(when,"MIDPOINT")
            if policy=="midpoint" or thesis.side*(x.trade-thesis.boundary)>=0:
                pending = None
                continue
            if policy=="boundary":
                return result(when,"BOUNDARY")
            current = value(tape.at(entry.token,when),units,fee)
            if current is None:
                pending = None
                continue
            if (pending is not None and x.recv-pending.recv>=1 and x.exch>pending.exch
                    and x.trade!=pending.trade and initial_value is not None and current<initial_value):
                return result(when,"CONFIRMED_BOUNDARY")
            if pending is None:
                pending = x
            continue
        current = value(q,units,fee)
        if isfinite(q.trade):
            last_ltp = q.trade
            ltp_peak = max(ltp_peak,q.trade)
        if current is None:
            missing += 1
            pending = None
            if policy=="ltp" and (ltp_peak-last_ltp)*100*units>=one_friction:
                return result(q.recv,"LTP_RETREAT")
            continue
        marks += 1
        net = current-premium-buy_fee
        bid_peak = current if bid_peak is None else max(bid_peak,current)
        net_peak = max(net_peak,net)
        if 100*net<=-35*premium:
            return result(q.recv,"NET_STOP")
        if policy not in ("trail_native","trail_friction","noise","friction_dip","midpoint") and 2*net>=premium:
            return result(q.recv,"NET_TARGET")
        if policy == "ltp" and (ltp_peak-last_ltp)*100*units >= one_friction:
            return result(q.recv,"LTP_RETREAT")
        if policy in ("bid","spread","friction_dip"):
            retreat = bid_peak-current>=one_friction
            mid = (q.bid[0][0]+q.ask[0][0])/2 if usable(q) else None
            if mid is not None:
                mid_peak = mid if mid_peak is None else max(mid_peak,mid)
            corroborates = mid is not None and spread is not None and mid_peak-mid>=max(spread,1)
            if retreat and (policy!="spread" or corroborates):
                return result(q.recv,"MID_AND_BID_RETREAT" if policy=="spread" else "SELLABLE_RETREAT")
        if policy.startswith("trail_") or policy == "noise":
            if net_peak*100>=40*premium:
                distance = (net_peak*.4 if policy=="trail_native" else one_friction*2
                            if policy=="trail_friction" else max(one_friction*2,noise_value))
                if net_peak-net>=distance:
                    return result(q.recv,"NET_TRAIL")
    return result(end,"FLAT" if end==flat else "H480")

def liquidate(tape, entry, key, remaining, decision, delay, depth, fee, bank, slicing, after=-1, stop_after=None):
    """Emit one confirmed sale per supported book. Retry the unsold lots."""
    orders = []
    arrival = decision["decided"]+delay
    for q in tape.events(entry.token,arrival,LAST+1e-9):
        if q.packet<=after or q.recv<=decision["decided"] or q.recv>LAST:
            continue
        legs = depth.sell(q,remaining,slicing)
        if not legs:
            continue
        sold = sum(n for _,n in legs)
        sale_id = f"S{key}.{q.packet}"
        bank.record("sell_intent",sale_id,key,sold//LOT)
        assert depth.sell(q,remaining,slicing,commit=True)==legs
        gross = sum(p*n for p,n in legs)
        variable = fee.variable(gross,False)
        bank.record("sell_fill",sale_id,sold//LOT,gross,variable,fee.fixed)
        orders.append(order("SELL",key,q,decision["decided"],arrival,legs,
                            variable+fee.fixed,bank,decision["reason"]))
        remaining -= sold
        if not remaining or (stop_after is not None and len(orders)==stop_after):
            break
    return orders,remaining

def path_marks(tape, entry, units, fee, sales, cash, high, incremental):
    """Mark supported remainder only, with absent marks counted separately."""
    final = sales[-1]["recv"] if sales and sum(x["units"] for x in sales)==units else LAST
    marks = missing = drawdown = 0
    at = 0
    depth = SellDepth(incremental)
    for q in tape.events(entry.token,entry.recv,final+1e-9):
        while at<len(sales) and sales[at]["recv"]<=q.recv:
            sold=sales[at]
            cash += sold["premium"]-sold["fees"]
            units -= sold["units"]
            depth.sell(q,sold["units"],commit=True)
            at += 1
        legs = depth.sell(q,units) if units else []
        gross = sum(p*n for p,n in legs)
        mark = gross-fee.all(gross,False) if legs else None if units else 0
        if mark is None:
            missing += 1
            continue
        marks += 1
        equity = cash+mark
        high = max(high,equity)
        drawdown = max(drawdown,high-equity)
    return marks,missing,drawdown,high

def replay(tape, entries, fee, delay, profile, *, policy="c0", family="", slicing=False,
           earlier=False, incremental=False, dry=False, purchases=None):
    bank = Ledger(OPENING,ALLOWANCE,"FIFO_LOT",1,fee.fixed,"ARCHIVED_PROXY","NFO")
    buy_depth = Depth()
    sell_depth = SellDepth(incremental)
    refused = Counter()
    orders, trace, held = [],[],[]
    peak = count = 0
    high = OPENING
    observed, unknown, drawdown = 0,0,0
    start,end = (MORNING,MORNING_END) if family=="EN522" else (OPEN,END)
    ready = start
    reset = start
    if callable(entries):
        def refresh(now):
            if now<reset:
                return None
            a = bank.amounts()
            return min(a['free'],ALLOWANCE-a['used'])
        entries = entries(refresh)
    fixed = iter(purchases) if purchases is not None else None
    if fixed is not None:
        entries = (row["thesis"] for row in purchases)
    for thesis in entries:
        cue = thesis.cue
        if fixed is None and (cue.clock<ready or cue.anchor<reset):
            refused["BUSY_COOLDOWN_OR_PRIOR_ANCHOR"] += 1
            continue
        if count==6:
            break
        q = tape.at(cue.token,cue.clock)
        if not usable(q) or not start<=cue.clock<end:
            refused["NO_QUOTE_OR_WINDOW"] += 1
            continue
        limit = cue.limit
        amounts = bank.amounts()
        room = min(amounts["free"],ALLOWANCE-amounts["used"])
        lots = size(q,limit,fee,room,profile) if q.ask[0][0]<=limit else 0
        record = next(fixed) if fixed is not None else None
        if record is not None:
            lots = record["lots"]
        if not lots:
            refused["SIZE_CASH_DEPTH_OR_LIMIT"] += 1
            continue
        count += 1
        key = str(count)
        units = lots*LOT
        bank.record("buy_intent","B"+key,key,lots,reserve(lots,limit,fee))
        peak = max(peak,bank.amounts()["used"])
        got = record["fill"] if record else first_fill(tape,cue,cue.clock,delay,units,limit,buy_depth)
        row = dict(key=key,cue=asdict(cue),episode=thesis.episode,side=thesis.side,
                   boundary=thesis.boundary,midpoint=thesis.midpoint,cross=thesis.cross,
                   decision=cue.clock,arrival=cue.clock+delay,ttl=cue.clock+delay+2,
                   lots=lots,limit=limit,result="NONFILL" if got is None else "FUNDED")
        trace.append(row)
        if got is None:
            bank.record("cancel","B"+key)
            ready = reset = row["ttl"]
            refused["ENTRY_NONFILL"] += 1
            continue
        held.append(dict(thesis=thesis,lots=lots,fill=got))
        entry,legs = got
        premium = sum(p*n for p,n in legs)
        buy_fee = fee.all(premium,True)
        bank.record("buy_fill","B"+key,lots,premium,buy_fee)
        orders.append(order("BUY",key,entry,cue.clock,row["arrival"],legs,buy_fee,bank))
        cash_after_buy = bank.cash
        decision = manage(tape,thesis,entry,units,premium,buy_fee,fee,policy,FLAT-3 if earlier else FLAT)
        row["exit"] = decision
        if dry or decision["decided"] is None:
            # Dry runs exercise the exact decision and return no price score.
            if fixed is None:
                break
            # Each matched holding is an independent path in dry activation.
            return row,held
        sold,residue = liquidate(tape,entry,key,units,decision,delay,sell_depth,fee,bank,slicing)
        orders.extend(sold)
        marks,missing,dd,high = path_marks(tape,entry,units,fee,sold,cash_after_buy,high,incremental)
        observed += marks
        unknown += missing
        drawdown = max(drawdown,dd)
        if residue:
            refused["UNRESOLVED_EXIT"] += 1
            break
        reset = sold[-1]["recv"]
        ready = reset+60
    open_lots = sum(len(c.lots) for c in bank.campaigns.values())
    realized = sum(c.realized for c in bank.campaigns.values())
    sweep = max(realized,0)//2 if not open_lots else 0
    result = dict(opening=OPENING,cash=bank.cash,realized_net=realized,
                  open_lots=open_lots,risk_peak=peak,trace=trace,orders=orders,
                  gross_premium_flow=sum(o["premium"]*(1 if o["side"]=="SELL" else -1) for o in orders),
                  total_fees=sum(o["fees"] for o in orders),final_risk=bank.amounts(),
                  retained_cash=bank.cash-sweep,sweep=sweep,drawdown=drawdown,observed_marks=observed,
                  unknown_marks=unknown,attempts=dict(refused),journal=bank.snapshot(),
                  closed_campaigns=sum(not c.lots for c in bank.campaigns.values()))
    return result,held

def paired(tape, record, fee, delay, policy, liquidate_now=True):
    """One identical initial packet and cost in a reset single-campaign book."""
    family = record["thesis"].episode.split(":")[0]
    return replay(tape,[],fee,delay,"one",policy=policy,family=family,
                  dry=not liquidate_now,purchases=[record])[0]

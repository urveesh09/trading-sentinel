"""Recompute fills, FIFO risk and cash from immutable receipts."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path
import sys

from study49 import HERE, EXITS, SOURCES, fees, read, write
from quotes46 import LOT, LAST, Tape
from test_capital39 import oracle

def audit(tape,row,fee):
    cash=row["opening"]
    inventory=Counter()
    orders=set()
    funded={}
    book={}
    realized=0
    campaign_cost={}
    trace={x["key"]:x for x in row["trace"]}
    journal=row["journal"]
    prefixes=[tuple(oracle(journal["config"],journal["journal"][:i])[:4])
              for i in range(1,len(journal["journal"])+1)]
    assert all(used<=1_000_000 and free>=0 for _,free,used,_ in prefixes)
    assert row["risk_peak"]==max((r[2] for r in prefixes),default=0)
    for o in row["orders"]:
        key=o["key"]
        action=trace[key]
        q=tape.row(o["token"],o["packet"])
        assert q and o["recv"]==q.recv and q.exch==o["exch"]
        assert 0<=q.recv-q.exch<=2
        assert o["decision"]<o["arrival"]<=q.recv<=LAST
        signature=(q.token,q.packet,o["side"])
        assert signature not in orders
        orders.add(signature)
        buying=o["side"]=="BUY"
        levels=dict(q.ask if buying else q.bid)
        prices=[p for p,_ in o["levels"]]
        assert prices==sorted(set(prices),reverse=not buying)
        p=sum(price*n for price,n in o["levels"])
        size=sum(n for _,n in o["levels"])
        assert p==o["premium"] and size==o["units"] and size>0 and size%LOT==0
        assert all(0<n<=levels[price] for price,n in o["levels"])
        rate=Decimal(str(fee.buy_rate if buying else fee.sell_rate))
        charge=fee.fixed+int((Decimal(p)*rate).quantize(Decimal(1),rounding=ROUND_HALF_EVEN))
        assert charge==o["fees"]
        if buying:
            assert q.packet>action["cue"]["packet"] and q.token==action["cue"]["token"]
            assert o["decision"]==action["decision"] and q.recv<=action["ttl"]
            assert max(prices)<=action["limit"] and size==action["lots"]*LOT
            inventory[key]=size
            funded[key]=q.token
            cash-=p+charge
            campaign_cost[key]=p+charge
        else:
            assert inventory[key]>=size and funded[key]==q.token
            assert o["decision"]==action["exit"]["decided"] and o["reason"]==action["exit"]["reason"]
            inventory[key]-=size
            cash+=p-charge
            n=size//LOT
            assert book[key]
            realized+=p-charge-sum(book[key][:n])
            del book[key][:n]
        if buying:
            unit,rest=divmod(campaign_cost[key],size//LOT)
            book[key]=[unit+(i<rest) for i in range(size//LOT)]
        assert cash==o["cash"] and 0<=o["risk"]<=row["risk_peak"]
    assert row["realized_net"]==realized and cash==row["cash"]
    assert sum(inventory.values())==LOT*row["open_lots"]
    assert row["opening"]+row["gross_premium_flow"]-row["total_fees"]==cash
    if prefixes:
        assert prefixes[-1]==(cash,row["final_risk"]["free"],row["final_risk"]["used"],row["final_risk"]["loss"])
    return len(row["orders"])

def walk(value):
    if isinstance(value,dict):
        if "orders" in value and "journal" in value:
            yield value
        else:
            for node in value.values():
                yield from walk(node)
    elif isinstance(value,list):
        for node in value:
            yield from walk(node)

def verify(families):
    tape=Tape()
    costs=fees()
    result={}
    for family in families:
        rows=read(HERE/f"{family}-Q.json")
        books=orders=0
        for key,tree in rows.items():
            fee=costs[key.split("|")[-1]]
            for row in walk(tree):
                orders+=audit(tape,row,fee)
                books+=1
        result[family]={"books":books,"orders":orders}
    return result

if __name__=="__main__":
    print(verify(sys.argv[1:] or [*SOURCES,*EXITS,"EN542"]))

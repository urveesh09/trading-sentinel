"""Same-contract batch economics on frozen direct-net intentions."""
from collections import Counter, defaultdict
from dataclasses import asdict

import numpy as np

from common42 import A, ARMS, CELLS, HERE, R, books, freeze, guard, record
from action41 import C
from capital39 import Ledger
from deadline42 import prior_actions
from execution42 import action_for, economics, evaluate
from models42 import reference_panel
from test_capital39 import oracle
from wallet40 import metrics

STAGE = "size"


def reserve_parts(t, price, lots):
    gross, fee = economics(t, price, True, lots)
    fixed = C.L.paise(R.L4.spec_of(t).order)
    # Buy/sell are each one all-or-none simulated order; capital oracle preserves
    # a fixed sale fee per held lot as an extra conservative constraint.
    return (gross+fee+lots-1)//lots, fixed


def day(t, actions, arm, opening, budget, lots, cap):
    spec = R.L4.spec_of(t)
    fixed = C.L.paise(spec.order)
    ledger = Ledger(opening,budget,"FIFO_LOT",1,fixed,"NORMALIZED_M_BATCH",spec.exchange)
    pending, decisions, orders, marks, current = defaultdict(list), [], [], [], {}
    groups, counts = defaultdict(list), Counter()
    usedpeak = openpeak = 0
    for a in actions:
        groups[a.bar].append(a)
    for i in range(t.n):
        for kind,key,a,out in sorted(pending.pop(i,())):
            if kind == 0:
                gross, fee = economics(t,out.sell,False,lots)
                ledger.record("sell_fill","S"+key,lots,gross,fee-fixed,fixed)
                del current[key]
                orders.append(dict(kind="SELL",key=key,bar=i,decision=out.decision,price=out.sell,
                                   gross=gross,fee=fee,cash=ledger.cash,lots=lots,reason=out.reason,mark=out.trigger_net))
            elif kind == 1:
                gross,fee=economics(t,out.buy,True,lots)
                ledger.record("buy_fill","B"+key,lots,gross,fee)
                current[key]=a
                orders.append(dict(kind="BUY",key=key,bar=i,decision=a.bar,price=out.buy,
                                   gross=gross,fee=fee,cash=ledger.cash,lots=lots))
            elif kind == 2:
                ledger.record("cancel","B"+key)
                counts["NONFILL"] += 1
            else:
                ledger.record("sell_intent","S"+key,key,lots)
                decisions.append((key,i,out.reason,out.trigger_net))
            limits=ledger.amounts()
            usedpeak=max(usedpeak,limits["used"])
            openpeak=max(openpeak,limits["open_cost"])
        if orders:
            values=[ledger.cash-opening]*2
            for key,a in current.items():
                for col,pos in ((2,0),(3,1)):
                    x=t.q[i,a.j,col]
                    if np.isfinite(x) and x>0:
                        bid=R.L4.bid_of(x)
                        gross,fee=economics(t,bid,False,lots)
                        values[pos]+=max(0,gross-fee)
                    elif pos==1:
                        values[pos]+=sum(ledger.campaigns[key].lots)
            marks.append((i,*values))
        for a in groups.get(i,()):
            counts["REQUESTED"] += 1
            unit,_=reserve_parts(t,a.limit,lots)
            if (unit+fixed)*lots > cap:
                counts["TICKET_CAP"] += 1
                continue
            key=str(ledger.buy_intents)
            if not ledger.can_buy(key,lots,unit):
                counts["RISK_OR_SLOT"] += 1
                continue
            ledger.record("buy_intent","B"+key,key,lots,unit)
            counts["ATTEMPT"] += 1
            decisions.append((key,i,"BUY_INTENT",asdict(a)))
            usedpeak=max(usedpeak,ledger.amounts()["used"])
            out=evaluate(t,a,arm,lots=lots)
            if out.filled is None:
                pending[out.cancel_at].append((2,key,a,out))
            else:
                pending[out.filled].append((1,key,a,out))
                if out.decision is not None:
                    pending[out.decision].append((3,key,a,out))
                if out.sold is not None:
                    pending[out.sold].append((0,key,a,out))
    assert not pending
    snap=ledger.snapshot()
    if snap["journal"]:
        rebuilt=oracle(snap["config"],snap["journal"])
        assert rebuilt[0]==ledger.cash and rebuilt[2]==ledger.amounts()["used"]
    else:
        assert ledger.cash==opening and not orders
    return dict(day=t.day,opening=opening,budget=budget,cash=ledger.cash,net=ledger.cash-opening,
                unresolved=len(current),unresolved_paid=sum(sum(ledger.campaigns[k].lots) for k in current),
                campaigns=len(ledger.campaigns),orders=orders,decisions=decisions,risk_peak=usedpeak,
                exposure_peak=openpeak,actions=dict(counts),journal=snap,marks=marks,
                expenses=sum(o["fee"] for o in orders),turnover=sum(o["gross"] for o in orders if o["kind"]=="BUY"))


def path(book, acts, arm, floor, lots, cap):
    pnl, sweep, peak, high, dd = 0,0,A.OPENING,0,0
    blocked=False
    rows=[]
    for t in book:
        cash=A.OPENING+pnl-sweep
        budget,peak,_=A.allowance(cash,peak,floor)
        row=day(t,acts.get(t.day,()),arm,cash,0 if blocked else budget,lots,cap)
        for _,low,close in row["marks"]:
            dd=max(dd,high-(pnl+low))
            high=max(high,pnl+close)
        pnl+=row["net"]
        dd=max(dd,high-pnl)
        high=max(high,pnl)
        sweep=max(sweep,pnl//2)
        blocked |= bool(row["unresolved"])
        rows.append(row)
    result=metrics(rows,dd)
    result.update(ending_cash=A.OPENING+pnl-sweep,vault=sweep,
                  premium_turnover=sum(r["turnover"] for r in rows))
    result["net_per_premium"] = result["net"]/result["premium_turnover"] if result["premium_turnover"] else None
    return dict(metrics=result,days=rows)


def cfgs():
    for cell in CELLS["EN473"]:
        for h in (40,20):
            yield dict(id=cell["id"] if h == 40 else "TRANSFER_"+cell["id"], horizon=h, **cell["parameters"])


def intents(u,h):
    _, old=prior_actions(u,h,reference_panel(h,0))
    return {d:[action_for(a,1) for a in arr] for d,arr in old.items()}


def prepare():
    from test_entry40 import fixture
    from action41 import bind
    t=fixture()
    a=action_for(bind(t,C.Event(25,1,25),source="FIXTURE",horizon=20,take_profit=False)[1],1)
    t.q[:,:,0]=75
    one=day(t,[a],"ordinary",A.OPENING,1_000_000,1,1_000_000)
    two=day(t,[a],"ordinary",A.OPENING,1_000_000,2,1_000_000)
    if not two["orders"]:
        # Same instrument under a known affordable synthetic price.
        a=type(a)(**(vars(a)|dict(limit=70.)))
        t.q[:,:,0]=68.
        one=day(t,[a],"ordinary",A.OPENING,1_000_000,1,1_000_000)
        two=day(t,[a],"ordinary",A.OPENING,1_000_000,2,1_000_000)
    assert len(one["orders"])==len(two["orders"])==2
    assert two["expenses"] < 2*one["expenses"]
    assert two["turnover"] == 2*one["turnover"]
    counts={}
    for c in cfgs():
        for u,book in books().items():
            acts=intents(u,c["horizon"])
            counts[f"{u}|{c['id']}"] = dict(intent=sum(map(len,acts.values())),
                ticket_support=sum(sum(reserve_parts(t,a.limit,c["lots"]))*c["lots"] <= 100*c["ticket_cap_rupees"]
                                   for t in book for a in acts.get(t.day,())))
    freeze(STAGE,("size42.py","execution42.py","deadline42.py","models42.py","parity42.json"),list(cfgs()),counts)


def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("prepare","score"))
    if p.parse_args().phase=="prepare":
        return prepare()
    guard(STAGE)
    out=HERE/"EN473-index.json"
    assert not out.exists()
    result={}
    for cfg in cfgs():
        for u,book in books().items():
            acts=intents(u,cfg["horizon"])
            raw={m:{a:path(book,acts,a,f,cfg["lots"],100*cfg["ticket_cap_rupees"]) for a in ARMS}
                 for m,f in A.MANDATES.items()}
            key=f"{u}|{cfg['id']}"
            result[key] = {**record(STAGE,key,raw),
                           "paths":{m:{a:r["metrics"] for a,r in rows.items()} for m,rows in raw.items()}}
            print(key,flush=True)
    R.atomic(out,result)


if __name__=="__main__":
    main()

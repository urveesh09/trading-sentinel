"""Connect the amended shared session allowance to P21 source expression."""
from collections import Counter
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import sys
from unittest.mock import patch

from common46 import HERE, ROUND44, ROUND45, freeze, guard, read, write, sha
import economics45 as E
from contracts47 import session_allowance, intent_allowance
from economics43 import bridge, oracle, timed_plans
from intent44 import market_plans
from signals22 import D

PROFILES={"budget_one_lot":(10_000,True),"full_remaining":(10_000,False),
          "half_initial":(5_000,False)}
SETUP=dict(reference="Exact dated-lot dated-charge P21, retained EN502 common panel",
           profiles={k:list(v) for k,v in PROFILES.items()},
           traces="Current spendable cash and shared FIFO remaining risk at every submission. Archived market thesis, reach, OTM premium bands and late own-option/futures proof.",
           safety="No permanent floor, fixed ticket, one-third-cash or account drawdown admission brake. Named one-lot diagnostic only.",
           management="Retain archived P21 entry hooks, runner, add permission and native minute exit; 15:13 flat request, sales no later than 15:14 bar open.",
           volume="Raw as units with original participation; unit and broker charges remain unverified. Research replay on exposed dates.",
           sweep="50 percent cumulative realized profit at session boundaries; segregated profits are never reused within a session.",
           no_calibrated_fraction="No independent prior calibration support.")

def settings():
    return E.config_rows()["P21"]

def thesis(t,sp):
    c,s=settings()
    with patch.object(E.ENGINE.L4,"spec_of",lambda _:sp), E.P.scope(t,s,c):
        return market_plans(t,"P21",s)

def room(bank,fraction=10_000):
    ledger=bank["ledger39"]
    amounts=ledger.amounts()
    return intent_allowance(session_limit=ledger.allowance,committed_risk=amounts["used"],
        spendable_cash=amounts["free"],fraction_bps=fraction)

def expression(t,i,raw,sp,limit_paise,cash_paise):
    if not limit_paise or not E.ENGINE.L4._avail(t,i,raw["d"]):
        return None
    meta=deepcopy(raw["meta"])
    # Original chooser receives actual available rupees. Its returned order size
    # is deliberately ignored; the FIFO dispatcher owns executed quantities.
    cap=limit_paise//(sp.lot*5)+1
    rule=replace(raw["r"],max_lots=cap,flat=min(913,raw["r"].flat))
    result=D.A.P.pick(sp,t,i,raw["d"],rule,limit_paise/100,cash_paise/100,meta,[],D.config("LEASE",t))
    if result is None:
        return None
    j,_,price=result
    return dict(raw,j=int(j),limit=float(price),meta=meta,r=rule,raw22=False)

def simulate(t,sp,plans,arm,opening,limit,profile):
    engine=E.ENGINE
    hook=engine.H29
    c,s=settings()
    s=deepcopy(s)
    fraction,one=PROFILES[profile]
    s.update(initial_cap=10_000,add_cap=10_000,guard_fraction=0,cash_ceiling="OWN_CASH_ONLY",
             controller="SHARED_SESSION_FIFO",initial_lots20="ONE" if one else "FIT",
             add_lots20="ONE" if one else "FIT")
    old_entry=hook.entry
    ratios=[]
    skipped=Counter()
    def bind(tape,i,raw,context,entry,st=None):
        b=st["bank"]
        cap=room(b,fraction)
        free=b["ledger39"].amounts()["free"]
        choice=expression(tape,i,raw,sp,cap,free)
        if choice is None:
            skipped["NO_EXPRESSION"]+=1
            return None
        ratios.append(dict(decision=int(i),side=int(raw["d"]),sleeve=raw["meta"].get("sleeve15"),
                           selected=tape.symbols[choice["j"]],ceiling=choice["limit"],
                           allocation=cap,free=free,
                           remaining=room(b)))
        return old_entry(tape,i,choice,context,entry,st=st)
    def cap(tape,i,st,raw,ignored):
        return room(st["bank"],fraction)
    with (patch.object(engine.L4,"spec_of",lambda _:sp),E.P.scope(t,s,c),bridge(t,"FIFO_LOT",1),
          patch.object(hook,"entry",bind),patch.object(hook,"plan_cap",cap),
          patch.object(hook,"sell_ready",lambda tape,i,state:engine.C24.open_minute(tape,i)<=914)):
        z=engine.run(t,s,E.P.F.signature(s),c.id,arm,opening/100,limit/100,planmap=timed_plans(plans))
    return z,ratios,dict(skipped)

def extract(t,sp,arm,opening,limit,profile,plans):
    z,bindings,skip=simulate(t,sp,plans,arm,opening,limit,profile)
    bank=z["bank"]
    ledger=bank["ledger39"]
    journal=ledger.snapshot()
    if journal["journal"]:
        assert oracle(journal["config"],journal["journal"])[0]==bank["cash"]
    slots={p["pid"]:p["j"] for g in z["groups"] for p in g["positions"]}
    orders=[]
    above_cap=above_three=0
    initial_out=[]
    for event in bank["events"]:
        order=dict(event,contract=t.symbols[slots[event["pid"]]],units=event["lots"]*sp.lot)
        orders.append(order)
        if event["side"]!="BUY":
            continue
        amount=event["lots"]*E.ENGINE.L4.reserve(sp,event["price"],1)
        initial=event["pid"].endswith(":0")
        above_cap+=amount>2500
        above_three+=event["lots"]>3
        if initial:
            initial_out.append(dict(clock=int(t.minute[event["decision_i"]]),symbol=order["contract"], lots=event["lots"]))
    cash=bank["cash"]
    gross=sum(o["premium"]*(1 if o["side"]=="SELL" else -1) for o in orders)
    fees=sum(o["fees"] for o in orders)
    assert gross-fees==cash-opening and 0<=bank["max_committed"]<=limit
    return dict(day=t.day,opening=opening,budget=limit,cash=cash,net=cash-opening,gross=gross,fees=fees,
                risk_peak=bank["max_committed"],unresolved=z["unresolved"],campaigns=len(z["groups"]),
                orders=orders,selected=bindings,skip=skip,initials=initial_out,above_cap=above_cap,above_three=above_three,
                source_clocks=[int(t.minute[i]) for i in plans],journal=journal)

def panes(index):
    config,s=settings()
    for t,sp,legacy in E.period(index,"common"):
        p=thesis(t,sp)
        yield t,sp,legacy,p

def counts(index):
    out={}
    for t,sp,legacy,raw in panes(index):
        with patch.object(E.ENGINE.L4,"spec_of",lambda _:sp):
            assert set(legacy)<=set(raw),(index,t.day,sorted(set(legacy)-set(raw)))
            old={}
            new={}
            for i,p in raw.items():
                pref=sp.lot
                d=p["d"]
                for label,amount,bag in (("legacy",250_000,old),("rev",1_000_000,new)):
                    if (q:=expression(t,i,p,sp,amount,3_000_000)) is None:
                        continue
                    lot_room=round(E.ENGINE.L4.reserve(sp,q["limit"],1)*100)
                    if lot_room<=amount:
                        bag[i]=[t.symbols[q["j"]],q["limit"],int(d),pref,
                               int(t.q[i,q["j"],4]*.2)//pref,lot_room]
            out[t.day]=dict(thesis=len(raw),legacy_map=len(legacy),full_room=new,
                            cap_diagnostic_original_2500=old)
    return out

def wallet(index,profile,arm,table):
    pnl=sweep=0
    invalid_carry=False
    peak=0
    worst_dd=0
    out=[]
    for t,sp,legacy,raw in table:
        cash=3_000_000+pnl-sweep
        limit=0 if invalid_carry else session_allowance(cash)
        z=extract(t,sp,arm,cash,limit,profile,raw)
        out.append(z)
        pnl+=z["net"]
        sweep=max(sweep,pnl//2)
        peak=max(peak,pnl)
        worst_dd=max(worst_dd,peak-pnl)
        invalid_carry|=bool(z["unresolved"])
        assert profile!="budget_one_lot" or all(o["lots"]==1 for o in z["orders"] if o["side"]=="BUY")
    ranked=sorted((r["net"] for r in out if r["net"]>0),reverse=True)
    return dict(rows=out,summary=dict(net=pnl, ending_retained=3_000_000+pnl-sweep,sweep=sweep,
        gross=sum(z["gross"] for z in out),fees=sum(z["fees"] for z in out),
        worst=min(z["net"] for z in out),cash_close_drawdown=worst_dd,
        above_cap=sum(z["above_cap"] for z in out),above_three=sum(z["above_three"] for z in out),
        per_year={year:sum(z["net"] for z in out if z["day"].startswith(year)) for year in sorted({z["day"][:4] for z in out})},
        positive=sum(z["net"]>0 for z in out),negative=sum(z["net"]<0 for z in out),
        funded=sum(z["campaigns"]>0 for z in out),unresolved=sum(z["unresolved"] for z in out),
        buys=sum(o["side"]=="BUY" for z in out for o in z["orders"]),
        peak=max(z["risk_peak"] for z in out),without_top={n:pnl-sum(ranked[:n]) for n in (1,2,5)}))

def main(command,index=None):
    if command=="freeze":
        bound=read(ROUND45/'economics-v2-freeze.json')['settings']
        for idx in E.INDICES:
            report=counts(idx)
            write(HERE/f"budget-counts-{idx}.json",report)
            print(idx,len(report),sum(z["thesis"] for z in report.values()),sum(z["legacy_map"] for z in report.values()),
                  sum(len(z["full_room"]) for z in report.values()),flush=True)
        tape,sp,_,_=next(panes("NIFTY"))
        for profile in PROFILES:
            z=extract(tape,sp,"ordinary",3_000_000,1_000_000,profile,{})
            assert z["cash"]==3_000_000 and not z["selected"] and not z["skip"]
        freeze("budget-v3",[Path(__file__),HERE/"test_budget46.py",ROUND45/"economics45.py",ROUND44/"intent44.py",
               Path(E.ENGINE.H29.__file__),Path(D.__file__),Path(D.A.P.__file__),
               HERE/"budget-counts-NIFTY.json",HERE/"budget-counts-SENSEX.json"],SETUP|dict(inputs=bound))
    else:
        assert guard("budget-v3")==SETUP|dict(inputs=read(ROUND45/"economics-v2-freeze.json")["settings"])
        table=list(panes(index))
        report={}
        control=read(ROUND44/"_local"/f"economic-orders-{index}-P21.json")["lanes"]["RAW_UNITS|BASE"]
        for arm in E.ARMS:
            report[arm]={}
            for name in PROFILES:
                result=wallet(index,name,arm,table)
                a={r["day"]:r for r in control[arm]["PRIMARY"]["rows"]}
                b={r["day"]:r for r in result["rows"]}
                assert a.keys()==b.keys()
                result["summary"]["new_funded"]=[d for d in a if a[d]["campaigns"]==0 and b[d]["campaigns"]>0]
                result["summary"]["lost_funded"]=[d for d in a if a[d]["campaigns"]>0 and b[d]["campaigns"]==0]
                report[arm][name]=result
                print(index,arm,name,result["summary"],flush=True)
        write(HERE/"_local"/f"budget-{index}.json",report)
        write(HERE/f"budget-{index}-summary.json",dict(
            raw_sha256=sha(HERE/"_local"/f"budget-{index}.json"),
            results={a:{k:v["summary"] for k,v in q.items()} for a,q in report.items()}))

if __name__=="__main__":
    main(*sys.argv[1:])

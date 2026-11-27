"""Same-wallet diagnostic across irrevocably reserved source sleeves."""
from collections import Counter, defaultdict
from pathlib import Path
import sys
from unittest.mock import patch

from common44 import ARMS, HERE, freeze, guard, read, sha, write
from economic44 import config_rows, input_binding, series, physical
from economics43 import ENGINE, FLOORS, replay, source_map, oracle, old_risk
from common43 import A
from capital39 import Ledger

PAIRS = (("P21","L"),("P21","B"),("B","L"))
SETUP = dict(pairs=PAIRS, opening=A.OPENING, floor=FLOORS["PRIMARY"],
             per_sleeve="half of shared allowance, no transfers or same-day profit replenishment",
             ordering="registered pair order breaks simultaneous execution ties; exact source-specific exits",
             capacity="same bar/symbol fills subtract from the capacity offered to the later sleeve",
             joint_risk="all reservations, cancellations and confirmations merged into one real FIFO journal",
             controls=["reserved identical standalone alternatives at the same opening", "standalone full allowance at same opening"],
             inherited_data="dated lot and public cost components, RAW_UNITS minute proxy",
             qualification="diagnostic only; no independent physical volume, complete Q cohort or prospective proof")


def caches(index):
    result = []
    configs = config_rows()
    for old, spec in series(index):
        t = physical(old,spec.lot,"RAW_UNITS")
        plans = {s:source_map(t,c,z,spec) for s,(c,z) in configs.items()}
        result.append((t,spec,plans))
    return result


def run_source(t,spec,plans,config,setting,arm,opening,allowance,already=None,record=False):
    heads = {"i":-1}
    actions = []
    old_tick = ENGINE.H29.tick
    old_exec = ENGINE.I.execute
    old_record = Ledger.record
    deducted = Counter()

    def tick(tape,i,st):
        heads["i"] = i
        return old_tick(tape,i,st)

    def execute(tape,i,j,side,scenario,want,used,*args):
        consumed = already.get((i,j),0)
        if not consumed:
            return old_exec(tape,i,j,side,scenario,want,used,*args)
        quantity, price = old_exec(tape,i,j,side,scenario,want,used,*args)
        pooled = dict(used)
        pooled[j] = used.get(j,0)+consumed
        n,px = old_exec(tape,i,j,side,scenario,want,pooled,*args)
        if n<quantity or px!=price:
            deducted[side] += 1
        return n,px

    def journal(ledger,operation,*args):
        result = old_record(ledger,operation,*args)
        actions.append((heads["i"],operation,*args))
        return result

    with patch.object(ENGINE.H29,"tick",tick):
        with patch.object(ENGINE.I,"execute",execute if already else old_exec):
            with patch.object(Ledger,"record",journal if record else old_record):
                row = replay(t,config,setting,plans,spec,arm,opening,allowance)
    return row,actions,dict(deducted)


def namespaced(source,event):
    i,action,order,*args = event
    if action in ("buy_intent","sell_intent"):
        args[0] = f"{source}:{args[0]}"
    return (action,f"{source}:{order}",*args)


def shared(opening,budget,spec,paths):
    joint = Ledger(opening,budget,"FIFO_LOT",2,old_risk.paise(spec.order),
                   "DATED_STATUTORY_LEGACY_BROKER",spec.exchange)
    entries = [(event[0],position,k,source,event) for position,(source,events) in enumerate(paths)
               for k,event in enumerate(events)]
    risk_peak=0
    steps=[]
    for i,_,_,source,event in sorted(entries):
        named=namespaced(source,event)
        joint.record(*named)
        amounts=joint.amounts()
        risk_peak=max(risk_peak,amounts["used"])
        steps.append((i,source,*named,joint.cash,amounts["used"],amounts["free"]))
    snapshot=joint.snapshot()
    if snapshot["journal"]:
        cash,_,used,*_=oracle(snapshot["config"],snapshot["journal"])
        assert (cash,used)==(joint.cash,joint.amounts()["used"])
    return joint.cash,joint.quarantine,risk_peak,steps


def campaigns(orders):
    book={}
    for row in orders:
        group=book.setdefault(row["gid"],dict(net=0,contract=row["contract"],intent=row["decision_i"]))
        group["net"]+=(row["premium"] if row["side"]=="SELL" else -row["premium"])-row["fees"]
    return {(v["intent"],v["contract"]):v["net"] for v in book.values()}


def one_day(t,sp,maps,pair,configs,arm,opening,budget):
    used=Counter()
    sleeves={}
    paths=[]
    slot=(budget+1)//2, budget//2
    for j,source in enumerate(pair):
        c,s=configs[source]
        look={"t":t,"spec":sp,"plans":maps[source],"config":c,"setting":s,
               "arm":arm,"opening":opening}
        real,events,deducted=run_source(**look,allowance=slot[j],already=used,record=True)
        same,_,_=run_source(**look,allowance=slot[j])
        full,_,_=run_source(**look,allowance=budget)
        path=campaigns(real["orders"])
        match=campaigns(same["orders"])
        against=campaigns(full["orders"])
        lost=[dict(intent=i,contract=code,net=val) for (i,code),val in match.items()
              if (i,code) not in path and val>0]
        lost_full=[dict(intent=i,contract=code,net=val) for (i,code),val in against.items()
                   if (i,code) not in path and val>0]
        sleeves[source]=dict(actual=real,same_risk_control=same,full_risk_control=full,capacity_refusals=deducted,
                             displaced_winners=lost,displaced_vs_full=lost_full)
        paths.append((source,events))
        lookup={symbol:k for k,symbol in enumerate(t.symbols)}
        used.update(Counter({k:sum(o["lots"] for o in real["orders"] if (o["i"],lookup[o["contract"]])==k)
                             for k in {(o["i"],lookup[o["contract"]]) for o in real["orders"]}}))
    closing,locked,risk,entries=shared(opening,budget,sp,paths)
    assert closing-opening==sum(x["actual"]["net"] for x in sleeves.values())
    keys=[{o["contract"] for o in sleeves[s]["actual"]["orders"] if o["side"]=="BUY"} for s in pair]
    return dict(day=t.day,opening=opening,budget=budget,net=closing-opening,closing=closing,
                quarantined_intraday=locked,risk_peak=risk,merged_journal=entries,per_sleeve=sleeves,
                duplicate_contracts=sorted(keys[0]&keys[1]),
                source_clock_conflicts=sorted(set(maps[pair[0]])&set(maps[pair[1]])),
                unresolved=sum(x["actual"]["unresolved"] for x in sleeves.values()))


def wallet(panes,pair,configs,arm):
    pnl=retained=0
    peak=A.OPENING
    held=False
    days=[]
    for t,sp,plans in panes:
        cash=A.OPENING+pnl-retained
        allowance,peak,_=A.allowance(cash,peak,FLOORS["PRIMARY"])
        if held:
            allowance=0
        d=one_day(t,sp,plans,pair,configs,arm,cash,allowance)
        pnl+=d["net"]
        retained=max(retained,pnl//2,0)
        held|=bool(d["unresolved"])
        days.append(d)
    wins=sorted((r["net"] for r in days if r["net"]>0),reverse=True)
    stats=dict(dates=len(days),net=pnl,liquid=A.OPENING+pnl-retained,locked=retained,
               risk=max(r["risk_peak"] for r in days),worst=min(r["net"] for r in days),
               unresolved=sum(r["unresolved"] for r in days),
               without_top={str(k):pnl-sum(wins[:k]) for k in (1,2,5)},
               dated_source_clashes=sum(bool(r["source_clock_conflicts"]) for r in days),
               duplicate_dates=sum(bool(r["duplicate_contracts"]) for r in days),
               shares={s:dict(net=sum(r["per_sleeve"][s]["actual"]["net"] for r in days),
                              full_risk_control_net=sum(r["per_sleeve"][s]["full_risk_control"]["net"] for r in days),
                              same_risk_control_net=sum(r["per_sleeve"][s]["same_risk_control"]["net"] for r in days),
                              displaced_winners=sum(len(r["per_sleeve"][s]["displaced_winners"]) for r in days),
                              displaced_vs_full=sum(len(r["per_sleeve"][s]["displaced_vs_full"]) for r in days),
                              funded_dates=sum(bool(r["per_sleeve"][s]["actual"]["campaigns"]) for r in days),
                              capacity_refusals=sum(sum(r["per_sleeve"][s]["capacity_refusals"].values()) for r in days))
                       for s in pair})
    return dict(summary=stats,days=days)


def prepare():
    menus={index:caches(index) for index in ("NIFTY","SENSEX")}
    counts={index:{"|".join(pair):sum(bool(set(z[pair[0]])&set(z[pair[1]])) for _,_,z in panes)
                   for pair in PAIRS} for index,panes in menus.items()}
    write(HERE/"portfolio-counts44.json",counts)
    freeze("portfolio",[Path(__file__),HERE/"economic44.py",HERE/"recorded44.json",HERE/"economics-freeze.json",
                         HERE/"portfolio-counts44.json"],SETUP|dict(tapes={u:input_binding([t for t,_,_ in m])
                                                                         for u,m in menus.items()}))


def run(index):
    seal=guard("portfolio")
    panes=caches(index)
    assert seal["tapes"][index]==input_binding([t for t,_,_ in panes])
    configs=config_rows()
    for pair in PAIRS:
        label="_".join(pair)
        out={arm:wallet(panes,pair,configs,arm) for arm in ARMS}
        path=HERE/"_local"/f"portfolio-orders-{index}-{label}.json"
        write(path,out)
        assert all(v["summary"]["risk"]<=1_000_000 for v in out.values())
        write(HERE/f"portfolio-{index}-{label}.json",dict(arms={arm:v["summary"] for arm,v in out.items()},
              raw_sha256=sha(path),qualification="MODELED_PAIR_DIAGNOSTIC"))
        print(index,label,{a:v["summary"]["net"] for a,v in out.items()},flush=True)


if __name__=="__main__":
    if sys.argv[1]=="freeze":
        prepare()
    else:
        run(sys.argv[2])

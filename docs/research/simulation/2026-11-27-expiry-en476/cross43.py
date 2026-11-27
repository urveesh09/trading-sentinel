"""Two-lot source and management attribution on the established M contract."""
from collections import defaultdict
from copy import deepcopy
from itertools import product
import sys
from unittest.mock import patch

from common43 import A, HERE, LOCAL, R, books, freeze, guard, sha, write_once
from economics43 import ARMS, BASE_SPEC, ENGINE, FLOORS, isolated_tape, replay, source_map, wallet
from evidence43 import P, archived

SOURCES=("P21","B")
SETUP=dict(sources=SOURCES,kernels=SOURCES,initial_lots=2,cap_paise=250000,adds=False,
    risk="FIFO_LOT",scope="normalized M with established volume proxy",
    arrival="15:13 exit intent, sale arrival <=15:14",
    isolation="source clock one at a time with fixed opening cash and headroom",
    kernel="source LEASE state plus or minus exact B FIRST_TRUE overlay; no transplanted entry features")


def binding(source, kernel):
    config=P.REG["REF34:"+source]
    source_settings=P.F.settings(config)
    management=deepcopy(source_settings)
    if kernel=="B":
        management["r30"]=P.F.settings(P.REG["REF34:B"])["r30"]
    else:
        management.pop("r30",None)
    management.update(add=False,lot_cap="THREE",initial_lots20="FIT",rescue21=None)
    for k in ("r25",):
        management.pop(k,None)
    for k in ("add29","sat29"):
        management.get("r29",{}).pop(k,None)
    return config,source_settings,management


def exact_two(max_lots):
    return 2 if max_lots>=2 else 0


def wallet_with_quantity(day_book, config, settings, arm, floor, isolation=False):
    hook=ENGINE.H29
    original_capacity, original_fill=hook.capacity,hook.fill

    def capacity(t,i,st,plan,n0,default):
        return exact_two(original_capacity(t,i,st,plan,n0,default))

    def fill(t,i,st,g,o,n,px):
        return exact_two(original_fill(t,i,st,g,o,n,px)) if o["qty"]==2 else 0

    with patch.object(hook,"capacity",capacity),patch.object(hook,"fill",fill):
        if isolation:
            return [dict(source_bar=i, **replay(t,config,settings,{i:v},sp,arm,A.OPENING,A.OPENING-floor))
                    for t,sp,pm in day_book for i,v in pm.items()]
        return wallet(day_book,config,settings,arm,floor)


def contribution(first,second):
    def net_map(day):
        grouped=defaultdict(list)
        for o in day["orders"]: grouped[o["gid"]].append(o)
        out={}
        for orders in grouped.values():
            buy,*_=orders
            assert buy["side"]=="BUY" and buy["lots"]==2
            assert sum(o["side"]=="BUY" for o in orders)==1
            key=(buy["decision_i"],buy["i"],buy["contract"],buy["units"],buy["price"])
            assert key not in out
            out[key]=sum((o["premium"] if o["side"]=="SELL" else -o["premium"])-o["fees"] for o in orders)
        return out
    a,b=net_map(first),net_map(second)
    shared=a.keys()&b.keys()
    diff=sum(b[k]-a[k] for k in shared)
    old_only=sum(a[k] for k in a.keys()-shared)
    new_only=sum(b[k] for k in b.keys()-shared)
    assert second["net"]-first["net"]==diff+new_only-old_only
    return dict(common=len(shared),common_delta=diff,old_only=len(a)-len(shared),
                new_only=len(b)-len(shared),old_only_net=old_only,new_only_net=new_only)


def score(u):
    guard("cross")
    source_books=books()[u]
    variants={}
    for s,k in product(SOURCES,repeat=2):
        config,orig,settings=binding(s,k)
        day_book=[]
        for base in source_books:
            tape=isolated_tape(base)
            sp=BASE_SPEC(tape)
            day_book.append((tape,sp,source_map(tape,config,orig,sp)))
        variants[s+"|"+k]={arm:{name:wallet_with_quantity(day_book,config,settings,arm,floor)
                                for name,floor in FLOORS.items()} for arm in ARMS}
        for arm in ARMS:
            iso=wallet_with_quantity(day_book,config,settings,arm,FLOORS["PRIMARY"],isolation=True)
            variants[s+"|"+k][arm]["independent_intents"]=iso
        print(u,s,k,"ran exact-quantity dispatcher",flush=True)
    comparisons={}
    for arm in ARMS:
        for label in FLOORS:
            rows=[variants[s+"|"+k][arm][label]["rows"] for s,k in product(SOURCES,repeat=2)]
            ss=[sum(z["net"] for z in group) for group in rows]
            paired={s:[contribution(a,b) for a,b in zip(rows[i],rows[i+1],strict=True)]
                    for s,i in (("P21",0),("B",2))}
            comparisons[arm+"|"+label]=dict(source_main=(ss[2]+ss[3]-ss[0]-ss[1])/2,
                kernel_main=(ss[1]+ss[3]-ss[0]-ss[2])/2,
                interaction=ss[3]-ss[2]-ss[1]+ss[0])
            comparisons[arm+"|"+label]["paired"]={s:{key:sum(row[key] for row in z) for key in z[0]}
                                                   for s,z in paired.items()}
    file=LOCAL/f"cross-{u}.json.gz"
    write_once(file,variants)
    controls={}
    for s in ("P21","B","L"):
        ref,meta=archived(s,u)
        controls[s]=dict(meta, P={a:ref["wallet"][a]["P"] for a in ARMS})
    compact={k:{a:{f:(v[f]["summary"] if f in FLOORS else dict(
                        source_clock_attempts=len(v[f]),funded=sum(z["campaigns"]>0 for z in v[f]),
                        net=sum(z["net"] for z in v[f]),unresolved=sum(z["unresolved"] for z in v[f])))
                   for f in v} for a,v in arms.items()} for k,arms in variants.items()}
    write_once(HERE/f"cross-{u}.json",dict(variants=compact,comparisons=comparisons,references=controls,
                raw_receipt=dict(file=file.name,sha256=sha(file))))


if __name__=="__main__":
    if sys.argv[1]=="freeze":
        freeze("cross",("cross43.py","test_cross43.py","economics43.py","evidence43.py"),
               SETUP,(P.HERE/"engine34.py",P.HERE/"sources34.py",P.HERE/"ledger-index34.json"))
    elif sys.argv[1]=="score":
        score(sys.argv[2])
    else:
        raise ValueError(sys.argv[1])

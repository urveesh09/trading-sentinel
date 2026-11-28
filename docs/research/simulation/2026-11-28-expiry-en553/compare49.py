"""Read-only attribution for the frozen one-session books."""
from collections import Counter
import json
import sys

from study49 import HERE, SOURCES, EXITS, entry_id, read, write

def measure(row):
    buys=[o for o in row["orders"] if o["side"]=="BUY"]
    return dict(
        funded=len(buys), closed=row["closed_campaigns"], open_lots=row["open_lots"],
        cash_change=row["cash"]-row["opening"], realized=row["realized_net"],
        gross=row["gross_premium_flow"], fees=row["total_fees"], risk=row["risk_peak"],
        drawdown=row["drawdown"], unknown_marks=row["unknown_marks"],
        attempts=len(row["trace"]), largest_initial=max((o["units"]//65 for o in buys),default=0),
        reasons=dict(Counter(x["exit"]["reason"] for x in row["trace"] if "exit" in x)),
        sale_orders=sum(o["side"]=="SELL" for o in row["orders"]))

def campaigns(row):
    result={}
    for buy in (x for x in row["orders"] if x["side"]=="BUY"):
        sold=[x for x in row["orders"] if x["side"]=="SELL" and x["key"]==buy["key"]]
        if sum(x["units"] for x in sold)==buy["units"]:
            profit=sum(x["premium"]-x["fees"] for x in sold)-buy["premium"]-buy["fees"]
        else:
            profit=None
        result[entry_id(buy)]=profit
    return result

def match(base, ch):
    a,b=campaigns(base),campaigns(ch)
    common=sorted(a.keys()&b.keys())
    usable=[k for k in common if a[k] is not None and b[k] is not None]
    return dict(common=len(common), paired_resolved=len(usable), lost=len(a)-len(common),
                gained=len(b)-len(common), paired_delta=sum(b[k]-a[k] for k in usable),
                base_exclusive_net=sum(a[k] for k in a.keys()-b.keys() if a[k] is not None),
                challenger_exclusive_net=sum(b[k] for k in b.keys()-a.keys() if b[k] is not None))

def monetary_identity(row):
    return tuple((o["side"],o["token"],o["packet"],o["units"],o["premium"],o["fees"])
                 for o in row["orders"]),row["open_lots"]

def sources(family, value):
    baseline=next(iter(read(HERE/"preflight.json")[family]["arms"]))
    baseline={"EN553":"fixed","EN522":"cross","EN524":"fade","EN525":"touch","EN527":"break"}[family]
    summary={}
    for key,row in value.items():
        arm,*tail=key.split("|")
        ref=value.get("|".join([baseline,*tail]))
        report=measure(row)
        if ref is not None and arm!=baseline:
            report["matched"]=match(ref,row)
        summary[key]=report
    return summary

def exits(value):
    summary={}
    for key,tree in value.items():
        paired=tree.get("arms",tree.get("paired",{}))
        all_books=tree.get("full",{})
        modes=list(tree.get("decisions",{}))
        first=("whole" if "arms" in tree else
               "trail_native" if "trail_native" in modes else "c0")
        base=paired.get(first,[])
        checked={}
        for mode,ws in paired.items():
            joint=[(a,b) for a,b in zip(base,ws,strict=True) if a is not None and b is not None]
            resolved=[(a,b) for a,b in joint if not a["open_lots"] and not b["open_lots"]]
            for a,b in joint:
                assert [entry_id(z) for z in a["orders"] if z["side"]=="BUY"]==[
                    entry_id(z) for z in b["orders"] if z["side"]=="BUY"]
            checked[mode]=dict(usable=len(joint),resolved=len(resolved),
                no_support=sum(x is None for x in ws),
                differing_packets=sum(monetary_identity(a)!=monetary_identity(b) for a,b in joint),
                base_net=sum(a["realized_net"] for a,b in resolved),
                net=sum(b["realized_net"] for a,b in resolved),
                delta=sum(b["realized_net"]-a["realized_net"] for a,b in resolved),
                open_lots=sum(b["open_lots"] for a,b in joint),
                sale_orders=sum(o["side"]=="SELL" for _,b in joint for o in b["orders"]))
        summary[key]=dict(state=tree.get("state","REPLAYED"), paired=checked,
                          full={k:measure(v) for k,v in all_books.items()})
    return summary

def main():
    out={}
    for fam in (*SOURCES,*EXITS,"EN542"):
        val=read(HERE/f"{fam}-Q.json")
        out[fam]=sources(fam,val) if fam in SOURCES else exits(val)
    if "--save" in sys.argv:
        write(HERE/"attribution.json",out)
    else:
        for fam,rows in out.items():
            print(fam)
            for key,x in rows.items():
                if not ("|base" in key and ("|full|" in key or fam in SOURCES and "opposite" not in key)):
                    continue
                if fam in SOURCES:
                    print(key,[x[k] for k in ("funded","realized","gross","fees","risk","open_lots","largest_initial")],
                          x.get("matched",{}).get("common"))
                else:
                    print(key,x["state"],{a:[n[k] for k in ("usable","differing_packets","delta","open_lots")]
                                         for a,n in x["paired"].items()},
                          {a:v["realized"] for a,v in x["full"].items()})
if __name__=="__main__":
    main()

"""Evidence-based qualification, alias and matched size attribution."""
from collections import defaultdict

from common42 import HERE, OUT, R, digest, sha

SCANS=(461,462,463,464,465,466,467,473)


def read(row):
    file=OUT/row["file"]
    assert sha(file)==row["sha256"]
    return R.read(file)


def primary(doc,n,admitted=True):
    if n==461:
        doc=doc["refit"]
    if n==473:
        return doc["PRIMARY"]
    name="ADMITTED" if admitted else "FIXED" if n==467 else "MECHANISM"
    return doc["paths"][name]["PRIMARY"]


def tranche(path):
    opened={}
    values={}
    for day in path["days"]:
        cases={x[0]:x[3] for x in day["decisions"] if x[2]=="BUY_INTENT"}
        for order in day["orders"]:
            a=cases[order["key"]]
            origin=(day["day"],a["bar"],a["symbol"],order["key"])
            if order["kind"]=="BUY":
                key=(day["day"],a["bar"],a["symbol"],order["bar"],order["price"])
                opened[origin]=key
                values[key]=dict(cost=order["gross"],fees=order["fee"],qty=order.get("lots",1),
                                 net=-order["gross"]-order["fee"],sale=None,proceeds=0)
            else:
                z=values[opened[origin]]
                z["fees"]+=order["fee"]
                z["net"]+=order["gross"]-order["fee"]
                z["sale"]=(order["bar"],order["price"])
                z["proceeds"]=order["gross"]
    return values


def scale_compare(a,b):
    l,r=(tranche(p) for p in (a,b))
    common=l.keys()&r.keys()
    shared=[k for k in common if l[k]["sale"]==r[k]["sale"]]
    pure=sum(r[k]["net"]-2*l[k]["net"] for k in shared)
    assert pure==sum(2*l[k]["fees"]-r[k]["fees"] for k in shared)
    return dict(matched_entry=len(common),matched_entry_exit=len(shared),
                same_prices_quantity_scaled_fee_saving_paise=pure,
                matched_net=[sum(x[k]["net"] for k in shared) for x in (l,r)],
                exclusive_or_different_exit=[len(l)-len(shared),len(r)-len(shared)])


def difference(left,right):
    data=zip(left["days"],right["days"],strict=True)
    out=[]
    for a,b in data:
        assert a["day"]==b["day"]
        if a["net"]!=b["net"] or a["campaigns"]!=b["campaigns"]:
            out.append((a["day"],a["net"],b["net"],a["campaigns"],b["campaigns"]))
    return out


def report():
    statuses, aliases, enrolled=defaultdict(dict),{},defaultdict(list)
    for n in SCANS:
        index=R.read(HERE/f"EN{n}-index.json")
        seen={}
        for key, item in index.items():
            u,tag=key.split("|",1)
            doc=read(item)
            paths=primary(doc,n)
            m={arm:v["metrics"] for arm,v in paths.items()}
            fp=digest({arm:[v["days"] for arm0,v in paths.items() if arm0==arm] for arm in paths})
            alias=seen.setdefault((u,fp),key)
            if alias!=key:
                aliases[key]=alias
            stakes=dict(
                both_fill_positive=all(x["net"]>0 for x in m.values()),
                positive_without_top_two=all(x["without_top"]["2"]>0 for x in m.values()),
                both_funded_dates=min(x["funded_dates"] for x in m.values()),
                resolved=not any(x["unresolved"] for x in m.values()),
                evidence="FIXED_INTENTION_MECHANISM" if n==473 else "EARLIER_CALIBRATION",
                metrics={arm:{k:z[k] for k in ("net","funded_dates","campaigns","dd","worst","worst_decile",
                                              "unresolved","without_top","expenses")} for arm,z in m.items()})
            statuses[u][tag]=stakes
            if stakes["both_fill_positive"]:
                enrolled[u].append(tag)

    # Do not run a combined book through a post-hoc choice among concentrated outcomes.
    # A still-viable candidate, if found, remains explicitly pending a complete stress and
    # same-wallet comparison; this report does not silently call the reference a successor.
    shortlist={u:[tag for tag in tags if statuses[u][tag]["positive_without_top_two"]
                   and statuses[u][tag]["resolved"] and statuses[u][tag]["evidence"]=="EARLIER_CALIBRATION"]
               for u,tags in enrolled.items()}
    index=R.read(HERE/"EN473-index.json")
    size={}
    for h in (20,40):
        a,b=[read(index["SENSEX|"+("TRANSFER_" if h==20 else "")+f"EN473:{n:04d}"]) for n in (2,4)]
        size[h]={floor:{s:scale_compare(a[floor][s],b[floor][s]) for s in a[floor]} for floor in a}
    mechanisms={}
    for n in (464,463):
        ix=R.read(HERE/f"EN{n}-index.json")
        for u in ("NIFTY","SENSEX"):
            sym=primary(read(R.read(HERE/"EN464-index.json")[f"{u}|CTL464_SYMMETRIC_40"]),464,False)
            for k,v in ix.items():
                if k.startswith(f"{u}|EN{n}:"):
                    r=primary(read(v),n,False)
                    mechanisms[k]={s:difference(sym[s],r[s]) for s in r}
    R.atomic(HERE/"outcomes42.json",dict(aliases=aliases,all_candidate_paths=statuses,positive_history=enrolled,
                robust_history=shortlist,matched_size=size,symmetric_common_calendar_delta=mechanisms,
                comparison_limits=["Top-two loss denotes concentration, not an economic proof",
                                   "Positive gate-off cases remain outside this evaluation",
                                   "A complete auxiliary needs an eligible source and full execution evidence"]))


if __name__=="__main__":
    report()

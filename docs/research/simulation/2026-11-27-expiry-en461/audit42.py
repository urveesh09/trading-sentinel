"""Independent normalized price, deadline, cash and chronological receipt checks."""
from collections import Counter
import gzip
import hashlib
import json
import math
from zipfile import ZIP_STORED, ZipFile

from common42 import HERE, LOCAL, OUT, R, sha, tapes
from audit40 import cost, half, price, tick
from audit41 import walks
from core40 import ARMS
from test_capital39 import oracle

INDEXES = (*("EN"+str(n) for n in (461,462,463,464,465,466,467,473)), "extra", "matched")
FINAL_ARRIVAL = 914


def arm_at(tags):
    for x in reversed(tags):
        if isinstance(x,str) and x in ARMS:
            return x
    assert len(tags)>=3 and tags[-2]=="gate_wallets", tags
    return ("ordinary","adverse")[tags[-1]//2]


def eligible_price(t,k,j,arm,buy,origin,lots):
    vol=t.q[k-1,j,4]
    share=.05 if arm=="thin" else .2
    if math.isfinite(vol) and int(vol*share)>=lots*R.L4.spec_of(t).lot:
        return price(t,k,j,buy,arm,origin)
    return None


def entry(a,t,arm,lots):
    for k in range(a["bar"]+1,t.n):
        m=int(t.minute[k])-1
        if m>=a["flat"] or m>a["buy_through"]:
            break
        if m<a["buy_from"]+int(arm in ("initial_delay","all_buy_delay")):
            continue
        if a["frozen_entry"] is not None and a["frozen_entry"]!=k:
            continue
        x=t.x[k,0]
        if not math.isfinite(x):
            continue
        if a["side"]*(x-a["stop"])<=0:
            break
        px=eligible_price(t,k,a["j"],arm,True,a["bar"],lots)
        if px is not None and px<=a["limit"]:
            return k,px
    return None


def decision(a,t,opened,paid,lots):
    for k in range(opened,t.n):
        if t.minute[k]>=a["flat"]:
            return k,"FLAT"
        if a["side"]*(t.x[k,2 if a["side"]==1 else 1]-a["stop"])<=0:
            return k,"LOSS"
        raw=t.q[k,a["j"],3]
        if a["take_profit"] and math.isfinite(raw) and raw>0:
            gross,fee=cost(R.L4.spec_of(t),tick(raw-half(raw),False),False,lots)
            if gross-fee-paid>=a["cost"]*a["multiple"]:
                return k,"TARGET"
        if int(t.minute[k])-int(t.minute[opened])+1>=a["horizon"]:
            return k,"TIME"
    return None


def sale(a,t,k,arm,lots):
    if k is None:
        return None
    for j in range(k+1,t.n):
        arrival=int(t.minute[j])-1
        if arrival>FINAL_ARRIVAL:
            break
        if arrival<int(t.minute[k])+int(arm=="sale_delay"):
            continue
        p=eligible_price(t,j,a["j"],arm,False,k,lots)
        if p is not None:
            return j,p
    return None


def day(t,row,arm,z):
    conf,journal=row["journal"]["config"],row["journal"]["journal"]
    if journal:
        check=oracle(conf,journal)
        assert check[0]==row["cash"] and check[2]<=row["risk_peak"]<=row["budget"] and check[1]>=0
        z["journal_events"]+=len(journal)
    else:
        assert row["risk_peak"]==0 and not row["orders"]
    actions={v[0]:v[3] for v in row["decisions"] if v[2]=="BUY_INTENT"}
    sold, purchased={},{}
    cash=row["opening"]
    lots_count=next((x["lots"] for x in row["orders"] if "lots" in x),
                    next((x[-2] for x in journal if x[0]=="buy_intent"),1))
    sp=R.L4.spec_of(t)
    for o in row["orders"]:
        buy=o["kind"]=="BUY"
        qty=o.get("lots",1)
        gross,fee=cost(sp,o["price"],buy,qty)
        assert (gross,fee)==(o["gross"],o["fee"])
        cash+=(gross if not buy else -gross)-fee
        assert cash==o["cash"]
        a=actions[o["key"]]
        if buy:
            assert entry(a,t,arm,qty)==(o["bar"],o["price"])
            purchased[o["key"]]=o
        else:
            original=purchased[o["key"]]
            due=decision(a,t,original["bar"],original["gross"]+original["fee"],qty)
            assert due==(o["decision"],o["reason"]), (t.day,a,o,due)
            assert sale(a,t,due[0],arm,qty)==(o["bar"],o["price"]), (t.day,a,o,due)
            sold[o["key"]]=o
            z["exits"]+=1
        z["orders"]+=1
    assert cash==row["cash"] and cash-row["opening"]==row["net"]
    assert sum(o["fee"] for o in row["orders"])==row["expenses"]
    left=purchased.keys()-sold.keys()
    assert len(left)==row["unresolved"] and sum(purchased[k]["gross"]+purchased[k]["fee"] for k in left)==row["unresolved_paid"]
    for k in left:
        a,original=actions[k],purchased[k]
        due=decision(a,t,original["bar"],original["gross"]+original["fee"],original.get("lots",1))
        assert sale(a,t,due[0] if due else None,arm,original.get("lots",1)) is None
    for k in actions.keys()-purchased.keys():
        assert entry(actions[k],t,arm,lots_count) is None, (t.day,k,arm)
    z["unresolved"]+=len(left)
    z["day_rows"]+=1


def chronology(value,z):
    if isinstance(value,dict):
        if "fit_dates" in value and "gate_dates" in value:
            fit, seed, gate, outer=(value[k] for k in ("fit_dates","offset_dates","gate_dates","outer_dates"))
            assert not fit or max(fit)<min(seed)
            assert max(seed)<min(gate) and max(gate)<min(outer)
            for model in ("model_calibration","baseline_calibration"):
                if model not in value:
                    continue
                for d, a in value[model]["prior_only"].items():
                    assert set(a["dates"])<=set(seed+gate) and all(e<d for e in a["dates"])
                    z["prior_updates"]+=1
            if value.get("model",{}).get("independent_augmented_solve"):
                z["ridge_vintages_checked_at_fit"]+=1
            z["chronology_windows"]+=1
        for v in value.values():
            chronology(v,z)
    elif isinstance(value,list) and value and isinstance(value[0],dict):
        for r in value:
            chronology(r,z)


def main():
    report=HERE/"verification42.json"
    archive=LOCAL/"round42-evidence.zip"
    assert not archive.exists() and not report.exists()
    mp=tapes()
    mapping={}
    counts={}
    for fam in INDEXES:
        results=R.read(HERE/(fam+"-index.json"))
        totals=Counter()
        for label, item in results.items():
            u=label.split("|")[0]
            p=OUT/item["file"]
            assert sha(p)==item["sha256"]
            mapping[p.name]=item["sha256"]
            doc=R.read(p)
            chronology(doc,totals)
            for tags,days,summary in walks(doc):
                assert summary["net"]==sum(d["net"] for d in days)
                arm=arm_at(tags)
                for r in days:
                    if fam=="matched" and "|B_FIXED_" in label:
                        from run39 import verify_day
                        verify_day(r,mp[u,r["day"]],arm)
                        totals["legacy_order_fee_cash_checks"]+=len(r["orders"])
                        totals["day_rows"]+=1
                    else:
                        day(mp[u,r["day"]],r,arm,totals)
                totals["path_sums"]+=1
        counts[fam]=dict(totals)
        print(fam,counts[fam],flush=True)
    with ZipFile(archive,"x",ZIP_STORED) as z:
        seen=set()
        for filename,h in mapping.items():
            if h not in seen:
                z.write(OUT/filename,h+".json.gz")
                seen.add(h)
    with ZipFile(archive) as z:
        assert set(z.namelist())=={h+".json.gz" for h in seen}
        for name in z.namelist():
            data=z.read(name)
            assert hashlib.sha256(data).hexdigest()==name.split(".")[0]
            json.loads(gzip.decompress(data))
    R.atomic(report,dict(counts=counts,file_hashes=mapping,unique_members=len(seen),
                         archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,
                         limitations=["Cash, fees, first eligible prices and exits checked",
                                      "Ridge independent augmented least squares at fit, not independent features",
                                      "All state-space or hazard vintages were not independently reconstructed"]))


if __name__=="__main__":
    main()

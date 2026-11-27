"""Independent receipt/cash and schema-scope review; no strategy imports."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import csv
import gzip
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OLD=HERE.with_name("2026-11-27-expiry-en476")


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def cash_walk(x,c):
    if isinstance(x,dict):
        if {"opening","cash","net","orders"}<=x.keys():
            cash=x["opening"]
            for order in x["orders"]:
                side=order.get("side",order.get("kind"))
                gross=order.get("premium",order.get("gross"))
                fee=order.get("fees",order.get("fee"))
                assert side in ("BUY","SELL") and gross>=0 and fee>=0
                cash+=(gross if side=="SELL" else -gross)-fee
                assert cash==order["cash"]
                c["order_cash_steps"]+=1
            assert cash==x["cash"] and cash-x["opening"]==x["net"]
            c["day_cash_identities"]+=1
        for item in x.values(): cash_walk(item,c)
    elif isinstance(x,list):
        for item in x: cash_walk(item,c)


def main():
    target=HERE/"review44.json"
    assert not target.exists(),"Preserve earlier receipts"
    delivery=read(OLD/"delivery43.json")
    for p,h in delivery["files"].items(): assert sha(ROOT/p)==h,p
    meta=read(OLD/"verification43.json")["archive"]
    archive=OLD/"_local"/meta["name"]
    assert sha(archive)==meta["sha256"]
    c=Counter()
    with ZipFile(archive) as z:
        for name in z.namelist():
            raw=z.read(name)
            # Archive members are stored under content hashes; logical map below.
            h=name.split(".")[0]
            assert sha256(raw).hexdigest()==h,name
            assert name.endswith((".json", ".json.gz")),name
            payload=json.loads(gzip.decompress(raw) if name.endswith(".gz") else raw)
            cash_walk(payload,c)
        assert set(meta["files"].values())=={n.split(".")[0] for n in z.namelist()}
        members=len(z.namelist())

    native=read(OLD/"native-support43.json")
    wanted={(r["index"],r["date"],r["strike"],r["right"]) for r in native["orders"]}
    observations=defaultdict(dict)
    schemas=Counter()
    csv_hashes={}
    cohort=set()
    total_rows=0
    for name,info in native["ten_second_sources"].items():
        path=ROOT/name
        assert sha(path)==info["sha256"]
        with path.open(encoding="utf-8-sig",newline="") as file:
            reader=csv.DictReader(file)
            fields=set(reader.fieldnames or ())
            right="option" if "option" in fields else "opt" if "opt" in fields else None
            if right is None or not {"expiry","strike","datetime_ist","volume"}<=fields:
                schemas["UNSUPPORTED"]+=1
                continue
            schemas[right]+=1
            csv_hashes[name]=info["sha256"]
            for row in reader:
                index=row.get("underlying") or path.name.split("-")[0]
                key=(index,row["expiry"],float(row["strike"]),row[right])
                cohort.add((index,row["expiry"]))
                total_rows+=1
                if key not in wanted: continue
                stamp=row["datetime_ist"]
                volume=float(row["volume"])
                old=observations[key].get(stamp)
                observations[key][stamp]=volume if old is None or old==volume else 0
    matches=0
    contracts=0
    for row in native["orders"]:
        key=(row["index"],row["date"],row["strike"],row["right"])
        minute=row["m_arrival_minute"]
        clock="{} {:02d}:{:02d}".format(row["date"],minute//60,minute%60)
        contracts+=bool(observations.get(key))
        matches+=any(t.startswith(clock) and t>=row["intent"] and v>0 for t,v in observations.get(key,{}).items())

    summary={}
    for source in ("B","L","P21"):
        doc=read(OLD/f"economics-NIFTY-{source}.json")
        summary[source]={lane:{arm:{k:v["wallets"]["PRIMARY"][k] for k in
            ("net","net_2026","filled_dates","source_dates","without_top")} for arm,v in pair.items()}
            for lane,pair in doc["lanes"].items() if lane.startswith("FULL_LOT_DATES")}
    pipeline=read(OLD/"pipeline43.json")
    gate=read(OLD/"gate-power43.json")
    out=dict(baseline="4f109aea",scope="Integrity, independent cash arithmetic, reported metrics and schema-normalized old-order coverage; no candidate score or full model refit",
        delivery_files=len(delivery["files"]),archive_members=members,archive_sha256=meta["sha256"],checks=dict(c),
        stages=delivery["status_counts"],economics=summary,
        synthetic_forecast={world:{name:{k:v[k] for k in ("detections","panels","exact_95")} for name,v in variants.items()} for world,variants in pipeline["results"].items()},
        known_cue_gate={world:{name:{k:v[k] for k in ("qualified","panels")} for name,v in variants.items()} for world,variants in gate["results"].items()},
        native_schema=dict(files=len(native["ten_second_sources"]),schemas=dict(schemas),rows=total_rows,index_date_pairs=len(cohort),
            predecessor_rejected_schema=sum(not z["usable_schema"] for z in native["ten_second_sources"].values()),
            archived_order_observations=len(native["orders"]),contracts_present=contracts,positive_volume_exact_matches=matches,
            original_counts=native["counts"],csv_hashes=csv_hashes),
        received_dates=[r["date"] for r in read(OLD/"received43.json")["received"]],
        actual_broker_tariff_verified=False,volume_unit_verified=False,new_strategy_scored=False)
    target.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps({k:out[k] for k in ("delivery_files","archive_members","checks","received_dates")}))
    print(json.dumps({k:v for k,v in out["native_schema"].items() if k!="csv_hashes"}))


if __name__=="__main__": main()

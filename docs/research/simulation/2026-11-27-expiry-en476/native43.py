"""Exact clock/contract support for archived B and L orders on finer trade evidence."""
from collections import defaultdict
import csv
from pathlib import Path
import sqlite3
import sys

from common43 import HERE, ROOT, R, books, freeze, guard, sha, write_once
from evidence43 import archived

DB=HERE.with_name("2026-11-25-expiry-en329-plan")/"_local"/"candles-1second.sqlite"
KNOWN=HERE/"received43.json"


def stamps(data):
    clock=[x[0] for x in data]
    return dict(rows=len(clock),first=min(clock,default=None),last=max(clock,default=None),
                positive_volume=sum((x[1] or 0)>0 for x in data))


def orders():
    selected=[]
    for u,series in books().items():
        tapes={t.day:t for t in series}
        for s in ("B","L"):
            old,_=archived(s,u)
            for arm in ("ordinary","adverse"):
                for rec in old["wallet"][arm]["days"]:
                    d=rec["day"]; row=rec["result"]; t=tapes[d]
                    by={p["pid"]:p["j"] for g in row["groups"] for p in g["positions"]}
                    for event in row["bank"]["events"]:
                        j=by[event["pid"]]
                        m=int(t.minute[event["decision_i"]])
                        start=f"{d} {m//60:02d}:{m%60:02d}:00"
                        selected.append(dict(index=u,date=d,source=s,arm=arm,action=event["side"],
                            contract=str(t.symbols[j]), strike=float(t.strikes[j]),
                            right="CE" if t.kinds[j] == 1 else "PE", intent=start,
                            m_arrival_minute=int(t.minute[event["i"]])-1))
    return selected


def inspect():
    q=R.read(KNOWN)
    paths=[ROOT / n for n in q["potential_archive_names"]
           if "10second" in Path(n).name.lower() and Path(n).suffix==".csv"]
    known=defaultdict(dict)
    proofs={}
    for path in paths:
        with path.open(encoding="utf-8-sig",newline="") as data:
            rd=csv.DictReader(data)
            if not set(("expiry","option","strike","datetime_ist","volume"))<=set(rd.fieldnames or ()):
                proofs[str(path.relative_to(ROOT))]=dict(sha256=sha(path),usable_schema=False)
                continue
            index=path.name.split("-")[0]
            for rec in rd:
                key=(index,rec["expiry"],float(rec["strike"]),rec["option"])
                ts,vol=rec["datetime_ist"],float(rec["volume"])
                old=known[key].get(ts)
                # A conflicting duplicate is omitted from the support count.
                known[key][ts]=vol if old is None or old==vol else 0.
        proofs[str(path.relative_to(ROOT))]=dict(sha256=sha(path),usable_schema=True)
    selected=orders()
    unique={}
    with sqlite3.connect(DB.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        for key in sorted({(o["index"],o["date"],o["strike"],o["right"]) for o in selected}):
            u,d,s,r=key
            rows=conn.execute("""select datetime,volume from candles
                where underlying=? and kind='option' and interval='1second'
                  and expiry=? and strike=? and opt=? and datetime>=? and datetime<?
                order by datetime""",(u,d,s,r,d+" 09:15:00",d+" 15:30:00")).fetchall()
            unique[key]=rows
    for row in selected:
        k=(row["index"],row["date"],row["strike"],row["right"])
        decision=row["intent"]
        m=row["m_arrival_minute"]
        clock=f"{row['date']} {m//60:02d}:{m%60:02d}"
        row["one_second"]=stamps([x for x in unique[k] if x[0].startswith(clock) and x[0]>=decision])
        row["ten_second"]=stamps([x for x in sorted(known.get(k,{}).items()) if x[0].startswith(clock) and x[0]>=decision])
        row["received_reference_date"]=row["date"] in {r["date"] for r in q["received"]}
    result=dict(orders=selected,native_db_sha256=sha(DB),ten_second_sources=proofs,
                quote_lifecycles_replayed=0,actual_monetary_outcomes=0)
    result["counts"]={k:sum(o[k]["positive_volume"]>0 for o in selected)
                      for k in ("one_second","ten_second")}
    assert not any(o["received_reference_date"] for o in selected)
    write_once(HERE/"native-support43.json",result)
    print(len(selected),result["counts"],flush=True)


if __name__=="__main__":
    if sys.argv[1]=="freeze":
        freeze("native",("native43.py","evidence43.py","received43.json","cadence43.json"),
            dict(received="complete later packet evidence",seconds="exact archived order clock coverage only",
                 native_sqlite=sha(DB),scope="NO_PROVIDER_OR_RECORDER"))
    elif sys.argv[1]=="inspect":
        assert guard("native")["native_sqlite"]==sha(DB)
        inspect()

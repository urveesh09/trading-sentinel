"""Verify retained Dev S snapshots and count coverage; no prices/provider calls."""
import hashlib
import json
from pathlib import Path
import sqlite3

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
STUDIES=("2026-11-24-expiry-en246-review","2026-11-25-expiry-en329-plan")


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def inventory():
    snapshots=[]
    combined={}
    for folder,filename in zip(STUDIES,("archive24.json","archive32.json"),strict=True):
        manifest=HERE.parent/folder/filename
        data=json.loads(manifest.read_text(encoding="utf-8"))
        db=manifest.parent/"_local"/"candles-1second.sqlite"
        assert db.resolve().is_relative_to(ROOT.resolve())
        expected=data["member_hashes"][db.name]
        assert sha(db)==expected,"Retained DB does not match its sealed checksum"
        rows=[]
        with sqlite3.connect(db.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
            for raw in data["sessions"]:
                session=raw.get("identity",raw)
                index,day=session.get("name"),session["date"]
                groups=conn.execute("""SELECT kind,expiry,interval,count(*),min(datetime),max(datetime)
                    FROM candles WHERE underlying=? AND datetime>=? AND datetime<?
                    GROUP BY kind,expiry,interval ORDER BY kind,expiry,interval""",(index,day,day+" 23:59:59")).fetchall()
                entry=dict(index=index,date=day,option_expiry=session["option_expiry"],
                    request_windows_complete=bool(session["request_windows_complete"]),
                    same_day_expiry=session["option_expiry"]==day,
                    groups=[dict(kind=k,expiry=e,interval=i,rows=n,first=f,last=l) for k,e,i,n,f,l in groups])
                assert all(g["interval"]=="1second" for g in entry["groups"])
                rows.append(entry)
                key=index+"|"+day
                combined.setdefault(key,[]).append(dict(snapshot=folder,
                    same_day_expiry=entry["same_day_expiry"],complete_requests=entry["request_windows_complete"]))
        snapshots.append(dict(study=folder,manifest=manifest.relative_to(ROOT).as_posix(),
            manifest_sha256=sha(manifest),db=db.relative_to(ROOT).as_posix(),db_sha256=expected,
            published_sql_validation=data["sql_validation"],sessions=rows))
    complete=[k for k,versions in combined.items() if any(v["same_day_expiry"] and v["complete_requests"] for v in versions)]
    partial=[k for k,versions in combined.items() if any(v["same_day_expiry"] for v in versions) and k not in complete]
    other=[k for k,versions in combined.items() if not any(v["same_day_expiry"] for v in versions)]
    return dict(snapshots=snapshots,overlapping_dates={k:v for k,v in combined.items() if len(v)>1},
        request_complete_expiry_cases=sorted(complete),partial_expiry_cases=sorted(partial),
        nonexpiry_same_day_recordings=sorted(other),
        scope="Metadata and aggregate row/time counts only. No newly reserved prices or strategy returns read.",
        fidelity="S genuine one-second trade OHLCV/OI; not received Q or exchange fills",
        complete_requests_do_not_mean_gap_free_seconds=True,
        observation_status="All monetary exposure/holdout claims need a separate exposure ledger; no new holdout claimed")


if __name__=="__main__":
    data=inventory()
    path=HERE/"inventory47.json"
    if path.exists():
        assert json.loads(path.read_text(encoding="utf-8"))==data
    else:
        path.write_text(json.dumps(data,sort_keys=True,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print({key:data[key] for key in ("request_complete_expiry_cases","partial_expiry_cases","nonexpiry_same_day_recordings")})

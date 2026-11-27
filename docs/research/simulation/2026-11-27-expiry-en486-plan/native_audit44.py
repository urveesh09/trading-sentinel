"""Reproduce recovered native matches, then check complete source intervals."""
from collections import defaultdict
import csv
import json
from review44 import HERE, OLD, ROOT, read, sha


def main():
    doc=read(OLD/"native-support43.json")
    wanted={(r["index"],r["date"],r["strike"],r["right"]) for r in doc["orders"]}
    observations=defaultdict(dict)
    complete=set()
    for name,note in doc["ten_second_sources"].items():
        path=ROOT/name
        assert sha(path)==note["sha256"]
        with path.open(encoding="utf-8-sig",newline="") as f:
            for row in csv.DictReader(f):
                key=(row.get("underlying") or path.name.split("-")[0],row["expiry"],
                     float(row["strike"]),row.get("option",row.get("opt")))
                if key not in wanted: continue
                time=row["datetime_ist"]
                v=float(row["volume"])
                old=observations[key].get(time)
                observations[key][time]=v if old is None or old==v else 0
                count=int(row.get("source_seconds",row.get("observed_source_seconds",0)))
                if count==10 and int(row.get("missing_source_seconds",0))==0 and int(row.get("invalid_volume_source_seconds",0))==0 and v>0:
                    complete.add((key,time))
    matched=[]
    for row in doc["orders"]:
        key=(row["index"],row["date"],row["strike"],row["right"])
        minute=row["m_arrival_minute"]
        prefix="{} {:02d}:{:02d}".format(row["date"],minute//60,minute%60)
        times=[t for t,v in observations.get(key,{}).items() if t.startswith(prefix) and t>=row["intent"] and v>0]
        if times:
            matched.append({k:row[k] for k in ("index","date","source","arm","action","contract","intent","m_arrival_minute")}|dict(matched_times=times))
    assert matched==read(HERE/"native-matches44.json")
    usable=set()
    supported=[]
    for row in matched:
        key=(row["index"],row["date"],float(row["contract"].rsplit("-",2)[1]),row["contract"].rsplit("-",1)[1])
        times=[t for t in row["matched_times"] if (key,t) in complete]
        if times:
            supported.append(row)
            usable.update((key,t) for t in times)
    out=dict(matched_observations=len(matched),unique_contract_action_clocks=len({(r["contract"],r["intent"],r["action"]) for r in matched}),
             dates=sorted({r["date"] for r in matched}),complete_positive_native_bars=len(usable),
             observations_with_complete_bar=len(supported),matched_receipt_sha256=sha(HERE/"native-matches44.json"),
             scope="Schema and interval completeness only; no prices, full lifecycle, volume units or received-depth fills established")
    target=HERE/"native-check44.json"
    if target.exists(): assert read(target)==out
    else: target.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps(out))


if __name__=="__main__": main()

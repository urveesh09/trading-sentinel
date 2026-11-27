"""Archive-only prerequisites and exact reference retrieval."""
from functools import lru_cache
import sys

import numpy as np

from common43 import A, HERE, PREVIOUS, R, ROOT, sha, write_once
from quote41 import inventory

P = A.P


def archived(source, underlying):
    key = f"REF34:{source}|MINUTE|{underlying}|PRIMARY"
    ref = R.read(P.HERE / "ledger-index34.json")[key]
    path = P.CACHE / ref["file"]
    assert sha(path) == ref["sha256"], key
    return R.read(path), ref


def write_cadence():
    result = {}
    for index in ("NIFTY","SENSEX"):
        for source in ("B","L","P21"):
            data, ref = archived(source,index)
            rows = data["wallet"]["ordinary"]["days"]
            assert rows and all("groups" in row["result"] for row in rows)
            result[f"{index}_{source}"] = dict(reference_sha256=ref["sha256"],
                days=[row["day"] for row in rows],
                funded=[len(row["result"]["groups"]) for row in rows])
    write_once(HERE/"cadence43.json",result)
    print({key:(len(r["days"]),sum(n>0 for n in r["funded"])) for key,r in result.items()})


@lru_cache(maxsize=1)
def cadence_masks():
    rows=R.read(HERE/"cadence43.json")
    return {name:np.asarray(info["funded"])>0 for name,info in rows.items() if not name.endswith("P21")}


def inspect_received():
    directory=HERE.with_name("2026-11-18-expiry-en41")/"_local"
    cadence=R.read(HERE/"cadence43.json")
    recorded=inventory()
    hits=[]
    for row in recorded:
        path=directory/row["path"]
        with np.load(path,allow_pickle=False) as data:
            assets=[]
            for token in sorted({k.rsplit("_",1)[0] for k in data.files}):
                recv=data[f"{token}_recv"]
                if len(recv):
                    assets.append((token,int(recv.min()),int(recv.max()),len(recv)))
        row["token_bounds"]=assets
        hits.append(row["date"])
    prior=R.read(PREVIOUS/"evidence-freeze.json")
    native=R.read(PREVIOUS/"native42.json")
    # Inventory all supplied research archive names, including ignored data.
    allowed={".npz",".sqlite",".db",".parquet",".feather",".csv",".zip",".jsonl",".zst"}
    keys=("constituent","component","basket","weights","depth","quote","tr01","1second","10second")
    files=[str(p.relative_to(ROOT)) for p in sorted(HERE.parent.rglob("*"))
           if p.is_file() and p.suffix.lower() in allowed and any(k in p.name.lower() for k in keys)]
    receipts=dict(received=recorded, native_reference_sha256=sha(PREVIOUS/"native42.json"),
        native_reference_keys=sorted(native),
        joined_reference_dates={key:sorted(set(info["days"])&set(hits)) for key,info in cadence.items()},
        potential_archive_names=files,
        earlier_inventory_sha256=sha(PREVIOUS/"evidence-freeze.json"),
        earlier_inventory_keys=sorted(prior.get("counts",{})),
        aligned_constituent_panels=0, aligned_signed_event_feeds=0,
        first_possible_fit_dates_required=30, complete_inferences=0)
    write_once(HERE/"received43.json",receipts)
    print([(r["date"],r["tokens"],r["both_clocks"]) for r in recorded],
          receipts["joined_reference_dates"],flush=True)


if __name__=="__main__":
    {"cadence":write_cadence,"received":inspect_received}[sys.argv[1]]()

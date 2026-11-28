"""Verify sealed results and money totals without rescoring protected or exposed prices."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import subprocess

from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new
from roster import HERE, LOCAL, eligible

FAMILIES = ("EN565","EN566","EN567","EN568","EN569","EN570","EN571","EN572","EN573")
BATCHES = ("F", "G", "H")


def check_book(row):
    cash = row["opening"]
    fees = Counter()
    inventory = {}
    closed = 0
    net = 0
    for o in row["orders"]:
        side=o["side"]
        premium, charge=o["premium"],o["fees"]
        cash += (-premium if side=="BUY" else premium)-charge
        if o["cash"]!=cash or not 0<=o["risk"]<=1_000_000 or o["units"]<=0:
            raise ValueError("Cash, exposure or order units")
        fees[side]+=charge
        if side=="BUY":
            if o["key"] in inventory:
                raise ValueError("Duplicate purchase")
            inventory[o["key"]]=o
        else:
            b=inventory.pop(o["key"])
            if b["units"]!=o["units"] or b["token"]!=o["token"]:
                raise ValueError("Unmatched sale")
            net+=premium-b["premium"]-charge-b["fees"]
            closed+=1
    if (cash, net, len(inventory), sum(fees.values()), closed) != (
        row["cash"],row["realized_net"],row["open_lots"],row["total_fees"],row["closed_campaigns"]
    ):
        raise ValueError("End-of-session cash reconciliation")
    if not 0<=row["risk_peak"]<=1_000_000 or len(row["trace"])>6 or row["opening"]!=3_000_000:
        raise ValueError("Frozen budget or intent cap")


def inputs(frozen):
    commit = subprocess.check_output(
        ["git","log","-1","--format=%H","--",str(frozen)],cwd=HERE,text=True
    ).strip()
    root = Path(subprocess.check_output(["git","rev-parse","--show-toplevel"],cwd=HERE,text=True).strip())
    data=read(frozen)
    import hashlib
    for rel, value in data["files"].items():
        p=(HERE.parent/rel).resolve().relative_to(root).as_posix()
        blob=subprocess.check_output(["git","show",f"{commit}:{p}"],cwd=HERE)
        variants = (blob, blob[:-1]+b"\r\n") if rel.endswith("/PLAN.md") and blob.endswith(b"\n") else (blob,)
        # The first checkpoint PLAN used PowerShell's final CRLF; Git
        # normalizes the committed file, whereas the freeze hashes raw bytes.
        if not any(hashlib.sha256(version).hexdigest()==value for version in variants):
            raise ValueError(f"Git-freeze file checksum: {rel}")
    return commit


def verify():
    files, totals, freezes={}, {}, {}
    for phase in BATCHES:
        freeze=HERE/f"freeze-{phase}.json"
        manifest=HERE/f"ledgers-{phase}.json"
        committed(freeze)
        committed(manifest)
        freezes[phase]=inputs(freeze)
        items=read(manifest)
        if items["freeze"]!=digest(freeze):
            raise ValueError("Wrong held phase freeze")
        meta=totals[phase]=Counter()
        files[manifest.name]=digest(manifest)
        for day,sha in items["files"].items():
            p=LOCAL/f"books-{phase}/{day}.json"
            if digest(p)!=sha:
                raise ValueError("A booked session changed")
            payload=read(p)
            if payload["freeze"]!=items["freeze"]:
                raise ValueError("Day freeze mismatch")
            meta["dates"]+=1
            for row in payload["books"].values():
                check_book(row)
                meta["books"]+=1
                meta["orders"]+=len(row["orders"])
                meta["closed"]+=row["closed_campaigns"]
    exit_doc=HERE/"EN571-results.json"
    gate=read(exit_doc)
    if gate["ledgers"]:
        freeze=HERE/"freeze-571.json"
        committed(freeze)
        freezes["571"]=inputs(freeze)
    meta=totals["571"]=Counter()
    for day,sha in gate["ledgers"].items():
        p=LOCAL/f"books-571/{day}.json"
        if digest(p)!=sha:
            raise ValueError("An exit experiment ledger changed")
        payload=read(p)
        if payload["freeze"]!=digest(HERE/"freeze-571.json"):
            raise ValueError("Exit freeze mismatch")
        meta["dates"]+=1
        for arm in payload["books"].values():
            rows=[arm["whole"],*(x["model"] for x in arm["matched"])]
            for row in rows:
                check_book(row)
                meta["books"]+=1
                meta["orders"]+=len(row["orders"])
                meta["closed"]+=row["closed_campaigns"]
    for f in FAMILIES:
        p=HERE/f"{f}-results.json"
        committed(p)
        files[p.name]=digest(p)
    for _,_,spec in eligible():
        spec.verify_files()
    return dict(files=files,counts=totals,freezes=freezes,
                verification="Result and input contents, revision binding and actual-order cash reconciliation")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--seal",action="store_true")
    a=p.parse_args()
    result=verify()
    if a.seal:
        write_new(HERE/"delivery.json",result)
    elif result!=read(HERE/"delivery.json"):
        raise ValueError("Delivery contents changed")
    print(result["counts"])

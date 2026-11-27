"""Independent paise, receipt and archive verification for EN486–EN500."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from common44 import ARMS, HERE, LOCAL, OLD, PROPOSAL, ROOT, START, git, read, sha, write
from recorded44 import PACKETS
from test_capital39 import oracle

import numpy as np

ARCHIVE = LOCAL / "round44-evidence.zip"
MANIFEST = HERE / "verification44.json"


def day(row, stats):
    opening, cash, budget = row["opening"], row["opening"], row["budget"]
    open_units = Counter()
    charged = 0
    for order in row["orders"]:
        n = order["lots"]
        assert n>0 and order["units"]>0 and order["units"]%n==0
        pr,fee = order["premium"],order["fees"]
        assert pr == round(order["price"]*order["units"]*100)
        assert 0<=fee and 0<=order["risk39"]<=budget<=1_000_000
        assert order["i"]>order["decision_i"]
        sign = 1 if order["side"]=="BUY" else -1
        if sign == -1:
            assert order["i"]+555<=914
        open_units[order["pid"]] += sign*order["units"]
        assert open_units[order["pid"]]>=0
        cash-=sign*pr+fee
        assert cash==order["cash"]
        charged+=fee
        stats["minute_orders"]+=1
    assert row["unresolved"]==sum(units>0 for units in open_units.values())
    assert cash==row["cash"] and cash-opening==row["net"] and row["fees"]==charged
    stats["minute_days"]+=1


def path(data, stats):
    opening = 3_000_000
    net = vault = 0
    last = ""
    held=False
    for row in data["rows"]:
        assert last<row["day"] and row["opening"]==opening+net-vault
        assert not held or row["budget"]==0
        last=row["day"]
        day(row,stats)
        net+=row["net"]
        vault=max(vault,net//2,0)
        held|=bool(row["unresolved"])
    assert net==data["summary"]["net"] and opening+net-vault==data["summary"]["ending_liquid"]
    assert vault==data["summary"]["locked_profits"]


def verify_portfolio(group, stats):
    vault = pnl = 0
    for d in group["days"]:
        assert d["opening"]==3_000_000+pnl-vault
        journals=[]
        for i,source,op,*fields in d["merged_journal"]:
            arguments=fields[:-3]
            cash,used,free=fields[-3:]
            assert 0<=used<=d["budget"]<=1_000_000 and free>=0
            assert arguments[0].startswith(source+":")
            journals.append((op,*arguments))
        if journals:
            fixed=next(o["fixed_fee"] for s in d["per_sleeve"].values()
                       for o in s["actual"]["orders"]) if any(s["actual"]["orders"] for s in d["per_sleeve"].values()) else 2360
            expected=oracle((d["opening"],d["budget"],"FIFO_LOT",2,fixed,
                             "INDEPENDENT","NFO"),journals)
            assert expected[:3] == (cash,free,used)
            assert cash==d["closing"]
        else:
            assert not d["net"]
        for v in d["per_sleeve"].values():
            for name in ("actual","same_risk_control","full_risk_control"):
                day(v[name],stats)
        assert d["closing"]==d["opening"]+d["net"]
        assert d["net"]==sum(row["actual"]["net"] for row in d["per_sleeve"].values())
        pnl+=d["net"]
        vault=max(vault,pnl//2,0)
        stats["shared_days"]+=1
        stats["shared_journal_events"]+=len(journals)
    assert pnl==group["summary"]["net"] and vault==group["summary"]["locked"]


def verify_quotes(stats):
    doc=read(HERE/"quote44.json")
    q=next(r for r in read(OLD/"received43.json")["received"] if r["date"]==doc["setup"]["date"])
    path=PACKETS/q["path"]
    assert sha(path)==q["sha256"]
    tokens={}
    with np.load(path,allow_pickle=False) as npz:
        for row in doc["results"].values():
            cash=doc["setup"]["opening_paise"]
            inventory=Counter()
            for order,receipt in zip(row["orders"],row["packet_fills"],strict=True):
                token=int(receipt["token"])
                if token not in tokens:
                    tokens[token]={name:npz[f"{token}_{name}"] for name in ("recv","exch","bp","bq","ap","aq")}
                arrays=tokens[token]
                i=receipt["packet"]
                recv=((int(arrays["recv"][i])+19_800_000_000_000)%86_400_000_000_000)/1e9
                exch=(int(arrays["exch"][i])+19800)%86400
                assert recv==receipt["recv"] and exch==receipt["exch"]
                is_buy=order["side"]=="BUY"
                p="a" if is_buy else "b"
                remain=65*order["lots"]
                gross=0.
                for px,n in zip(arrays[p+"p"][i],arrays[p+"q"][i],strict=True):
                    if px>0 and n>0:
                        take=min(remain,int(n))
                        gross+=take*float(px)
                        remain-=take
                assert remain==0 and round(gross*100)==order["premium"]
                inventory[order["pid"]]+=order["lots"]*(1 if is_buy else -1)
                assert inventory[order["pid"]]>=0
                cash+=order["premium"]*(-1 if is_buy else 1)-order["fees"]
                assert cash==order["cash"]
                stats["received_orders"]+=1
            assert cash==row["cash_paise"] and cash-doc["setup"]["opening_paise"]==row["net_paise"]
            assert row["unresolved"]==sum(lots>0 for lots in inventory.values())


def one_lot_reserve_control(raw, arms):
    out={}
    for route in ("NEAREST_AFFORDABLE_ATM","FRICTION_PER_RESPONSE"):
        out[route]={}
        for arm in arms:
            left,right=raw["lanes"]["ORIGINAL"][arm]["rows"],raw["lanes"][route][arm]["rows"]
            pairs=Counter()
            for a,b in zip(left,right,strict=True):
                assert a["day"]==b["day"]
                details=raw["intent_detail"][a["day"]]["routes"]
                av={o["decision_i"]:o for o in a["orders"] if o["side"]=="BUY"}
                bv={o["decision_i"]:o for o in b["orders"] if o["side"]=="BUY"}
                for clock in sorted(av.keys()&bv.keys()):
                    l=details["ORIGINAL"][str(clock)]["expression"]
                    r=details[route][str(clock)]["expression"]
                    if av[clock]["contract"]!=bv[clock]["contract"]:
                        pairs["changed_contract_both_funded"]+=1
                        if l["minimum_reserve_paise"]==r["minimum_reserve_paise"]:
                            pairs["changed_contract_equal_reserve"]+=1
            out[route][arm]=dict(pairs)
    return out


def receipts():
    stats=Counter()
    bindings={}
    reserve={}
    for prefix in ("economic","intent","route","portfolio"):
        docs=sorted(HERE.glob(f"{prefix}-*.json"))
        for note in (f for f in docs if "-counts" not in f.name and "-freeze" not in f.name):
            expected=read(note)["raw_sha256"]
            raw=LOCAL/note.name.replace(prefix+"-",prefix+"-orders-",1)
            assert sha(raw)==expected
            bindings[raw.name]=expected
            blob=read(raw)
            if prefix=="portfolio":
                for a in ARMS:
                    verify_portfolio(blob[a],stats)
            else:
                for lane in blob["lanes"].values():
                    for arm in ARMS:
                        if prefix=="economic":
                            for d in lane[arm].values():
                                path(d,stats)
                        else:
                            path(lane[arm],stats)
                if prefix=="route":
                    reserve[note.stem]=one_lot_reserve_control(blob,ARMS)
    for rec in read(HERE/"recorded44.json")["recomputed"].values():
        for a in ARMS:
            day(rec["arms"][a],stats)
    verify_quotes(stats)
    return dict(checks=dict(stats), reserve_matched=reserve, raw_members=bindings,
                scope="Independent order cash, price/quantity, date continuities and shared journal. Does not reconstruct every exact source or fit.")


def archive_records(report):
    bindings=report["raw_members"]
    if not ARCHIVE.exists():
        with ZipFile(ARCHIVE,"w",ZIP_DEFLATED,compresslevel=8) as archive:
            for digest in sorted(set(bindings.values())):
                name=next(n for n,h in bindings.items() if h==digest)
                archive.write(LOCAL/name,digest+".json")
    with ZipFile(ARCHIVE) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist())=={h+".json" for h in bindings.values()}
        for name in archive.namelist():
            assert sha256(archive.read(name)).hexdigest()==name.split(".")[0]
    return report | dict(archive=ARCHIVE.name, archive_sha256=sha(ARCHIVE))


def deliver():
    verification=archive_records(receipts())
    if MANIFEST.exists():
        assert verification==read(MANIFEST)
    else:
        write(MANIFEST,verification)
    print(verification["checks"],len(verification["raw_members"]),"raw ledgers",flush=True)


def verify_delivery():
    report=read(HERE/"delivery44.json")
    for name,h in report["files"].items():
        value=git("show",f"HEAD:{HERE.relative_to(ROOT).as_posix()}/{name}")
        assert sha256(value).hexdigest()==h,name
    registry=read(PROPOSAL/"families44.json")["families"]
    assert set(report["families"])=={f["id"] for f in registry}
    assert sum(len(f["cells"]) for f in registry)==45
    for family in registry:
        ident=family["id"]
        commit=report["families"][ident]["commit"]
        assert ident+".md" in git("show","--pretty=format:","--name-only",commit).decode()
        assert set(report["families"][ident]["cells"])=={c["id"] for c in family["cells"]}
    assert git("diff","--check",START,"HEAD")==b""
    deliver()
    print("15 family commits and 45 cell dispositions verified",flush=True)


if __name__=="__main__":
    {"archive":deliver,"verify":verify_delivery}[sys.argv[1]]()

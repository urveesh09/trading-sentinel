"""Rebuild accepted order arithmetic and bind the local research evidence."""
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

from common43 import HERE, LOCAL, R, guard, sha, write_once
from economics43 import FLOORS, SOURCES, verified_pdfs

FUNDED_PREFIXES=("economics-","cross-")
ARCHIVE=LOCAL/"round43-evidence.zip"


def paise(price,units):
    return int(Decimal(str(price))*units*100)


def verify_row(row, floor, *, exactly_two=False):
    cash=row["opening"]
    inventory=Counter()
    gross=fees=0
    assert 0<=row["budget"]<=min(1_000_000,max(0,cash-floor))
    assert 0<=row["risk_peak"]<=row["budget"]
    for event in row["orders"]:
        n=event["lots"]
        assert type(n) is int and n>0 and event["units"]%n==0 and event["decision_i"]<event["i"]
        money=paise(event["price"],event["units"])
        assert money==event["premium"]
        side=1 if event["side"]=="BUY" else -1
        if side==1 and exactly_two:
            assert n==2
        inventory[event["pid"]]+=side*n
        assert inventory[event["pid"]]>=0
        gross-=side*money
        fees+=event["fees"]
        cash-=side*money+event["fees"]
        assert cash==event["cash"] and event["risk39"]<=row["risk_peak"]
    assert cash==row["cash"] and cash-row["opening"]==row["net"]==gross-fees
    assert row["unresolved"]==sum(n>0 for n in inventory.values())
    assert row["gross"]==gross and row["fees"]==fees
    return len(row["orders"])


def verify_wallet(path, floor, exactly_two=False):
    pnl=vault=0
    orders=0
    days=[]
    for row in path["rows"]:
        assert row["opening"]==3_000_000+pnl-vault
        orders+=verify_row(row,floor,exactly_two=exactly_two)
        pnl+=row["net"]
        vault=max(vault,pnl//2)
        days.append(row["day"])
    assert days==sorted(set(days))
    summary=path["summary"]
    assert summary["net"]==pnl and summary["orders"]==orders
    assert summary["ending_liquid"]==3_000_000+pnl-vault and summary["locked_profits"]==vault
    assert summary["unresolved"]==sum(r["unresolved"] for r in path["rows"])
    return orders,len(days)


def verify_economics():
    orders=fixed_orders=days=0
    for u in ("NIFTY","SENSEX"):
        for source in SOURCES:
            compact=R.read(HERE/f"economics-{u}-{source}.json")
            path=LOCAL/compact["file"]
            assert sha(path)==compact["sha256"]
            a=R.read(path)
            for lane,arms in a["lanes"].items():
                for arm,v in arms.items():
                    rec=v["fixed_archived_prices"]
                    total=0
                    for r in rec:
                        cash=0
                        for o in r["orders"]:
                            assert o["gross"]==paise(o["price"],o["units"])
                            cash+=(o["gross"] if o["side"]=="SELL" else -o["gross"])-o["fee"]
                        assert cash==r["reprice_arithmetic_net"]
                        total+=cash
                        fixed_orders+=len(r["orders"])
                    assert compact["lanes"][lane][arm]["fixed_after"]==total
                    for name,wallet in v["wallets"].items():
                        n,d=verify_wallet(wallet,FLOORS[name])
                        orders+=n
                        days+=d
                        assert compact["lanes"][lane][arm]["wallets"][name]==wallet["summary"]
    return dict(path_orders=orders,fixed_orders=fixed_orders,dated_rows=days)


def verify_cross():
    orders=days=0
    for u in ("NIFTY","SENSEX"):
        note=R.read(HERE/f"cross-{u}.json")
        path=LOCAL/note["raw_receipt"]["file"]
        assert sha(path)==note["raw_receipt"]["sha256"]
        complete=R.read(path)
        for key,arms in complete.items():
            for arm,paths in arms.items():
                for name,book in paths.items():
                    if name=="independent_intents":
                        for row in book:
                            orders+=verify_row(row,FLOORS["PRIMARY"],exactly_two=True)
                            days+=1
                    else:
                        assert note["variants"][key][arm][name]==book["summary"]
                        n,d=verify_wallet(book,FLOORS[name],exactly_two=True)
                        orders+=n
                        days+=d
    return dict(path_orders=orders,dated_or_intent_rows=days)


def archives():
    sources={}
    for metadata in ("pipeline43.json","gate-power43.json"):
        sources.update(R.read(HERE/metadata)["receipts"])
    for path in sorted(LOCAL.glob("*.json.gz")):
        if path.name.startswith(FUNDED_PREFIXES):
            sources[path.name]=sha(path)
    assert len(sources)==40, len(sources)
    if not ARCHIVE.exists():
        added=set()
        with ZipFile(ARCHIVE,"x") as z:
            for n,h in sources.items():
                if h in added:
                    continue
                p=LOCAL/n
                ext=".json.gz" if n.endswith(".json.gz") else ".json"
                z.write(p,h+ext,compress_type=ZIP_STORED if ext.endswith(".gz") else ZIP_DEFLATED)
                added.add(h)
    with ZipFile(ARCHIVE) as z:
        assert len(z.namelist())==len(set(sources.values()))
        for name in z.namelist():
            blob=z.read(name)
            assert sha256(blob).hexdigest()==name.split(".")[0]
    return dict(name=ARCHIVE.name,sha256=sha(ARCHIVE),bytes=ARCHIVE.stat().st_size,files=sources)


def final():
    for name in ("economics","pipeline","cross","gates","native"):
        guard(name)
    econ,cross=verify_economics(),verify_cross()
    archive=archives()
    older=HERE.with_name("2026-11-18-expiry-en86")
    en87=R.read(older/"verification8.json")
    assert sha(older/"results8.json")==en87["result_sha256"]
    report=dict(economics=econ,attribution=cross,archive=archive,public_documents=verified_pdfs(),
                en87_exact_result_sha256=en87["result_sha256"],
                received_native=R.read(HERE/"native-support43.json")["counts"],
                scope="Integer cash, inventory and disclosed bounds rebuilt. Forecasts and market conditions not independently reconstructed.")
    write_once(HERE/"verification43.json",report)
    return report


if __name__=="__main__":
    print(final())

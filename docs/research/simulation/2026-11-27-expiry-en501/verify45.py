"""Verify EN501–EN515 study integrity, financial receipts and stage boundaries."""
from collections import Counter
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from common45 import HERE, LOCAL, PLAN, ROUND44, git, guard, hash_file, read, relative, sha, write

FAMILY_COMMITS = ("EN501","EN502","EN503","EN505")
FREEZES = ("evidence","economics-v2","opportunity-v2","mechanism")
ARCHIVE = LOCAL/"round45-opportunity.zip"
OUTCOMES = {
    "EN501": ("DIAGNOSTIC","DIAGNOSTIC","INFERENCE_UNDERPOWERED"),
    "EN502": ("REFERENCE","INPUT_UNAVAILABLE","DIAGNOSTIC"),
    "EN503": ("DIAGNOSTIC","DIAGNOSTIC","DIAGNOSTIC"),
    "EN504": ("REFERENCE","INPUT_UNAVAILABLE","INPUT_UNAVAILABLE"),
    "EN505": ("REFERENCE","ALIAS","FIT_UNSUPPORTED"),
    "EN506": ("FIT_UNSUPPORTED",)*3,
    "EN507": ("FIT_UNSUPPORTED","FIT_UNSUPPORTED","INPUT_UNAVAILABLE"),
    "EN508": ("REFERENCE","INPUT_UNAVAILABLE","INPUT_UNAVAILABLE"),
    "EN509": ("INPUT_UNAVAILABLE",)*3,
    "EN510": ("REFERENCE","FIT_UNSUPPORTED","FIT_UNSUPPORTED"),
    "EN511": ("REFERENCE","FIT_UNSUPPORTED","FIT_UNSUPPORTED"),
    "EN512": ("REFERENCE","FIT_UNSUPPORTED","FIT_UNSUPPORTED"),
    "EN513": ("REFERENCE","REFERENCE","FIT_UNSUPPORTED"),
    "EN514": ("REFERENCE","FIT_UNSUPPORTED","FIT_UNSUPPORTED"),
    "EN515": ("REFERENCE","FIT_UNSUPPORTED","FIT_UNSUPPORTED"),
}


def witness(row, threshold, cutoff):
    x = row["witness"]
    assert x["decision"] == row["first"] and x["decision"] <= x["buy"] < x["sale"] <= row["through"] <= cutoff
    assert x["buy_paise"] > 0 and x["fees_paise"] > 0
    net = x["sell_paise"]-x["buy_paise"]-x["fees_paise"]
    assert x["net_paise"] == net and 100*net >= threshold*x["buy_paise"]


def verify_opportunities(create):
    receipts = [read(HERE/f"opportunity-{index}.json") for index in ("NIFTY","SENSEX")]
    if create and not ARCHIVE.exists():
        with ZipFile(ARCHIVE,"w",compression=ZIP_DEFLATED,compresslevel=9) as archive:
            for receipt in receipts:
                archive.write(LOCAL/receipt["datafile"],receipt["datafile"])
    counts = Counter()
    with ZipFile(ARCHIVE) as archive:
        import hashlib
        import json
        assert archive.testzip() is None and set(archive.namelist()) == {z["datafile"] for z in receipts}
        for receipt in receipts:
            raw = archive.read(receipt["datafile"])
            assert hashlib.sha256(raw).hexdigest() == receipt["sha256"]
            panel = json.loads(raw)
            for arm in ("ordinary","adverse"):
                assert sorted(panel[arm]) == receipt["dates"]
                for delay in ("0","1"):
                    items = [d[delay] for d in panel[arm].values()]
                    for target in ("20","50","100"):
                        date_count = episode_count = 0
                        for item in items:
                            matches = item["thresholds"][target]
                            date_count += matches["episodes"] > 0
                            episode_count += matches["episodes"]
                            assert matches["episodes"] == sum(matches["miss_categories"].values())
                            counts["minute_episode_witnesses"] += matches["episodes"]
                            assert len(matches["episode_receipts"]) == matches["episodes"]
                            for row in matches["episode_receipts"]:
                                witness(row,int(target),914)
                        summary = receipt["summary"][arm][delay]["thresholds"][target]
                        assert summary["eligible_date_prevalence_identification_interval"] == [date_count,len(items)]
                        assert summary["episodes"] == episode_count
        for item in read(HERE/"opportunity-Q.json").values():
            for target,metrics in item["thresholds"].items():
                for e in metrics["episode_receipts"]:
                    witness(e,int(target),15*3600+14*60)
                    counts["received_episode_witnesses"] += 1
    return counts | {"opportunity_archive_sha256":sha(ARCHIVE)}


def verify_economics():
    order_count = 0
    for index in ("NIFTY","SENSEX"):
        received = read(HERE/f"economics-{index}.json")
        reference = read(ROUND44/f"economic-{index}-P21.json")
        for arm in ("ordinary","adverse"):
            base = received["proxy"]["common"][arm]
            assert base["summary"] == reference["lanes"]["RAW_UNITS|BASE"][arm]["PRIMARY"]
            assert base["summary"]["dates"] == sum(base["waterfall"].values())
            assert base["fee_uncertainty"]["fixed_orders_add_5_paise"] == base["summary"]["net"] - base["summary"]["orders"]*500
            for lane in received["proxy"].values():
                assert lane[arm]["cash_steps"] == lane[arm]["summary"]["orders"]
                sm = lane[arm]["summary"]
                assert sm["gross"]-sm["fees"] == sm["net"]
                order_count += sm["orders"]
    q = read(HERE/"same-ceiling45.json")
    for arm in ("ordinary","adverse"):
        original, immediate = (q[arm][k] for k in ("SOURCE_LIMIT","IMMEDIATE_FRESH_CROSS"))
        assert original["orders"] == immediate["orders"] and original["packet_fills"] == immediate["packet_fills"]
        price_flow = sum((1 if x["side"]=="SELL" else -1)*x["premium"]-x["fees"] for x in immediate["orders"])
        assert price_flow == immediate["net_paise"] and not immediate["unresolved"]
    return order_count


def verify_evidence():
    capacity = read(HERE/"gate-capacity.json")
    raw = read(HERE/"null-and-power.json")
    assert len(raw["masks"]) == 7 and raw["settings"]["panels"] == 10000
    assert capacity["attainable_bounds"]["650"]["inherited_first"] == 261
    expiry_target = str(raw["settings"]["qualification_horizon_expiries"])
    for mask, worlds in raw["masks"].items():
        assert len(worlds) == 9
        for by_time in worlds.values():
            previous = Counter()
            for date in raw["settings"]["horizons"]:
                r = by_time[str(date)]
                if mask != "DENSE_CONTROL":
                    assert r["inherited_gate_candidate_dates"] == 0
                for method,b in r["methods"].items():
                    assert 0 <= previous[method] <= b["count"] <= b["panels"] == raw["settings"]["panels"]
                    assert b["interval95"][0] <= b["rate"] <= b["interval95"][1]
                    previous[method] = b["count"]
        if mask != "DENSE_CONTROL":
            assert worlds["moderate_250"][expiry_target]["methods"]["cash_10000"]["rate"] < .80
    return sum(len(v) for v in raw["masks"].values())*raw["settings"]["panels"]


def family_registry():
    out = {}
    for family in read(PLAN/"families45.json")["families"]:
        name = family["id"]
        rows = {cell["id"]:dict(contrast=cell["contrast"],status=status)
                for cell,status in zip(family["cells"],OUTCOMES[name],strict=True)}
        if name in FAMILY_COMMITS:
            identity = git("log","-1","--format=%H","--",relative(HERE/f"{name}.md")).decode().strip()
            assert identity
        else:
            identity = None
        out[name] = dict(cells=rows, result_commit=identity)
    return out


def entry(command):
    assert command in ("build","verify")
    for stage in FREEZES:
        guard(stage)
    stats = dict(verify_opportunities(command=="build"))
    stats["wallet_order_checks"] = verify_economics()
    stats["synthetic_panels"] = verify_evidence()
    manifest = HERE/"delivery45.json"
    files = sorted(p for p in HERE.iterdir() if p.is_file() and p!=manifest)
    record = dict(proposal="da56f407", families=family_registry(), stats=stats,
                  verified_files={p.name:hash_file(p) for p in files}, prospective_nominees=[])
    if command=="build":
        write(manifest,record)
    else:
        assert read(manifest) == record
        for file,oid in record["verified_files"].items():
            assert git("rev-parse",f"HEAD:{relative(HERE/file)}").decode().strip() == oid
    print(stats,flush=True)


if __name__ == "__main__":
    entry(sys.argv[1])

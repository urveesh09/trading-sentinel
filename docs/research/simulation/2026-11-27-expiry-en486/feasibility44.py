"""Evidence gates for the conditional received-information and successor families."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import sys

from common44 import HERE, OLD, PROPOSAL, read, sha, write
from recorded44 import PACKETS, metadata

import numpy as np


def coverage():
    archive = read(OLD / "received43.json")
    count = {"min_independent_fit_dates":30, "min_action_rows":300,
             "quote":{}, "joined_constituent_dates":archive["aligned_constituent_panels"],
             "joined_signed_release_dates":archive["aligned_signed_event_feeds"]}
    for item in archive["received"]:
        date = item["date"]
        metadata_by_token = {d["token"]:d for d in metadata(date)}
        p = PACKETS / item["path"]
        assert sha(p) == item["sha256"]
        with np.load(p, allow_pickle=False) as npz:
            summary = Counter()
            for key in sorted(k for k in npz.files if k.endswith("_recv")):
                token = int(key.split("_")[0])
                instrument = metadata_by_token.get(token)
                if instrument is None:
                    summary["unknown_identity"] += 1
                    continue
                under, kind, expiry = (instrument[x] for x in ("underlying","type","expiry"))
                recv = npz[key]
                exch = npz[f"{token}_exch"] * 1_000_000_000
                bp = npz[f"{token}_bp"][:,0]
                ap = npz[f"{token}_ap"][:,0]
                bq = npz[f"{token}_bq"][:,0]
                aq = npz[f"{token}_aq"][:,0]
                # Bound the inventory to post-registration tradable quotes; use
                # metadata dated at capture, never present-day token inference.
                registered = int(datetime.fromisoformat(instrument["added_at"]).timestamp()*1e9)
                good = ((recv>=registered) & (exch>0) & (recv>=exch) & (recv-exch<=2_000_000_000)
                        & (bp>0) & (ap>=bp) & (bq>0) & (aq>0))
                if not np.any(good):
                    continue
                group = f"{under}|{kind}|{expiry if expiry == date else 'OTHER'}"
                summary[group+"|tokens"] += 1
                summary[group+"|fresh_depth"] += int(np.count_nonzero(good))
            count["quote"][date] = dict(summary)
    dates = []
    with_flow = []
    for date, row in count["quote"].items():
        option = row.get(f"NIFTY|CE|{date}|tokens",0)+row.get(f"NIFTY|PE|{date}|tokens",0)
        if option:
            dates.append(date)
            if row.get("NIFTY|FUT|OTHER|tokens",0):
                with_flow.append(date)
    count["received_same_day_option_dates_upper_bound"] = dates
    count["received_same_day_option_and_futures_dates_upper_bound"] = with_flow
    count["source_basket_inventory_scope"] = (
        "Retained study evidence and previous joined-input inventory. No all-machine or external service completeness claim.")
    return count


BLOCKS = {
    "EN495": ("FIT_UNSUPPORTED", "Fresh own/peer depth exists for at most one NIFTY expiry. Thirty independent fit dates and a complete later-paid outcome panel are absent."),
    "EN496": ("FIT_UNSUPPORTED", "At most one expiry has joined option and futures received depth. The archive does not provide a multi-date fifteen-second sampled-flow panel with later executable labels."),
    "EN497": ("DATA_BLOCKED", "The retained inputs establish no synchronized dated-weight constituent and sector panel joined to executable options."),
    "EN498": ("DATA_BLOCKED", "The retained inputs establish no authenticated original announcement, receipt/consensus and later executable option response panel."),
    "EN499": ("PREREQUISITE_BLOCKED", "No eligible new received input or thirty independent reached checkpoints with balanced incremental labels. Native management remains available only as a reference."),
}


def run():
    c = coverage()
    assert len(c["received_same_day_option_dates_upper_bound"]) < c["min_independent_fit_dates"]
    assert len(c["received_same_day_option_and_futures_dates_upper_bound"]) < c["min_independent_fit_dates"]
    assert c["joined_constituent_dates"] == c["joined_signed_release_dates"] == 0
    registry = read(PROPOSAL/"families44.json")["families"]
    dispositions = {}
    for row in registry:
        if row["id"] not in BLOCKS:
            continue
        state, why = BLOCKS[row["id"]]
        dispositions[row["id"]] = {cell["id"]:dict(status=state, reason=why) for cell in row["cells"]}
    dispositions["EN499"]["EN499:0001"]["status"] = "NATIVE_REFERENCE_ONLY"
    write(HERE/"feasibility44.json",dict(coverage=c, families=dispositions))


if __name__=="__main__":
    run()

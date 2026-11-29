"""Coverage-only gates for EN588–592. Query keys and counts, never prices."""
from collections import Counter
from contextlib import closing
from pathlib import Path
import json
import sqlite3

import archives as A
import minute_inputs as M
from benchmark import SOURCE
from docs.research.simulation.expiry_replay.evidence import File
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new

HERE = A.HERE
EN564 = A.SIM / "2026-11-28-expiry-en564"


def next_expiry(source_counts):
    out = {}
    out_dates = {}
    with closing(sqlite3.connect(SOURCE.as_uri() + "?mode=ro", uri=True)) as conn:
        for index, panel in source_counts.items():
            exposures = A.archived_theses(index, panel["dates"])
            menu = {}
            for day, records in exposures.items():
                if not records["market"]:
                    continue
                M.admission(index, day, dated=True)
                # Indexed expiry bounds exclude past expiries. Read only dates,
                # interval labels and row/strike counts for the approved day.
                candidates = conn.execute(
                    """SELECT expiry, interval, COUNT(*), COUNT(DISTINCT strike) FROM candles
                       WHERE kind='option' AND underlying=? AND expiry>?
                       AND datetime>=? AND datetime<? GROUP BY expiry, interval ORDER BY expiry, interval""",
                    (index, day, day, day + " 24:00:00"),
                ).fetchall()
                clock_rows = {}
                for event in records["market"].values():
                    minute = event["minute"]
                    last = f"{day} {minute // 60:02}:{minute % 60:02}:00"
                    prior = minute - 1
                    first = f"{day} {prior // 60:02}:{prior % 60:02}:00"
                    entries = conn.execute(
                        """SELECT expiry, interval, COUNT(DISTINCT strike) FROM candles
                           WHERE kind='option' AND underlying=? AND expiry>?
                           AND datetime>=? AND datetime<? GROUP BY expiry, interval ORDER BY expiry, interval""",
                        (index, day, first, last),
                    ).fetchall() if candidates else []
                    clock_rows[minute] = entries
                menu[day] = dict(later_series=candidates, causal_decision_menu=clock_rows)
            out_dates[index] = menu
            out[index] = dict(thesis_dates=len(menu), thesis_clocks=sum(len(row["causal_decision_menu"])
                             for row in menu.values()), any_later_chain_dates=sum(bool(row["later_series"])
                             for row in menu.values()), any_decision_chain_dates=sum(any(row["causal_decision_menu"].values())
                             for row in menu.values()), certified_next_listed_receipt_dates=0)
    return dict(counts=out, dates=out_dates, disposition="DATA_BLOCKED",
                limitation="Historical next-listed token/catalogue and aligned option order evidence are required")


def earlier(source_counts):
    coverage = {}
    for name in ("morning", "midday"):
        rows = [r["coverage"][name] for r in source_counts["NIFTY"]["dates"].values()]
        coverage[name] = dict(expected_minutes=sum(r["expected"] for r in rows),
                              warm_index_futures_minutes=sum(r["warm"] for r in rows),
                              with_minute_option_observation=sum(r["option_minutes"] for r in rows),
                              all_windows_with_option=int(sum(r["option_minutes"] == r["expected"] for r in rows)),
                              unchanged_source_permitted_minutes=0)
    # The outer 13:00 admission is not the only window. P21's frozen EARLY
    # indicator independently intersects S9.window and E03_ENV's rule.
    start = M.S9.WIN[0]
    rule_start = M.data8.L7.E03_ENV.start
    if start < 780 or rule_start < 780:
        raise ValueError("Reassess EARLY source binding; the documented hours changed")
    return dict(disposition="SOURCE_SEMANTICS_BLOCKED",
                source="P21 EARLY / EN87 / E03_ENV, original causal OI criterion",
                early_feature_start=start, original_e03_start=rule_start,
                support=coverage, full_day_wallet="NOT_OPENED")


def receipt_inventory():
    import numpy as np
    import quotes46
    identity = quotes46.receipt()
    spec_path = quotes46.ROOT_META / "instruments.jsonl"
    manifest = quotes46.ROOT_META / "manifest.json"
    File(spec_path, identity["instruments"]).verify()
    File(manifest, identity["exported_manifest"]).verify()
    data = [json.loads(line) for line in spec_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    metadata = read(manifest)
    kinds = dict(Counter(row["type"] for row in data))
    with np.load(quotes46.PACKET, allow_pickle=False) as store:
        recorded = {row["token"] for row in data if f"{row['token']}_recv" in store.files}
        future_depth = sum(row["type"] == "FUT" and row["token"] in recorded
                           and all(f"{row['token']}_{field}" in store.files for field in ("bp", "bq", "ap", "aq"))
                           for row in data)
    later = [r for r in data if r["type"] in ("CE", "PE") and r["underlying"] == "NIFTY"
             and r["expiry"] > quotes46.DATE]
    prior = A.PRE45 / "DISPOSITIONS.md"
    old = prior.read_text(encoding="utf-8")
    if not all(s in old for s in ("At most one expiry joins", "No joined dated-weight")):
        raise ValueError("Predecessor received evidence bounds have changed")
    return dict(EN590=dict(disposition="DATA_BLOCKED", required_dates=5, required_events=30,
                    maximum_eligible_joint_expiries=1, catalogue_types=kinds,
                    chunks=len(metadata["chunks"]), cited_prior="EN506 joint Q coverage",
                    futures_with_normalized_depth=future_depth,
                    limitation="The NPZ includes one futures depth schema; legacy tape adapters strip those fields. The raw export covers at most one eligible expiry"),
                EN591=dict(disposition="DATA_BLOCKED", required_dates=5, required_events=30,
                    certified_joint_dates=0, catalogue_types=kinds, cited_prior="EN508",
                    limitation="No dated top-ten weight and synchronized stock/index/futures/options receipt panel in the eligible export"),
                EN592=dict(disposition="DATA_BLOCKED", required_releases=10, certified_joint_releases=0,
                    cited_prior="EN509 and EN533",
                    limitation="No immutable official RBI text/hash with actual first-received time and joined eligible Q execution"),
                inspected=dict(catalogue_sha256=identity["instruments"],
                               raw_manifest_sha256=identity["exported_manifest"],
                               q_next_expiry=dict(date=quotes46.DATE, indexed_later_listings=len(later),
                                   later_tokens_with_received_keys=sum(r["token"] in recorded for r in later)),
                               predecessor_sha256=digest(prior),
                               scope="Existing exposed Q metadata and predecessor coverage only"))


if __name__ == "__main__":
    counts = read(HERE / "source-counts.json")["indices"]
    data = receipt_inventory() | dict(EN588=next_expiry(counts), EN589=earlier(counts))
    write_new(HERE / "inventory-results.json", data)
    print("EN588", data["EN588"]["counts"], "EN589", data["EN589"]["source"],
          "EN590/591/592", [data[name]["disposition"] for name in ("EN590", "EN591", "EN592")])

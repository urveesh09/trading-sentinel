"""EN562: what happened to each reference-funded episode under every phase.

Descriptive, added after scoring, from the scored schedule logs and orders.
Monitoring: expired, stale, above the original ceiling at the check,
shadowed by the latch or after 15:00. Arrival: the admitted intent did not
fill. Account path: busy, cooldown, prior anchor or six-intent cap. Funded:
compared with the event-driven fill price of the same episode.
"""
from collections import Counter
from statistics import median

from study554 import DELAYS, HERE, PARENT, PHASES, PROFILES, blobs, read, write

MONITORING = ("EXPIRED_AT_CHECK", "STALE_AT_CHECK", "ABOVE_CEILING_AT_CHECK", "SHADOWED_BY_LATCH",
              "AFTER_ENTRY_WINDOW")
PATH = ("BUSY_COOLDOWN_OR_PRIOR_ANCHOR", "SIX_INTENT_CAP", "BOOK_HALTED", "SIZE_CASH_OR_DEPTH")


def vwap(row, key):
    buy, = [o for o in row["orders"] if o["key"] == key and o["side"] == "BUY"]
    return buy["premium"] / buy["units"], buy


def main():
    data = read(HERE / "EN562-Q.json")
    archive = read(PARENT / "EN527-Q.json")
    out = dict(result_blob=blobs([HERE / "EN562-Q.json"]), books={})
    for group, (_, phases) in PHASES.items():
        for profile in PROFILES:
            for scenario in DELAYS:
                ref = archive[f"retest|{profile}|{scenario}|base"]
                funded = {t["episode"]: t["key"] for t in ref["trace"] if t["result"] == "FUNDED"}
                per_phase = {}
                for phase in phases:
                    row = data["records"][f"EN562-{group}-p{phase:g}|{profile}|{scenario}|base"]
                    log = {x["episode"]: x["status"] for x in row["schedule"]["log"]}
                    trace = {t["episode"]: t for t in row["trace"]}
                    classes = Counter()
                    detail = {}
                    for episode, key in funded.items():
                        status = log[episode]
                        if status in MONITORING:
                            label = "MONITORING:" + status
                        elif status == "NONFILL":
                            label = "ARRIVAL:NONFILL"
                        elif status in PATH:
                            label = "ACCOUNT_PATH:" + status
                        else:
                            mine, _ = vwap(row, trace[episode]["key"])
                            theirs, _ = vwap(ref, key)
                            label = ("FUNDED:CHEAPER" if mine < theirs else
                                     "FUNDED:DEARER" if mine > theirs else "FUNDED:SAME_PRICE")
                        classes[label] += 1
                        detail[episode] = label
                    extra = [t["episode"] for t in row["trace"]
                             if t["result"] == "FUNDED" and t["episode"] not in funded]
                    waits = [t["decision"] - t["source_clock"] for t in row["trace"]]
                    per_phase[f"p{phase:g}"] = dict(
                        net=row["realized_net"], classes=dict(classes), episodes=detail,
                        funded_outside_reference=len(extra),
                        median_admitted_wait=median(waits) if waits else None)
                names = sorted({k for v in per_phase.values() for k in v["classes"]})
                summary = {n: dict(median=median(v["classes"].get(n, 0) for v in per_phase.values()),
                                   most=max(v["classes"].get(n, 0) for v in per_phase.values()))
                           for n in names}
                out["books"][f"{group}|{profile}|{scenario}"] = dict(
                    reference_funded=len(funded), phases=per_phase, summary=summary,
                    median_funded_outside_reference=median(
                        v["funded_outside_reference"] for v in per_phase.values()),
                    median_admitted_wait=median(v["median_admitted_wait"] for v in per_phase.values()))
    for key, value in out["books"].items():
        print(key, "wait", round(value["median_admitted_wait"], 2), "outside",
              value["median_funded_outside_reference"],
              {k: (v["median"], v["most"]) for k, v in value["summary"].items()})
    write(HERE / "EN562-misses.json", out)


if __name__ == "__main__":
    main()

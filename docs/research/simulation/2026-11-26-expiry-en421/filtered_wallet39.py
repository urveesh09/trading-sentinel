"""Run the calibration-admitted EN423 case through a continuous, verified capital wallet."""
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
import sys

import action39 as A
import forecast39 as F
import run39 as Run
from action39 import HERE, R

FREEZE = HERE / "filtered-wallet-freeze.json"
OUTPUT = HERE / "filtered-wallet-index.json"
CACHE = HERE / "_local/filtered-wallet"


def gated():
    index = R.read(F.OUTPUT)
    return {k: v for k, v in index.items() if v["status"] == "ECONOMIC_GATE_PASS_REQUIRES_WALLET"}


def materialize(key, item):
    u, cid, *_ = key.split("|")
    file = F.CACHE / item["file"]
    assert R.sha(file) == item["sha256"]
    result = R.read(file)
    assert result["status"] == item["status"]
    case = A.Case(cid, 423, "PRIOR_CALIBRATION", item["contract"] or "ITM1",
                  "NET_PREMIUM" if item["params"]["loss_domain"] == "PREMIUM35" else "NET_INDEX",
                  params=(("target", item["params"]["net_target_R"]),))
    book = A.run37.books()[u]
    dates = {t.day: t for t in book}
    prior_fits = {date: model for model in result["earlier_date_fits"] if model["admitted"]
                  for date in model["evaluation"]}
    maps = {t.day: [] for t in book}
    labels = {}
    for row in result["gated_actions"]:
        date, i, j, direction = (row[k] for k in ("date", "i", "j", "side"))
        assert date in prior_fits and prior_fits[date]["calibration"][-1] < date
        assert min(row["predicted"]) > 0
        event = A.Event(i, direction, i, horizon=20)
        t = dates[date]
        status, plan = A.bind(t, event, case)
        binding = plan["meta"]["action39"]
        assert status == "BOUND" and plan["j"] == j
        assert binding["order_limit"] == row["action"]["order_limit"]
        assert binding["decision_minute"] == row["action"]["decision_minute"]
        maps[date].append(event)
        labels[date, i, j] = row["outcomes"]
    return case, book, maps, labels


def prepare():
    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    Run.guard(HERE / "forecast-freeze.json")
    cases = {}
    for key, item in gated().items():
        assert item["family"] == 423, "A different gated family requires its own funded lifecycle"
        c, tapes, events, labels = materialize(key, item)
        assert len(labels) == item["calibrated"]["selected"]
        cases[key] = dict(spec=asdict(c), dates=sum(bool(x) for x in events.values()), actions=len(labels),
                          source=item["sha256"], chronology="Earlier dates only; prior economic admission")
    R.atomic(FREEZE, dict(files={n: R.sha(HERE / n) for n in ("filtered_wallet39.py", F.OUTPUT.name)},
                         ancestor=A.run37.ancestor_sources(), cases=cases,
                         label_index=R.sha(F.PANEL_PATH), source=R.sha(HERE / "forecast-freeze.json")))
    print("Verified prior-only admitted case bindings", cases, flush=True)


def score():
    manifest = Run.guard(FREEZE)
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    CACHE.mkdir(parents=True, exist_ok=True)
    results = {}
    for key, item in gated().items():
        c, tapes, events, labels = materialize(key, item)
        assert manifest["cases"][key]["spec"] == R.clean(asdict(c))
        for mode in ("LEGACY_TURNOVER", "FIFO_LOT"):
            c = A.Case(**{**asdict(c), "mode": mode})
            records = {}
            comparisons = 0
            for arm in ("ordinary", "adverse", "initial_delay", "sale_delay", "extra_spread", "thin", "catastrophe"):
                records[f"INDEPENDENT|{arm}"] = Run.path(tapes, c, arm, events=events)
            for mandate, floor in A.MANDATES.items():
                for ai, arm in enumerate(("ordinary", "adverse")):
                    rows = Run.path(tapes, c, arm, floor, events=events)
                    records[f"{mandate}|{arm}"] = rows
                    for day in rows["rows"]:
                        for o in day["orders"]:
                            if o["side"] != "BUY":
                                continue
                            label = labels[(day["day"], o["decision_i"], o["j"])][ai]
                            assert label[2] == o["i"] and label[6] == o["price"], (day["day"], o)
                            exits = [z for z in day["orders"] if z["pid"] == o["pid"] and z["side"] == "SELL"]
                            assert bool(exits) == (label[3] is not None)
                            if exits:
                                assert exits[0]["i"] == label[3] and exits[0]["price"] == label[7]
                            comparisons += 1
            run_key = f"{key}|{mode}"
            dest = CACHE / (Run.digest(run_key)[:20] + ".json.gz")
            R.atomic(dest, records)
            results[run_key] = dict(metrics={k: v["metrics"] for k, v in records.items()},
                                    matched_labels=comparisons, file=dest.name, sha256=R.sha(dest))
    R.atomic(OUTPUT, results)
    print(f"Accepted {len(results)} funded-wallet comparison records", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare()
    elif sys.argv[1] == "score":
        score()

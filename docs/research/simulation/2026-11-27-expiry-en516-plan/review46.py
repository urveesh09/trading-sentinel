"""Causal signal-count and archive review. No order placement or policy scoring."""
import ast
from collections import Counter, namedtuple
from datetime import datetime, timedelta
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import sys
from typing import Optional

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLD = HERE.with_name("2026-11-27-expiry-en501")
PROD = ROOT.with_name("Production_Trading-sentinel")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def isolated_signal():
    path = PROD / "python-engine" / "expiry_e02.py"
    parsed = ast.parse(path.read_text(encoding="utf-8"))
    functions = [node for node in parsed.body if isinstance(node, ast.FunctionDef)
                 and node.name in ("_count", "signal")]
    assert {f.name for f in functions} == {"_count", "signal"}
    scope = dict(Optional=Optional, math=math, datetime=datetime, timedelta=timedelta,
                 Reading=namedtuple("Reading", "direction spot atr minute efficiency"))
    # Execute only these two pure functions, never the application's module imports.
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), scope)
    return scope["signal"]


def review():
    sys.path.insert(0, str(OLD))
    import economics45 as E
    import numpy as np

    original = read(OLD / "delivery45.json")
    economic = {u: read(OLD / f"economics-{u}.json") for u in ("NIFTY", "SENSEX")}
    checked = {}
    for underlying, doc in economic.items():
        checked[underlying] = {}
        for lane in ("common", "full"):
            checked[underlying][lane] = {}
            for arm, values in doc["proxy"][lane].items():
                waterfall = values["waterfall"]
                assert sum(waterfall.values()) == values["summary"]["dates"]
                checked[underlying][lane][arm] = dict(
                    waterfall=waterfall, dates=values["summary"]["dates"],
                    no_observed_thesis_fraction=waterfall.get("NO_OBSERVED_THESIS", 0)/values["summary"]["dates"],
                    net_paise=values["summary"]["net"],
                    net_2026_paise=values["summary"]["net_2026"])

    sig = isolated_signal()
    sampled = {}
    input_hashes = {}
    for underlying, tapes in E.books().items():
        if underlying not in ("NIFTY", "SENSEX"):
            continue
        first = Counter()
        pass_dates = []
        per_date = {}
        for tape in tapes:
            history, diag = [], {}
            digest = hashlib.sha256()
            for array in (tape.x, tape.f, tape.minute):
                digest.update(str(array.shape).encode())
                digest.update(str(array.dtype).encode())
                digest.update(np.ascontiguousarray(array).tobytes())
            for i in range(tape.n):
                stamp = tape.now[i]
                assert stamp.date().isoformat() == tape.day
                assert stamp.second == 0 and stamp.microsecond == 0
                assert stamp.hour*60 + stamp.minute == tape.minute[i]
                history.append(dict(end=tape.now[i].isoformat(), s=tape.x[i].tolist(), f=tape.f[i].tolist()))
                if 780 <= tape.minute[i] < 900:
                    before = sum(diag.get("signal", {}).values())
                    sig(history, diag)
                    assert sum(diag["signal"].values()) == before+1
            counts = diag.get("signal", {})
            first.update(counts)
            if counts.get("passed", 0):
                pass_dates.append(tape.day)
            per_date[tape.day] = counts
            input_hashes[f"{underlying}|{tape.day}"] = digest.hexdigest()
        sampled[underlying] = dict(dates=len(tapes), dates_with_raw_signal=len(pass_dates),
            pass_dates=pass_dates, checks=sum(first.values()), first_failure_or_pass=dict(first),
            per_date=per_date,
            scope="Production pure twelve-bar signal on existing trade-minute inputs; no runtime sampled-bar parity, option chooser, account or order evaluation")

    scheduler = (PROD / "python-engine" / "scheduler_setup.py").read_text(encoding="utf-8")
    source = (PROD / "python-engine" / "expiry_e02.py").read_text(encoding="utf-8")
    assert 'second="*/10"' in scheduler and 'id="expiry_paper_tick"' in scheduler
    assert "elif completed:" in source and "sell=action(position,close_q.bid" in source
    a, units, fee = Decimal("10"), Decimal(65), Decimal(49)
    break_even = a + fee/units
    example = dict(assumptions="Illustrative only: buy at 10 rupees, 65 units, total fees 49 rupees; not an attested tariff",
        premium_rupees=str(a*units), zero_net_exit_bid_rupees=str(break_even),
        net_if_sold_bid_10_10_rupees=str((Decimal("10.10")-a)*units-fee),
        net_if_sold_bid_9_90_rupees=str((Decimal("9.90")-a)*units-fee))
    assert Decimal(example["net_if_sold_bid_10_10_rupees"]) == Decimal("-42.50")
    assert Decimal(example["net_if_sold_bid_9_90_rupees"]) == Decimal("-55.50")
    files = [OLD / "delivery45.json", OLD / "economics-NIFTY.json", OLD / "economics-SENSEX.json",
             OLD / "opportunity-NIFTY.json", OLD / "opportunity-SENSEX.json", OLD / "opportunity-Q.json"]
    return dict(baseline="e43e83d9", evaluated_families=["EN501", "EN502", "EN503", "EN505"],
        all_family_dispositions=len(original["families"]), waterfall=checked,
        production_source_diagnostic=sampled, source_input_hashes=input_hashes,
        production_source_sha256={str(PROD / "python-engine" / p): sha(PROD / "python-engine" / p)
            for p in ("expiry_e02.py", "scheduler_setup.py", "expiry_paper.py", "config.py")},
        predecessor_sha256={p.relative_to(ROOT).as_posix(): sha(p) for p in files},
        illustrative_cost=example,
        clock_scope="10-second scheduled collection; normal E032 management after completed-minute bar; no measured broker latency",
        new_strategies_scored=0)


if __name__ == "__main__":
    data = review()
    target = HERE / "review46.json"
    text = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if target.exists():
        assert read(target) == json.loads(text), "Keep old evidence; version a correction"
    else:
        target.write_text(text, encoding="utf-8", newline="\n")
    print({u: dict(dates=d["dates"], raw_signal_dates=d["dates_with_raw_signal"],
                  first_failures=d["first_failure_or_pass"]) for u,d in data["production_source_diagnostic"].items()})

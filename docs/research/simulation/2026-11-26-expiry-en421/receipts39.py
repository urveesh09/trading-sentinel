"""Create concise, individual family receipts from frozen ledger and model indexes."""
from collections import Counter
import sys

import run39 as Run
from action39 import HERE, R, families


RESULT = HERE / "family-results"


def bound_path(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


def raw_record(entry):
    file = bound_path(HERE / "_local" / entry.get("archive_set", "ledgers-v2") / entry["file"])
    assert R.sha(file) == entry["sha256"], file.name
    return R.read(file)


def orders(day):
    return [(o["side"], o["decision_i"], o["i"], o["contract"], o["lots"], o["price"], o["fees"])
            for o in day["orders"]]


def entries(day):
    return {(o["decision_i"], o["contract"], o["lots"]) for o in day["orders"] if o["side"] == "BUY"}


def compare(variant, baseline):
    one = {r["day"]: r for r in variant}
    two = {r["day"]: r for r in baseline}
    assert set(one) == set(two)
    diff = Counter()
    for date, x in one.items():
        y = two[date]
        difference = x["net"] - y["net"]
        diff["net_delta"] += difference
        diff["same_actual_order_list"] += orders(x) == orders(y)
        diff["changed_order_dates"] += orders(x) != orders(y)
        diff["positive_dates_added"] += x["net"] > 0 >= y["net"]
        diff["negative_dates_added"] += x["net"] < 0 <= y["net"]
        diff["positive_dates_removed"] += y["net"] > 0 >= x["net"]
        diff["negative_dates_removed"] += y["net"] < 0 <= x["net"]
        diff["funded_campaign_delta"] += x["campaigns"] - y["campaigns"]
        diff["fees_delta"] += x["expenses"] - y["expenses"]
        diff["risk_release_different_dates"] += x["risk_peak"] != y["risk_peak"]
        diff["common_entry_positions"] += len(entries(x) & entries(y))
    return dict(diff)


def effective_index(parent):
    raw = R.read(HERE / f"{parent}-index.json")
    correct = R.read(HERE / "explicit-exit-index.json")
    if parent == "structural":
        raw.update({k: dict(v, archive_set="structural-clock")
                    for k, v in R.read(HERE / "structural-clock-index.json").items()})
    raw.update({k: dict(v, archive_set="explicit-exits") for k, v in correct.items() if k in raw})
    return raw


def first_family(family):
    index = R.read(HERE / "first-index.json") if family == "EN421" else effective_index("first")
    active = R.read(HERE / "first-preflight-v2.json")
    records = {k: v for k, v in index.items()
               if k.split("|")[1].startswith(family) or (family == "EN422" and "CONTROL_422" in k)}
    control_views = {}
    for u in ("NIFTY", "SENSEX"):
        for source in ("B", "ACTIVE"):
            names = [k for k in records if k.split("|")[0] == u and k.split("|")[-1] == source]
            for k in names:
                case = k.split("|")[1]
                if family == "EN421":
                    which = (int(case.split(":")[-1]) - 1) % 2 + 1
                    b = f"{u}|EN421:{which:04}|{source}"
                else:
                    b = f"{u}|EN422:0001|{source}"
                if k == b:
                    continue
                actual, baseline = raw_record(records[k]), raw_record(records[b])
                arms = ("PRIMARY|ordinary", "PRIMARY|adverse", "FLOOR20000|ordinary", "FLOOR20000|adverse")
                control_views[k] = dict(matched_base=b, comparisons={
                    arm: compare(actual[arm]["rows"], baseline[arm]["rows"]) for arm in arms})
    status = "REPLAYED"
    return dict(status=status, evidence="MINUTE_BAR_LIFECYCLE", exposures="EXPOSED_DATES",
                matching=control_views, ancestor_B=active["B_parity"],
                metrics=records, preflight_file="first-preflight-v2.json")


def structural_family(family):
    index = effective_index("structural")
    flags = R.read(HERE / "structural-preflight.json")
    flags.update(R.read(HERE / "structural-clock-preflight.json"))
    matched = {k: v for k, v in index.items() if k.split("|")[1].startswith(family)}
    accepted = [k for k, v in matched.items() if v["status"] == "REPLAYED"]
    return dict(status="PARTIAL_COVERAGE" if len(accepted) < len(matched) else "REPLAYED",
                evidence="MINUTE_BAR_LIFECYCLE", exposures="EXPOSED_DATES",
                metrics=matched, preflight={k: flags[k]["counts"] for k in matched},
                ordered_data="structural-preflight.json")


def forecast_family(family):
    index = R.read(HERE / "forecast-index.json")
    rows = {k: v for k, v in index.items() if k.split("|")[1].startswith(family)}
    passed = [k for k, v in rows.items() if v["status"] == "ECONOMIC_GATE_PASS_REQUIRES_WALLET"]
    supported = [k for k, v in rows.items() if v["supported_dates"]]
    if passed:
        wallet = R.read(HERE / "explicit-exit-wallet-index.json")
        return dict(status="LIMITED_WALLET_REPLAY", evidence="ACTION_DIAGNOSTICS_AND_BAR_REPLAY",
                    gated_cases=passed, results=rows, wallet=wallet)
    got = "ACTION_DIAGNOSTIC_FAIL" if supported else "BLOCKED_SUPPORT"
    return dict(status=got, evidence="ACTION_DIAGNOSTICS", gated_cases=passed, results=rows)


def save(id, data, version=1):
    name = f"{id}.json" if version == 1 else f"{id}-v{version}.json"
    path = RESULT / name
    if path.exists():
        raise FileExistsError(path)
    definition = families()[int(id[2:])]
    RESULT.mkdir(exist_ok=True)
    R.atomic(path, dict(family=id, name=definition["name"], cells=definition["cells"], **data))
    print(id, data["status"], flush=True)


if __name__ == "__main__":
    for argument in sys.argv[1:]:
        n = int(argument[2:])
        data = first_family(argument) if n in (421, 422) else structural_family(argument) if 424 <= n <= 427 else forecast_family(argument)
        save(argument, data)

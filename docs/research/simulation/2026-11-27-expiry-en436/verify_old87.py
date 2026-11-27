"""Reproduce the original EN87 control without editing its research package."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("2026-11-18-expiry-en86")
sys.path.insert(0, str(OLD))
import lab8
import score8
import signals8
import data8

key = "EN87|NIFTY"
freeze, books = score8.verify_freeze()
results = json.loads((OLD/"results8.json").read_text())
anatomy = json.loads((OLD/"anatomy8.json").read_text())
book = books["NIFTY"]
signals8.prepare(book)
runs = {}
for arm in ("ordinary", "adverse"):
    days = lab8.run_fixed(book, lab8.ARMS["EN87"], arm, True)
    metrics = score8.metrics(days)
    for name, value in metrics.items():
        assert value == results["arms"][key][arm][name], (arm, name, value, results["arms"][key][arm][name])
    if arm == "ordinary":
        fields = ("day", "net", "fees", "trades", "marked_worst", "minutes_in")
        for day, expect in zip(days, anatomy["days"][key], strict=True):
            assert all(day[name] == expect[name] for name in fields), day["day"]
    for day in days:
        day["und"] = "NIFTY"
    wallet = lab8.wallet(book, lab8.ARMS["EN87"], arm)
    expected = results["arms"][key]["wallet|"+arm]
    for field, value in wallet.items():
        if field != "days":
            assert value == expected[field], (arm, field)
    for day, old in zip(wallet["days"], expected["days"], strict=True):
        assert all(day[k] == value for k, value in old.items()), (arm, day["day"])
    runs[arm] = dict(metrics=metrics, wallet_days=len(wallet["days"]), wallet_net=wallet["P"])

report = dict(status="FROZEN_ORIGINAL_EN87_REPRODUCED", days=len(book), results=runs,
              ordinary_day_record_fields=("day", "net", "fees", "trades", "marked_worst", "minutes_in"),
              frozen_source_files=len(freeze["files"]), result_sha256=data8.sha(OLD/"results8.json"),
              population="Original EN87 archived history and OTM reference; distinct from new ITM event-clock joins.")
path = HERE/"old-en87-parity.json"
with path.open("x", encoding="utf-8", newline="\n") as handle:
    json.dump(report, handle, indent=2)
    handle.write("\n")
print("Original EN87 comparator matched", len(book), "dates and both archive fill summaries", flush=True)

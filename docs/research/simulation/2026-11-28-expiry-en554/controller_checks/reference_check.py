"""Same raw-depth check on the earlier study's EN527 ledgers (reference and controls)."""
import json, runpy, sys, io, contextlib
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()) as out:
    ns = runpy.run_path(str(Path(__file__).with_name("independent_money_check.py")))
check, results, STUDY, ROOT = ns["check"], ns["results"], ns["STUDY"], ns["ROOT"]
print(out.getvalue().split("recomputed net")[0].strip())
peaks = [rec["risk_peak"] for p in STUDY.glob("*-Q.json") for rec in json.loads(p.read_text(encoding="utf-8"))["records"].values() if "risk_peak" in rec]
print(f"recorded peak risk incl. pending orders: max Rs {max(peaks)/100:,.2f}; runs above Rs 10,000: {sum(v > 1_000_000 for v in peaks)}")
path = sorted(ROOT.glob("*/EN527-Q.json"))
print("reference ledger:", [str(p.relative_to(ROOT)) for p in path])
data = json.loads(path[-1].read_text(encoding="utf-8"))
data = data.get("records", data)
books = orders = 0
problems, nets = [], {}
for key, rec in data.items():
    if not (isinstance(rec, dict) and "orders" in rec):
        continue
    arm, size, arrival, fee = key.split("|")
    row = check(f"{arm}|{size}|{arrival}|{'base' if fee == 'base' else 'adaptive5'}", rec)
    books += 1; orders += row["orders"]
    problems += [f"{key}: {m}" for m in row["bad"]]
    if fee == "base":
        nets[(arm, size, arrival)] = row["net"] / 100
print(f"reference/control books {books}, orders {orders}, problems {len(problems)}", problems[:5])
for arm in sorted({k[0] for k in nets}):
    print(f"{arm:18}", "   ".join(f"{size:4} {nets.get((arm, size, 'ordinary'), float('nan')):>10,.2f} / {nets.get((arm, size, 'adverse'), float('nan')):>10,.2f}" for size in ("one", "full")))

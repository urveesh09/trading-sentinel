"""Did any fill pass over an earlier raw quote it could have traded on after the order arrived?"""
import json, runpy, io, contextlib
from collections import Counter
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):
    ns = runpy.run_path(str(Path(__file__).with_name("independent_money_check.py")))
book, STUDY, ROOT, MIDNIGHT, LOT, np = ns["book"], ns["STUDY"], ns["ROOT"], ns["MIDNIGHT"], ns["LOT"], ns["np"]
ledgers = [(p.name, json.loads(p.read_text(encoding="utf-8"))["records"]) for p in sorted(STUDY.glob("*-Q.json"))]
old = json.loads((ROOT / "2026-11-28-expiry-en553/EN527-Q.json").read_text(encoding="utf-8"))
ledgers.append(("EN527-Q.json", old.get("records", old)))
seen, hits = Counter(), []
for name, records in ledgers:
    for key, rec in records.items():
        if not (isinstance(rec, dict) and "orders" in rec):
            continue
        limits = {round(t["arrival"], 6): t["limit"] for t in rec["trace"] if t.get("limit")}
        used = Counter()
        for o in rec["orders"]:
            raw = book(o["token"])
            clock = raw["recv"] / 1e9 - MIDNIGHT
            first = int(np.searchsorted(clock, o["arrival"] - 1e-9))
            buy = o["side"] == "BUY"
            limit = limits.get(round(o["arrival"], 6)) if buy else None
            if buy and limit is None:
                seen["buy_without_limit"] += 1
            seen[o["side"]] += 1
            for i in range(first, o["packet"]):
                bp, bq, ap, aq = (raw[k][i] for k in ("bp", "bq", "ap", "aq"))
                two_sided = bp[0] == bp[0] and ap[0] == ap[0] and 0 < bp[0] <= ap[0]
                if not two_sided:
                    continue
                if buy:
                    size = sum(int(q) for p, q in zip(ap, aq) if p == p and q > 0 and (limit is None or round(float(p) * 100) <= limit))
                else:
                    size = sum(int(q) for p, q in zip(bp, bq) if p == p and q > 0 and p > 0)
                if size >= LOT:
                    hits.append((name, key, o["side"], o["token"], i, o["packet"], round(o["recv"] - clock[i], 3), size, o.get("reason")))
                    break
print("orders tested:", dict(seen))
print("fills that passed over an earlier two-sided quote with at least one lot:", len(hits))
by = Counter((h[2], h[0]) for h in hits)
print(dict(by))
for h in hits[:6]:
    print("  ", h)

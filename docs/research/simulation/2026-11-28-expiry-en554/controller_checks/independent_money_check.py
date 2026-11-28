"""Independent check of the committed whole-book ledgers against raw received depth.

Imports no study module. Reads only the committed *-Q.json ledgers and the raw npz.
Money is integer paise.
"""
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.append(r"C:/Users/Urveesh/Desktop/trading-sentinel/python-engine/winvenv/Lib/site-packages")
import numpy as np

ROOT = Path(r"C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation")
STUDY = ROOT / "2026-11-28-expiry-en554"
RAW = np.load(ROOT / "2026-11-18-expiry-en41/_local/tr01-2026-11-17-4e0f6ab1d2-5333e398.npz", allow_pickle=False)
MIDNIGHT = datetime(2026, 11, 17, tzinfo=timezone(timedelta(hours=5, minutes=30))).timestamp()
LOT, CAP, OPENING = 65, 1_000_000, 3_000_000
RESERVE = {"base": 2360, "pure5": 2860, "adaptive5": 2860}  # sell-fee reserve per lot, +Rs5 in stress arms
DELAY = {"ordinary": 0.25, "adverse": 3.0}
cache = {}


def book(token):
    if token not in cache:
        cache[token] = {k: RAW[f"{token}_{k}"] for k in ("recv", "bp", "bq", "ap", "aq")}
    return cache[token]


def check(key, rec):
    arm, size, arrival, fee = key.split("|")
    bad = []
    cash, losses, open_buy, used_depth, peak = OPENING, 0, None, set(), 0
    for n, o in enumerate(rec["orders"]):
        raw = book(o["token"])
        i = o["packet"]
        raw_recv = int(raw["recv"][i]) / 1e9 - MIDNIGHT
        if abs(raw_recv - o["recv"]) > 1e-4:
            bad.append(f"order{n}: packet time differs by {raw_recv - o['recv']:.6f}s")
        side = o["side"]
        prices, sizes = (raw["ap"][i], raw["aq"][i]) if side == "BUY" else (raw["bp"][i], raw["bq"][i])
        quoted = [(int(round(float(p) * 100)), int(q)) for p, q in zip(prices, sizes) if p == p and q > 0 and p > 0]
        quoted.sort(reverse=side == "SELL")
        fills = [(int(p), int(q)) for p, q in o["levels"]]
        # fills must be the best quoted levels, in order, within displayed size
        if len(fills) > len(quoted):
            bad.append(f"order{n}: more fill levels than quoted")
        for depth, ((fp, fq), (qp, qq)) in enumerate(zip(fills, quoted)):
            if fp != qp or fq > qq:
                bad.append(f"order{n}: fill {fp}x{fq} not in raw level {qp}x{qq}")
            if depth < len(fills) - 1 and fq < (qq // LOT) * LOT:
                bad.append(f"order{n}: skipped better-priced size at level {depth}")
        units = sum(q for _, q in fills)
        premium = sum(p * q for p, q in fills)
        if units != o["units"] or premium != o["premium"] or units % LOT or any(p % 5 for p, _ in fills):
            bad.append(f"order{n}: units/premium/lot/tick mismatch")
        if o["arrival"] < o["decision"] or o["recv"] < o["arrival"] - 1e-9:
            bad.append(f"order{n}: fill before decision/arrival")
        if abs((o["arrival"] - o["decision"]) - DELAY[arrival]) > 1e-6:
            bad.append(f"order{n}: arrival delay {o['arrival'] - o['decision']:.6f}")
        for fp, _ in fills:
            mark = (o["token"], i, side, fp)
            if mark in used_depth:
                bad.append(f"order{n}: reused displayed depth")
            used_depth.add(mark)
        if side == "BUY":
            if open_buy is not None:
                bad.append(f"order{n}: second position while one is open")
            if o["recv"] - o["arrival"] > 2.0 + 1e-6:
                bad.append(f"order{n}: buy filled after 2s TTL")
            exposure = losses + premium + o["fees"] + RESERVE[fee] * (units // LOT)
            peak = max(peak, exposure)
            if exposure != o["risk"]:
                bad.append(f"order{n}: my exposure {exposure} != ledger risk {o['risk']}")
            if exposure > CAP:
                bad.append(f"order{n}: exposure {exposure} above cap")
            cash -= premium + o["fees"]
            open_buy = (o["token"], units, premium + o["fees"])
        else:
            if open_buy is None or open_buy[0] != o["token"] or units > open_buy[1]:
                bad.append(f"order{n}: sale without matching position")
            if o["recv"] > 15 * 3600 + 14 * 60:
                bad.append(f"order{n}: sale after 15:14")
            cash += premium - o["fees"]
            if open_buy is not None:
                held_token, held_units, cost = open_buy
                part = cost * units // held_units
                losses += max(0, part - (premium - o["fees"]))
                open_buy = (held_token, held_units - units, cost - part) if units < held_units else None
        if cash < 0 or cash != o["cash"]:
            bad.append(f"order{n}: cash {cash} != ledger {o['cash']}")
    net = cash - OPENING
    if open_buy is not None or rec["open_lots"]:
        bad.append("position left open")
    if cash != rec["cash"] or net != rec["realized_net"]:
        bad.append(f"final cash/net {cash}/{net} != {rec['cash']}/{rec['realized_net']}")
    if abs(rec["retained_cash"] - (cash - max(net, 0) // 2)) > 1:
        bad.append("profit sweep mismatch")
    if len(rec["trace"]) > 6:
        bad.append(f"{len(rec['trace'])} admitted intents, cap 6")
    buys = sum(o["side"] == "BUY" for o in rec["orders"])
    lots = max((o["units"] // LOT for o in rec["orders"]), default=0)
    return dict(bad=bad, net=net, orders=len(rec["orders"]), buys=buys, peak=peak, max_lots=lots,
                fees=sum(o["fees"] for o in rec["orders"]))


results, skipped, problems, totals = {}, [], [], Counter()
for path in sorted(STUDY.glob("*-Q.json")):
    data = json.loads(path.read_text(encoding="utf-8"))
    for key, rec in data["records"].items():
        if not isinstance(rec, dict) or "orders" not in rec:
            skipped.append((path.name, key, sorted(rec)[:6] if isinstance(rec, dict) else type(rec).__name__))
            continue
        row = check(key, rec)
        results[(path.name.split("-Q")[0], key)] = row
        totals["books"] += 1
        totals["orders"] += row["orders"]
        problems += [f"{path.name} {key}: {m}" for m in row["bad"]]

print("books checked:", totals["books"], "| orders matched against raw depth:", totals["orders"])
print("records stored only as pointers (not checked here):", len(skipped), skipped[:2])
print("problems:", len(problems))
for line in problems[:25]:
    print("  ", line)
if results:
    print("max buy exposure Rs", max(r["peak"] for r in results.values()) / 100, "| largest purchase lots", max(r["max_lots"] for r in results.values()))

print("\nrecomputed net, base fee, rupees  (0.25s / 3s)   buys")
table = defaultdict(dict)
for (family, key), row in results.items():
    arm, size, arrival, fee = key.split("|")
    if fee == "base" and not arm.startswith(("EN562-1s", "EN562-10s")):
        table[arm][(size, arrival)] = row
for arm in sorted(table):
    cells = []
    for size in ("one", "full"):
        pair = [table[arm].get((size, a)) for a in ("ordinary", "adverse")]
        cells.append(f"{size:4} " + " / ".join("--" if r is None else f"{r['net'] / 100:>10,.2f}" for r in pair)
                     + " [" + "/".join("-" if r is None else str(r["buys"]) for r in pair) + "]")
    print(f"{arm:16} " + "   ".join(cells))

print("\nEN562 cadence arms, base fee: median / worst across phases")
for group in ("EN562-1s", "EN562-10s"):
    for size in ("one", "full"):
        cells = []
        for arrival in ("ordinary", "adverse"):
            vals = sorted(r["net"] for (f, k), r in results.items()
                          if k.startswith(group + "-") and k.endswith(f"|{size}|{arrival}|base"))
            if vals:
                mid = (vals[(len(vals) - 1) // 2] + vals[len(vals) // 2]) / 2
                cells.append(f"{mid / 100:,.2f} / {vals[0] / 100:,.2f} (n={len(vals)})")
        print(f"{group:10} {size:4} ", "  ;  ".join(cells))

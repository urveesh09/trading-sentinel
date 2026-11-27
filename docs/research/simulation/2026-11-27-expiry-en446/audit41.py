"""Reconcile independent order prices, cash, exits, chronology, and archive restoration."""
from collections import Counter
import gzip
import hashlib
import json
import math
from zipfile import ZipFile, ZIP_STORED

from common41 import HERE, LOCAL, OUT, R, committed_hashes, sha, tapes
from action41 import C
import audit40 as Old
from test_capital39 import oracle

INDEXES = ("repair", "deterministic", "learn", "learn-stress", "session", "wait",
           "held", "policy", "integration-follow")
ARM_NAMES = set(C.ARMS)


def all_records():
    def visit(obj):
        if isinstance(obj, dict):
            if "file" in obj and "sha256" in obj:
                yield obj["file"], obj["sha256"]
            for value in obj.values():
                yield from visit(value)
        elif isinstance(obj, list):
            for v in obj:
                yield from visit(v)
    records = {}
    for i in INDEXES:
        index = R.read(HERE / (i+"-index.json"))
        for name, value in visit(index):
            old = records.setdefault(name, value)
            assert old == value
    assert set(records) == {p.name for p in OUT.glob("*.json.gz") if not p.name.startswith("components-")}
    return records


def arm_at(keys):
    for value in reversed(keys):
        if isinstance(value, str) and value.split("|")[-1] in ARM_NAMES:
            return value.split("|")[-1]
    if len(keys) == 4 and keys[0] == "calibration_books" and keys[-1] in ("candidate", "fixed"):
        return ("ordinary", "adverse")[keys[-2]]
    if keys[-1] in (0, 1):
        return ("ordinary", "adverse")[keys[-1]]
    raise AssertionError(tuple(keys))


def walks(x, keys=()):
    if isinstance(x, dict):
        for n in ("days", "rows"):
            if isinstance(x.get(n), list) and x[n] and isinstance(x[n][0], dict) and "journal" in x[n][0]:
                yield keys, x[n], x["metrics"]
                return
        for v, c in x.items():
            yield from walks(c, (*keys, v))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from walks(v, (*keys, i))


def close_predicate(t, a, entry, k, debit, spec):
    minute = int(t.minute[k])
    flat = a.get("flat", 914)
    if minute >= flat:
        return "FLAT"
    side = a["side"]
    danger = t.x[k, 2 if side == 1 else 1]
    stop = a["stop"] if a["stop"] is not None else t.x[entry, 0]-side*a["atr"]
    assert a["policy"] in ("INDEX_NOISE", "EPISODE_DAMAGE")
    if side*(danger-stop) <= 0:
        return "LOSS"
    raw = float(t.q[k, a["j"], 3])
    if a.get("take_profit", True) and math.isfinite(raw) and raw > 0:
        bid = Old.tick(raw-Old.half(raw), False)
        gross, fee = Old.cost(spec, bid, False)
        if gross-fee-debit >= a["multiple"]*a["cost"]:
            return "TARGET"
    if minute-int(t.minute[entry])+1 >= a["horizon"]:
        return "TIME"
    return None


def exit_check(t, a, b, sale, arm):
    spec = C.R.L4.spec_of(t)
    debit = b["gross"]+b["fee"]
    mandatory = next(((k, reason) for k in range(b["bar"], t.n)
                      if (reason := close_predicate(t, a, b["bar"], k, debit, spec))), None)
    k = sale["decision"]
    if sale["reason"] in ("MODEL_EXIT", "ORACLE_EARLY_EXIT"):
        assert mandatory is None or k < mandatory[0]
    else:
        assert mandatory == (k, sale["reason"]), (t.day, mandatory, sale, a)
    delay = int(arm == "sale_delay")
    flat = a.get("flat", 914)
    j = a["j"]

    def first_px(start):
        for x in range(start+1, t.n):
            if t.minute[x]-1 > flat:
                break
            if t.minute[x]-1 >= t.minute[start]+delay:
                px = Old.price(t, x, j, False, arm, start)
                if px is not None:
                    return x, px
        return None
    assert first_px(k) == (sale["bar"], sale["price"]), (t.day, sale, a)
    if a.get("exit_mode") == "LEGAL_EXIT":
        cap = mandatory[0] if mandatory else t.n-1
        alternatives = [z[1] for i in range(b["bar"], cap+1) if (z := first_px(i)) is not None]
        assert alternatives and sale["price"] == max(alternatives)
    return sale["reason"]


def entry_check(t, a, order, arm):
    start = a["bar"]
    gap = int(arm in ("initial_delay", "all_buy_delay"))
    j = a["j"]
    for k in range(start+1, order["bar"]+1):
        minute = int(t.minute[k])-1
        if minute < a["buy_from"]+gap:
            continue
        if minute > a["buy_through"] or minute >= a.get("flat", 914):
            break
        if a.get("frozen_entry") is not None and k != a["frozen_entry"]:
            continue
        anchor = t.x[k, 0]
        if not math.isfinite(anchor):
            continue
        if a["stop"] is not None and a["side"]*(anchor-a["stop"]) <= 0:
            break
        px = Old.price(t, k, j, True, arm, start)
        if px is not None and px <= a["limit"]:
            assert (k, px) == (order["bar"], order["price"]), (t.day, order, a)
            return
    raise AssertionError(("first executable entry missing", t.day, order, a))


def verify_day(row, t, arm, totals):
    sp = C.R.L4.spec_of(t)
    ledger = row["journal"]
    assert 0 <= row["risk_peak"] <= row["budget"] <= 1_000_000
    if ledger["journal"]:
        independent = oracle(ledger["config"], ledger["journal"])
        assert independent[0] == row["cash"] and independent[2] <= row["budget"]
    else:
        assert not row["orders"] and row["cash"] == row["opening"]
    maps = {d[0]: d[3] for d in row.get("decisions", []) if d[2] == "BUY_INTENT"}
    live, trades = Counter(), {}
    cash = row["opening"]
    counted_fees = 0
    for o in row["orders"]:
        old = "side" in o
        buy = o["side" if old else "kind"] == "BUY"
        qty = o["lots"] if old else 1
        key = o["pid" if old else "key"]
        bar, decision = (o["i"], o["decision_i"]) if old else (o["bar"], o["decision"])
        assert 0 <= decision < bar < t.n
        gross, charge = Old.cost(sp, o["price"], buy, qty)
        assert (gross, charge) == (o["premium"], o["fees"]) if old else (gross, charge) == (o["gross"], o["fee"])
        counted_fees += charge
        cash += (-gross if buy else gross)-charge
        assert cash == o["cash"], (t.day, arm, o)
        live[key] += qty if buy else -qty
        assert live[key] >= 0
        if old:
            totals["legacy_fee_cash_orders"] += 1
            continue
        a = maps[key]
        assert t.symbols[a["j"]] == a["symbol"]
        if buy:
            entry_check(t, a, o, arm)
            trades[key] = o
            if a["source"] != "ACTIVE_INFORMATION_WAIT":
                p = float(t.q[decision, a["j"], 3])
                ask, bid = Old.tick(p+Old.half(p), True), Old.tick(p-Old.half(p), False)
                ga, ca = Old.cost(sp, ask, True)
                gb, cb = Old.cost(sp, bid, False)
                assert Old.tick(ask*1.01, False) == a["limit"] and ga-gb+ca+cb == a["cost"]
        else:
            checked = exit_check(t, a, trades[key], o, arm)
            totals["exit_rule_"+checked] += 1
        totals["minute_prices_cash_fees_orders"] += 1
    assert sum(v > 0 for v in live.values()) == row["unresolved"]
    assert cash == row["cash"] == row["opening"] + row["net"]
    assert counted_fees == row["expenses"]
    totals["day_cash_checks"] += 1


def verify_timeline(obj, total):
    if not isinstance(obj, dict):
        return
    windows = obj.get("windows", [])
    for w in windows:
        if "arms" in w:
            for arm in w["arms"]:
                f, c, t = arm["fit_dates"], arm["cal_dates"], arm["test_dates"]
                assert not f or max(f) < min(c)
                assert max(c) < min(t)
                total["chronological_windows"] += 1
        else:
            f = w["joined_fit_dates"] if "joined_fit_dates" in w else w.get("fit_dates", w.get("fit", []))
            c = w.get("calibration_dates", w.get("cal"))
            t = w.get("test_dates", w.get("test"))
            assert not f or max(f) < min(c)
            assert max(c) < min(t)
            for vintage in w.get("earlier_oof", []):
                for p in vintage.get("oof_vintages", vintage.get("vintages", [])):
                    assert p["last_fit"] < min(p["predicted_dates"])
            total["chronological_windows"] += 1


def main():
    summary = HERE / "verification.json"
    assert not summary.exists()
    archive = LOCAL / "round41-evidence.zip"
    assert not archive.exists()
    for path in HERE.glob("*-freeze.json"):
        f = R.read(path)
        committed_hashes(f["files"])
    timeline = tapes()
    from common41 import git
    names = {}
    for i in INDEXES:
        index = R.read(HERE / (i+"-index.json"))
        if i in ("deterministic", "integration-follow"):
            index = index["rows"]
        names.update({v["file"]: k.split("|")[0] for k, v in index.items()})
    members = all_records()
    verified = Counter()
    for number, (name, expected) in enumerate(sorted(members.items()), 1):
        path = OUT / name
        assert sha(path) == expected, name
        rowset = R.read(path)
        try:
            verify_timeline(rowset, verified)
            u = names[name]
            for keys, book, metrics in walks(rowset):
                arm = arm_at(keys)
                assert sum(row["net"] for row in book) == metrics["net"]
                assert len(book) == len({r["day"] for r in book})
                for r in book:
                    t = timeline[u, r["day"]]
                    verify_day(r, t, arm, verified)
                verified["sequential_path_totals"] += 1
        except (AssertionError, KeyError, TypeError) as error:
            raise AssertionError((name, u, keys, error)) from error
        if number % 20 == 0:
            print(number, "sealed ledgers checked", flush=True)
    with ZipFile(archive, "x", ZIP_STORED) as handle:
        used = set()
        for name, digest in sorted(members.items()):
            if digest not in used:
                handle.write(OUT / name, digest+".json.gz")
                used.add(digest)
    with ZipFile(archive) as handle:
        assert handle.testzip() is None
        for member in handle.namelist():
            raw = handle.read(member)
            assert hashlib.sha256(raw).hexdigest() == member.split(".")[0]
            json.loads(gzip.decompress(raw))
    R.atomic(summary, dict(checks=verified, files=members, archive=archive.name, bytes=archive.stat().st_size,
                           unique_members=len(used), sha256=sha(archive),
                           verified_at_code=git("rev-parse", "HEAD").decode().strip(),
                           scope="Financial, exit trigger and chronology reconstruction; the model and signal domains have separate verification scope."))
    print(verified, flush=True)


if __name__ == "__main__":
    main()

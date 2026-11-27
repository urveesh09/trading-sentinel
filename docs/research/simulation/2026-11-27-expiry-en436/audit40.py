"""Independently reconcile archived cash, order geometry, selected exits and fits."""
from collections import Counter
from hashlib import sha256
import gzip
import json
import math
from zipfile import ZIP_STORED, ZipFile

import numpy as np

import core40 as C
import entry40 as Entry
import forecast40 as F
from core40 import A, HERE, R
from test_capital39 import oracle

LOCAL = HERE/"_local"
VERIFICATION = HERE/"verification.json"
BUNDLES = ("entry-index.json", "forecast-index.json", "adaptive-index.json",
           "information-index.json", "recovery-index.json", "roll-and-wallet-index.json",
           "integration-index.json")
ALIASES = {"add_delay": "adverse", "all_buy_delay": "initial_delay"}


def half(raw):
    return .025 if raw < 10 else .05 if raw < 50 else .1 if raw < 100 else .525


def tick(raw, positive):
    f = math.ceil if positive else math.floor
    return round(f(round(raw/.05, 6))*.05, 2)


def cost(sp, price, buy, lots=1):
    premium = round(price*sp.lot*lots*100)
    fee = round(round(sp.order+price*sp.lot*lots*(sp.buy_rate if buy else sp.sell_rate), 2)*100)
    return premium, fee


def price(t, k, j, is_buy, arm, decision, prior_volume=True):
    lag, spread, share = (1, 2, .05) if arm == "thin" else (1, 2, .20)
    del lag
    if arm == "extra_spread":
        spread = 4
    if not is_buy and (arm == "writeoff" or (arm == "missing_exit" and k == decision+1)):
        return None
    v = t.q[k-1 if prior_volume else k, j, 4]
    raw = float(t.q[k, j, 0])
    if not math.isfinite(v) or not math.isfinite(raw) or raw <= 0 or int(v*share) < R.L4.spec_of(t).lot:
        return None
    if prior_volume and t.minute[k]-t.minute[k-1] != 1:
        return None
    slip = half(raw)
    if arm != "ordinary":
        slip = spread*slip+max(.05, .01*raw)
    target = tick(raw+slip if is_buy else raw-slip, is_buy)
    return target if target > 0 else None


def check_exit(t, a, buy, sell, arm):
    j, side, entry = a["j"], a["side"], buy["bar"]
    deadline = 914
    sp = R.L4.spec_of(t)
    paise, fee = cost(sp, buy["price"], True)
    anchor = t.x[entry, 0]
    risk = paise+fee+round(sp.order*100)
    chosen = None
    for k in range(entry, t.n):
        mark = float(t.q[k, j, 3])
        if math.isfinite(mark) and mark > 0:
            gross, fees = cost(sp, tick(mark-half(mark), False), False)
            gain = gross-fees-paise-fee
        else:
            gain = None
        spot = t.close[k]
        age = int(t.minute[k]-t.minute[entry]+1)
        pol = a["policy"]
        adverse = t.x[k, 2 if side == 1 else 1]
        if t.minute[k] >= deadline:
            chosen = k, "FLAT"
        elif pol == "NET_PREMIUM":
            low = float(t.q[k, j, 2])
            if math.isfinite(low) and tick(low-half(low), False) <= .65*buy["price"]:
                chosen = k, "LOSS"
            elif gain is not None and 2*gain >= risk:
                chosen = k, "TARGET"
        elif pol == "INDEX_BARRIER":
            if side*(spot-anchor) <= -a["atr"]:
                chosen = k, "LOSS"
            elif side*(spot-anchor) >= 2*a["atr"]:
                chosen = k, "TARGET"
        else:
            stop = a["stop"] if a["stop"] is not None else anchor-side*a["atr"]
            if side*(adverse-stop) <= 0:
                chosen = k, "LOSS"
            elif gain is not None and gain >= a["cost"]*a["multiple"]:
                chosen = k, "TARGET"
        if chosen is not None:
            break
        if age >= a["horizon"]:
            chosen = k, "TIME"
            break
    assert chosen == (sell["decision"], sell["reason"]), (chosen, sell)
    sell_delay = 1 if arm == "sale_delay" else 0
    paths = [k for k in range(sell["decision"]+1, t.n)
             if t.minute[sell["decision"]]+sell_delay <= t.minute[k]-1 <= deadline and
             price(t, k, j, False, arm, sell["decision"]) is not None]
    assert paths and min(paths) == sell["bar"], (t.day, sell, arm)


def verify_day(t, row, arm, scope, totals):
    sp = R.L4.spec_of(t)
    actual = row["journal"]
    if actual["journal"]:
        checked = oracle(actual["config"], actual["journal"])
        assert checked[0] == row["cash"] and checked[2] <= row["budget"]
    else:
        assert row["cash"] == row["opening"] and not row["orders"]
    mapping = {d[0]: d[3] for d in row.get("decisions", ()) if d[2] == "BUY_INTENT"}
    cash = row["opening"]
    pending = Counter()
    saved = {}
    for order in row["orders"]:
        old = "side" in order
        buy = order["side" if old else "kind"] == "BUY"
        key = order["pid" if old else "key"]
        k, d = (order["i"], order["decision_i"]) if old else (order["bar"], order["decision"])
        n = order["lots"] if old else 1
        a = mapping.get(key)
        gross, fees = cost(sp, order["price"], buy, n)
        assert (gross, fees) == (order["premium" if old else "gross"], order["fees" if old else "fee"])
        assert d < k and n > 0
        cash += (-gross if buy else gross)-fees
        pending[key] += n if buy else -n
        assert cash == order["cash"] and pending[key] >= 0
        if old:
            totals["ancestor_orders_fee_cash"] += 1
        elif a["vintage"] == "ROLL_DESTINATION" and a["contract"] == "ORIGINAL_OTM":
            totals["archived_roll_orders_fee_cash"] += 1
        else:
            assert order["price"] == price(t, k, a["j"], buy, arm, d), (scope, t.day, arm, order, a)
            if buy:
                assert a["buy_from"] <= t.minute[k]-1 <= a["buy_through"]
                assert t.symbols[a["j"]] == a["symbol"] and order["price"] <= a["limit"]
                decision_p = float(t.q[d, a["j"], 3])
                ask, bid = tick(decision_p+half(decision_p), True), tick(decision_p-half(decision_p), False)
                ga, fa = cost(sp, ask, True)
                gb, fb = cost(sp, bid, False)
                assert ga-gb+fa+fb == a["cost"] and tick(ask*1.01, False) == a["limit"]
                saved[key] = order
            elif scope == "entry-index.json":
                check_exit(t, a, saved[key], order, arm)
                totals["entry_exit_decisions_checked"] += 1
            totals["research_orders_fee_cash_and_price"] += 1
    assert sum(n > 0 for n in pending.values()) == row["unresolved"]
    assert row["opening"] + row["net"] == row["cash"] == cash
    totals["day_ledger_checks"] += 1


def path_nodes(obj, hierarchy=()):
    if isinstance(obj, dict):
        for key in ("days", "rows"):
            if key in obj and isinstance(obj[key], list) and obj[key] and isinstance(obj[key][0], dict) and "journal" in obj[key][0]:
                yield hierarchy, obj[key]
                return
        for k, value in obj.items():
            if isinstance(value, dict):
                yield from path_nodes(value, (*hierarchy, k))


def check_pair_data(obj, u, tapes, total):
    for rows in obj["results"].values():
        for row in rows:
            t = tapes[u, row["day"]]
            if len(row["actions"]) != 2:
                for arm, one in row["arms"].items():
                    total["single_recovery_action_arms"] += 1
                    if one["filled"] is not None:
                        a = row["actions"][0]
                        assert price(t, one["filled"], a["j"], True, arm, a["bar"]) == one["buy"]
                        if one["sold"] is not None:
                            assert price(t, one["sold"], a["j"], False, arm, one["decision"]) == one["sell"]
                continue
            assert sum(a["reserve"] for a in row["actions"]) <= 1_000_000
            sp = R.L4.spec_of(t)
            for arm, one in row["arms"].items():
                total["pair_recovery_action_arms"] += 1
                cash = 0
                for side, k, j, px, g, fee in one["orders"]:
                    assert price(t, k, j, side == "BUY", arm, one.get("trigger")) == px
                    assert (g, fee) == cost(sp, px, side == "BUY")
                    cash += (-g if side == "BUY" else g)-fee
                    total["pair_orders_checked"] += 1
                assert cash == one["net"]
                if "journal" in one:
                    journal = one["journal"]
                    assert oracle(journal["config"], journal["journal"])[0] == 3_000_000+cash


def check_chronology(obj, total):
    for item in obj.get("folds", obj.get("windows", [])):
        if not isinstance(item, dict):
            continue
        fit = item.get("fit_dates", item.get("fit"))
        cal = item.get("calibration_dates", item.get("calibration"))
        test = item.get("test_dates", item.get("test"))
        if fit and cal and test and isinstance(cal[0], str):
            assert max(fit) < min(cal) and max(cal) < min(test)
            total["chronological_fit_blocks"] += 1


def independent_refits(tapes):
    panel = F.panel()
    case = next(c for c in F.roster() if c["id"] == "EN439:0003")
    index = R.read(F.INDEX)
    counts = 0
    for u in C.books():
        actual = R.read(LOCAL/index[f"{u}|{case['id']}"]["file"])
        fold, fit, cal, tests = next(F.folds(panel, u, case))
        assert fold["supported"]
        x = np.array([r.full_x for r in fit])
        dates = Counter(r.date for r in fit)
        w = np.array([1/dates[r.date] for r in fit])
        center = (x.T@w)/w.sum()
        scale = np.sqrt(((x-center)**2).T@w/w.sum())
        scale[scale < 1e-10] = 1
        raw = (x-center)/scale
        matrix = np.column_stack((np.ones(len(x)), raw))
        penalty = np.column_stack((np.zeros(raw.shape[1]), np.eye(raw.shape[1])))*math.sqrt(.1)
        X = np.vstack((matrix*np.sqrt(w)[:, None], penalty))
        observed = {(d, i, side, contract): p for d, i, side, contract, p, *unused in actual["predictions"]
                    if d in fold["test_dates"]}
        for ai, arm in enumerate(F.ARMS):
            y = np.array([F.outcome(tapes, r, arm).net for r in fit])
            b = np.linalg.lstsq(X, np.concatenate((y*np.sqrt(w), np.zeros(raw.shape[1]))), rcond=None)[0]
            predict = lambda r: b[0]+((np.array(r.full_x)-center)/scale)@b[1:]
            cal_weights = Counter(r.date for r in cal)
            offset = sum((F.outcome(tapes, r, arm).net-predict(r))/cal_weights[r.date] for r in cal)/len(cal_weights)
            for r in tests:
                expected = predict(r)+offset
                actual_p = observed[r.date, r.action.bar, r.action.side, r.action.contract][ai]
                assert abs(expected-actual_p) < 1e-6
                counts += 1
    return counts


def main():
    assert not VERIFICATION.exists()
    books = C.books()
    tapes = {(u, t.day): t for u, book in books.items() for t in book}
    totals = Counter()
    local_hashes = {}
    archive = LOCAL/"round40-evidence.zip"
    assert not archive.exists()
    contents = {}
    for name in BUNDLES:
        index = R.read(HERE/name)
        for key, rec in index.items():
            u = key.split("|", 1)[0] if "|" in key else "NIFTY"
            f = LOCAL/rec["file"]
            known = R.sha(f)
            assert known == rec["sha256"]
            local_hashes[f.name] = known
            contents.setdefault(known, f)
            obj = R.read(f)
            for hierarchy, rows in path_nodes(obj):
                arm = hierarchy[-1].split("|")[-1]
                for row in rows:
                    verify_day(tapes[u, row["day"]], row, arm, name, totals)
                totals["paths"] += 1
            if name == "recovery-index.json":
                check_pair_data(obj, u, tapes, totals)
            check_chronology(obj, totals)
        print(name, dict(totals), flush=True)
    for f in (LOCAL/"forecast-first-attempt").glob("*.json.gz"):
        h = R.sha(f)
        local_hashes["forecast-first-attempt/"+f.name] = h
        contents.setdefault(h, f)
    refit_checks = independent_refits(tapes)
    with ZipFile(archive, "x", compression=ZIP_STORED) as bundle:
        for h, source in sorted(contents.items()):
            bundle.write(source, h+".json.gz")
    with ZipFile(archive) as bundle:
        for h in contents:
            raw = bundle.read(h+".json.gz")
            assert sha256(raw).hexdigest() == h
            json.loads(gzip.decompress(raw))
    R.atomic(VERIFICATION, dict(status="PASS", restored_unique_archive_files=len(contents),
                              local_evidence_files=len(local_hashes), file_hashes=local_hashes,
                              archive_name=archive.name, archive_sha256=R.sha(archive), archive_bytes=archive.stat().st_size,
                              totals=totals, independently_refit_predictions=refit_checks,
                              limits="Selected complete action and price reconstructions; chronological fit receipts and sampled direct ridge refits; no complete independent signal/model reimplementation."))


if __name__ == "__main__":
    main()

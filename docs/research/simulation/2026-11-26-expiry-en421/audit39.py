"""Independent observed-price and mark reconstruction, plus archive restore."""
from collections import Counter, defaultdict
from math import ceil, floor
from pathlib import Path
import hashlib
import json
import shutil
from zipfile import ZipFile, ZIP_STORED

import numpy as np

import action39 as A
import forecast39 as F
import label_panel39 as Panel
import receipts39 as O
import run39 as Run
from action39 import HERE, R


def half(p):
    return .025 if p < 10 else .05 if p < 50 else .1 if p < 100 else .525


def tick(p, buy):
    n = round(p * 20, 6)
    return (ceil(n) if buy else floor(n)) / 20


def price_of(bar, buy, arm, stress):
    raw = float(bar[1 if buy else 2] if arm == "catastrophe" else bar[0])
    width = half(raw) * (1 if arm == "ordinary" else 2)
    if arm == "adverse":
        width += max(.05, raw / 100)
    sign = 1 if buy else -1
    rounded = tick(raw + sign * width, buy)
    return tick(rounded + sign * half(float(bar[0])) * stress, buy) if stress else rounded


def liquidation(sp, active, t, i, kind, cash):
    result = cash
    for j, count in active.values():
        m = float(t.q[i, j, kind])
        if count and np.isfinite(m) and m > 0:
            bid = tick(m - half(m), False)
            amount = bid * count * sp.lot
            result += round(amount * 100) - round(round(sp.order + amount * sp.sell_rate, 2) * 100)
    return result


def lifecycle(row, tape, arm, comparisons):
    Run.verify_day(row, tape, arm)
    sp = R.L4.spec_of(tape)
    model, opts = A.ARMS[arm]
    by_bar = defaultdict(list)
    active = {}
    cash = row["opening"]
    for order in row["orders"]:
        by_bar[order["i"]].append(order)
    for i, low, close in row["marks"]:
        used = Counter()
        for order in by_bar.pop(i, []):
            count, j = order["lots"], order["j"]
            buy = order["side"] == "BUY"
            bar = tape.q[i, j]
            assert np.isfinite(bar).all()
            assert order["price"] == price_of(bar, buy, model, opts.get("spread", 0)), order
            used[j] += count
            assert used[j] * sp.lot <= int(bar[4] * opts.get("participation_override", .2)), order
            pid = order["pid"]
            if buy:
                assert pid not in active
                active[pid] = (j, count)
            else:
                actual_j, held = active[pid]
                assert actual_j == j and held >= count
                active[pid] = (j, held - count)
            cash += (-1 if buy else 1) * order["premium"] - order["fees"]
            comparisons["execution_prices_and_sizes"] += 1
        assert liquidation(sp, active, tape, i, 2, cash) - row["opening"] == low, (tape.day, i, low)
        assert liquidation(sp, active, tape, i, 3, cash) - row["opening"] == close, (tape.day, i, close)
        comparisons["mark_pairs"] += 1
    assert not by_bar and cash == row["cash"], (tape.day, row["cash"], cash)
    comparisons["daily_wallet_records"] += 1


def full_book(book, u, tapes, totals, scoped):
    for key, receipts in book.items():
        mandate, arm = key.split("|")
        pnl = vault = high = dd = 0
        high_liquid = A.OPENING
        unresolved = False
        last = ""
        for row in receipts["rows"]:
            date = row["day"]
            assert last < date
            last = date
            if mandate != "INDEPENDENT":
                opening = A.OPENING + pnl - vault
                high_liquid = max(high_liquid, opening)
                base = A.MANDATES[mandate]
                level = base + max(0, high_liquid - A.OPENING) // 4
                cap = max(0, min(1_000_000, opening // 3, opening - level))
                assert row["opening"] == opening and row["protected"] == level
                assert row["budget"] == (0 if unresolved else cap) and row["vault_before"] == vault
                assert row["carry_block"] == unresolved and row["P_before"] == pnl
                dd = max(dd, high - pnl - min(0, row["marked_worst"]))
                pnl += row["net"]
                high = max(pnl, high)
                vault = max(vault, max(0, pnl) // 2)
                unresolved |= bool(row["unresolved"])
            lifecycle(row, tapes[u][date], arm, totals)
            if scoped:
                assert all(o["side"] == "BUY" or o["reason"] in (
                    "FLAT39", "TIME39", "INDEX_STOP39", "INDEX_TARGET39", "PREMIUM_STOP39", "NET_TARGET39")
                           for o in row["orders"])
        assert Run.summarize(receipts["rows"])["net"] == receipts["metrics"]["net"]
        if mandate != "INDEPENDENT":
            assert receipts["metrics"]["vault"] == vault and receipts["metrics"]["marked_dd"] == dd
            assert receipts["metrics"]["ending_liquid"] == A.OPENING + pnl - vault
        totals["paths"] += 1


def forecast_audit(tapes, counts):
    index = R.read(F.PANEL_PATH)
    for key, receipt in index.items():
        u, date = key.split("|")
        t = tapes[u][date]
        path = Panel.LABELS / receipt["name"]
        assert R.sha(path) == receipt["sha256"]
        z = R.read(path)
        assert len(z["actions"]) == receipt["actions"] and len(z["pairs"]) == receipt["pairs"]
        for group in ("actions", "pairs"):
            for row in z[group]:
                assert t.minute[row["i"]] == row["minute"]
                assert row["variance"] is not None and row["shock"] is not None
                if group == "actions":
                    assert row["action"]["symbol"] == t.symbols[row["j"]]
                    for outputs in row["outcomes"].values():
                        debit = row["action"]["one_lot_reserve_paise"]
                        for ai, out in enumerate(outputs):
                            label, dec, buy, sell, net, _, bp, spx = out
                            arm = ("ordinary", "adverse")[ai]
                            if label == "NONFILL":
                                assert (buy, sell, net) == (None, None, 0)
                            else:
                                assert row["i"] < buy <= row["i"] + 2 and bp == price_of(t.q[buy, row["j"]], True, arm, 0)
                                assert bp <= row["action"]["order_limit"] and net >= -debit
                                if sell is not None:
                                    assert sell > dec >= buy and spx == price_of(t.q[sell, row["j"]], False, arm, 0)
                            counts["directional_action_outcomes"] += 1
                else:
                    for ai, out in enumerate(next(iter(row["outcomes"].values()))):
                        arm = ("ordinary", "adverse")[ai]
                        for side, j, i, price in out["orders"]:
                            assert i > row["i"] and price == price_of(t.q[i, j], side == "BUY", arm, 0)
                            counts["pair_order_prices"] += 1
                        counts["pair_outcomes"] += 1
        counts["label_files"] += 1
    for key, receipt in R.read(F.OUTPUT).items():
        path = F.CACHE / receipt["file"]
        assert R.sha(path) == receipt["sha256"]
        report = R.read(path)
        for stage in report["earlier_date_fits"]:
            fit, cal, evaluate = (stage[x] for x in ("fit", "calibration", "evaluation"))
            assert len(fit) >= 30 and len(cal) == 10 and stage["actions_fit"] >= 300
            assert max(fit) < min(cal) <= max(cal) < min(evaluate)
            counts["forecast_fit_vintages"] += 1
        counts["forecast_files"] += 1


def archive(inputs, totals):
    path = HERE / "_local" / "round39-evidence.zip"
    if path.exists():
        raise FileExistsError(path)
    assert shutil.disk_usage(HERE).free >= 10 * 2 ** 30
    manifest = {}
    with ZipFile(path, "x", ZIP_STORED) as dest:
        for p in sorted(set(inputs)):
            key = p.relative_to(HERE / "_local").as_posix()
            dest.write(p, key)
            manifest[key] = R.sha(p)
    with ZipFile(path) as archive:
        assert set(archive.namelist()) == set(manifest)
        for name, expected in manifest.items():
            data = archive.read(name)
            assert hashlib.sha256(data).hexdigest() == expected
            import gzip
            assert isinstance(json.loads(gzip.decompress(data)), dict)
    size = path.stat().st_size
    assert size < 2 * 2 ** 30
    return dict(file=str(path.relative_to(HERE).as_posix()), sha256=R.sha(path),
                size=size, restored_and_decoded=len(manifest), members=manifest)


def main():
    dest = HERE / "verification.json"
    if dest.exists():
        raise FileExistsError(dest)
    tapes = {u: {t.day: t for t in rows} for u, rows in A.run37.books().items()}
    counts = Counter()
    for parent in ("first", "structural"):
        for key, row in O.effective_index(parent).items():
            if "file" not in row:
                continue
            data = O.raw_record(row)
            full_book(data, key.split("|")[0], tapes, counts, row.get("archive_set") == "explicit-exits")
            counts["accepted_books"] += 1
    for key, row in R.read(HERE / "explicit-exit-wallet-index.json").items():
        path = HERE / "_local" / "explicit-wallet" / row["file"]
        assert R.sha(path) == row["sha256"]
        full_book(R.read(path), key.split("|")[0], tapes, counts, True)
        counts["accepted_books"] += 1
    forecast_audit(tapes, counts)
    folders = ("ledgers", "ledgers-v2", "structural-clock", "forecast-labels",
               "forecasts", "explicit-exits", "explicit-wallet")
    inputs = [p for folder in folders for p in (HERE / "_local" / folder).glob("*.json.gz")]
    stored = archive(inputs, counts)
    R.atomic(dest, dict(status="PASS", observations=counts, archive=stored,
                        scope="Independent price, cash, depth proxies, marks, journal, date splits and decode. No broker equivalence or independent refit of all models."))
    print(dict(counts), flush=True)


if __name__ == "__main__":
    main()

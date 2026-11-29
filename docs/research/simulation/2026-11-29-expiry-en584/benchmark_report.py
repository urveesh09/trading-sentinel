"""Reconcile normalized trades and retained archived controls without repricing."""
from collections import Counter, defaultdict
from dataclasses import replace

import archives as A
import benchmark as B
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, marked_sale
from docs.research.simulation.expiry_replay.bars import BarTape, BarView
from docs.research.simulation.expiry_replay.engine import Settings
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new


def cash(row, lot, legacy):
    opening = row["opening"]
    total = opening
    inventory = Counter()
    campaign_cash = Counter()
    gross = fees = 0
    for order in row["orders"]:
        size = order["lots"] if legacy else order["units"] // lot
        assert order["units"] == size * lot and size > 0
        buy = order["side"] == "BUY"
        key = order["pid"] if legacy else order["key"]
        sign = 1 if buy else -1
        inventory[key] += sign * size
        assert inventory[key] >= 0
        flow = -sign * order["premium"]
        gross += flow
        fees += order["fees"]
        campaign_cash[key] += flow - order["fees"]
        total += flow - order["fees"]
        assert total == order["cash"] and total >= 0
        if legacy:
            assert order["decision_i"] < order["i"] and order["risk39"] <= row["risk_peak"]
    assert row["cash"] == total
    assert gross == row["gross" if legacy else "gross_premium_flow"]
    assert fees == row["fees" if legacy else "total_fees"]
    assert 0 <= row["risk_peak"] <= (row["budget"] if legacy else 1_000_000)
    assert sum(1 for qty in inventory.values() if qty) == row["unresolved" if legacy else "open_lots"]
    if legacy:
        assert total - opening == row["net"]
    else:
        assert sum(v for key, v in campaign_cash.items() if not inventory[key]) == row["realized_net"]


def by_campaign(row):
    campaigns = defaultdict(list)
    for o in row["orders"]:
        campaigns[o["key"]].append(o)
    result = {}
    for orders in campaigns.values():
        buy, *sales = orders
        assert buy["side"] == "BUY" and len(sales) <= 1
        identity = tuple(buy[k] for k in ("token", "decision", "proxy_open", "units", "premium", "fees"))
        if not sales:
            result[identity] = None
        else:
            sell, = sales
            result[identity] = sell["premium"] - sell["fees"] - buy["premium"] - buy["fees"]
    return result


def marks(tape, book, rules):
    peak = book["opening"]
    drawdown = n = 0
    sells = {x["key"]: x for x in book["orders"] if x["side"] == "SELL"}
    for order in (x for x in book["orders"] if x["side"] == "BUY"):
        end = sells.get(order["key"], {"proxy_open": B.CALENDAR.last_sale})["proxy_open"]
        for clock in range(order["proxy_open"] + 60, end + 1, 60):
            view = BarView(tape, clock, 60, True)
            bar = view.latest(order["token"])
            if bar is None or bar.end != clock:
                continue
            sale = marked_sale(view, order["token"], order["units"], tape.spec.tariff, rules)
            if sale is None:
                continue
            net = order["cash"] + sale
            peak = max(peak, net)
            drawdown = max(drawdown, peak - net)
            n += 1
        if order["key"] in sells:
            balance = sells[order["key"]]["cash"]
            peak = max(peak, balance)
            drawdown = max(drawdown, peak - balance)
    return drawdown, n


def summary(daily, legacy=False):
    net_key = "net" if legacy else "realized_net"
    daily_net = {day: row[net_key] for day, row in daily.items()}
    net = sum(daily_net.values())
    best = sorted((v for v in daily_net.values() if v > 0), reverse=True)
    return dict(net_paise=net, daily_net_paise=daily_net,
                fees_paise=sum(r["fees" if legacy else "total_fees"] for r in daily.values()),
                gross_paise=sum(r["gross" if legacy else "gross_premium_flow"] for r in daily.values()),
                covered_dates=len(daily), funded_dates=sum(any(o["side"] == "BUY" for o in r["orders"])
                                                          for r in daily.values()),
                winning_dates=sum(v > 0 for v in daily_net.values()),
                losing_dates=sum(v < 0 for v in daily_net.values()),
                unresolved_lots=sum(r["unresolved" if legacy else "open_lots"] for r in daily.values()),
                net_2026_paise=sum(v for d, v in daily_net.items() if d.startswith("2026")),
                worst_paise=min(daily_net.values(), default=None), without_best_paise=net-sum(best[:1]),
                without_best_two_paise=net-sum(best[:2]),
                peak_risk_paise=max((r["risk_peak"] for r in daily.values()), default=0),
                intraday_marked_drawdown_paise=None if legacy else max((r["drawdown"] for r in daily.values()), default=0),
                order_count=sum(len(r["orders"]) for r in daily.values()))


def verify():
    freeze = B.HERE / "benchmark-freeze.json"
    committed(freeze)
    registered = read(B.HERE / "benchmark-counts.json")
    lots = read(B.COVERAGE)["days"]
    books, archives, pairs, hashes = {}, {}, {}, {}
    for index, panel in registered.items():
        archive_dates = panel["sessions"].keys()
        archives[index] = {}
        for name, lookup in (("P21-LEGACY", A.legacy_orders), ("P21-10K", A.owner_orders)):
            lanes = lookup(index, archive_dates)
            archives[index][name] = {}
            for arm, data in lanes.items():
                for day, row in data.items():
                    cash(row, lots[index][day]["lot"], True)
                archives[index][name][arm] = summary(data, legacy=True)
        by_arm, comparison = defaultdict(dict), defaultdict(Counter)
        if panel["ready"]:
            for day, row in panel["sessions"].items():
                if row["disposition"] != "COVERED":
                    continue
                path = B.LOCAL / "benchmark-books" / f"{index}-{day}.json"
                hashes[path.name] = digest(path)
                doc = read(path)
                assert doc["freeze_sha256"] == digest(freeze)
                tape = BarTape(B.dated_spec(index, day, lots[index][day], B.LOCAL / "benchmark-minute" /
                                            f"{index}-{day}.sqlite", row["database_sha256"]))
                tariff = tape.spec.tariff
                for delay, ticks, fee_add, nblp in B.SCENARIOS:
                    suffix = f"{delay}|{ticks}|{fee_add}|{int(nblp)}"
                    tape.spec = replace(tape.spec, tariff=replace(tariff, fixed=tariff.fixed + fee_add))
                    settings, rules = Settings(delay, ttl=60), BarRules(60, ticks, no_better_than_last=nblp)
                    first, second = (doc["books"][f"{name}|{suffix}"] for name in B.SOURCES)
                    for name, result in zip(B.SOURCES, (first, second), strict=True):
                        audit_bars(tape, settings, rules, result)
                        cash(result, tariff.lot, False)
                        dd, n = marks(tape, result, rules)
                        by_arm[f"{name}|{suffix}"][day] = result | dict(drawdown=dd, native_marks=n)
                    a, b = by_campaign(first), by_campaign(second)
                    common = [k for k in a.keys() & b.keys() if a[k] is not None and b[k] is not None]
                    comp = comparison[suffix]
                    comp["matched_closed_buys"] += len(common)
                    comp["matched_delta_paise"] += sum(b[k] - a[k] for k in common)
                    comp["e032_only_buys"] += len(a.keys() - b.keys())
                    comp["p21_only_buys"] += len(b.keys() - a.keys())
                    comp["e032_only_funded_dates"] += bool(a and not b)
                    comp["p21_only_funded_dates"] += bool(b and not a)
        books[index] = {key: summary(rows) for key, rows in by_arm.items()}
        pairs[index] = dict(comparison)
    return dict(benchmark=books, same_purchase=pairs, normalized_daily_book_hashes=hashes,
                archives=archives, archive_scope="Historical cash attribution of unsealed dates in original continuous wallets",
                exact_operational_e032="UNAVAILABLE", forward_freeze=digest(B.HERE / "forward-freeze.json"))


if __name__ == "__main__":
    result = verify()
    write_new(B.HERE / "EN584-results.json", result)
    for index, data in result["benchmark"].items():
        print(index, len(data), "scenarios",
              {k: (x["net_paise"], x["funded_dates"], x["unresolved_lots"])
               for k, x in data.items() if k.endswith("|1|0|0")}, flush=True)

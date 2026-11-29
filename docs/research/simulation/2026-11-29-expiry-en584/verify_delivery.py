"""Self-check all new books and guards, then bind compact result and local receipts."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import sys

import archives as A
import benchmark as B
import benchmark_report as V
import forward
import gate_reports as G
import minute_inputs as M
import sleeves
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new

HERE = A.HERE


@lru_cache(maxsize=None)
def tape_at(day):
    return M.session("NIFTY", day)


def paid_native_checks():
    recorded = read(HERE / "EN586-results.json")["native_m"]
    counts = Counter()
    comparisons = {}
    for fee, lanes in recorded.items():
        comparisons[fee] = {}
        for arm, wallets in lanes.items():
            orders_by = {}
            for variant, row in wallets.items():
                path = B.LOCAL / "sleeve-native" / f"{variant}-{arm}-{fee}.json"
                assert digest(path) == row["sha256"]
                file = read(path)
                assert file["freeze_sha256"] == digest(sleeves.FREEZE)
                wallet = file["wallet"]
                cumulative = sweep = 0
                bought = {}
                for book in wallet["rows"]:
                    assert book["opening"] == 3_000_000 + cumulative - sweep
                    cumulative += book["net"]
                    sweep = max(sweep, cumulative // 2)
                    counts["m_day_books"] += 1
                    if not book["orders"]:
                        assert not book["net"] and not book["unresolved"]
                        continue
                    day = book["day"]
                    tape = tape_at(day)
                    spec = M.E.spec_for(tape, "DATED", "DATED_PROXY")
                    V.cash(book, spec.lot, True)
                    journal = book["journal"]
                    assert M.B.oracle(journal["config"], journal["journal"])[0] == book["cash"]
                    realized = defaultdict(int)
                    identities = {}
                    traded = Counter()
                    limits = {(x["decision"], x["selected"]): x["ceiling"] for x in book["selected"]}
                    for order in book["orders"]:
                        i, k = order["i"], order["decision_i"]
                        contract, units = order["contract"], order["units"]
                        j = tape.symbols.index(contract)
                        buy = order["side"] == "BUY"
                        px, vol = tape.q[i, j, [0, 4]]
                        half = M.E.ENGINE.L4.E.half(px)
                        slip = half if arm == "ordinary" else 2 * half + max(.05, .01 * px)
                        rounding = M.E.ENGINE.L4.E.up if buy else M.E.ENGINE.L4.E.down
                        assert order["price"] == rounding(px + slip if buy else px - slip)
                        assert order["premium"] == round(order["price"] * units * 100)
                        rate = spec.buy_rate if buy else spec.sell_rate
                        assert order["fees"] == round(round(spec.order + int(fee) +
                            order["price"] * units * rate, 2) * 100)
                        assert order["lots"] == 1 and int(tape.minute[i]) - 1 <= 914
                        traded[i, j] += units
                        assert traded[i, j] <= int(.2 * vol)
                        if buy:
                            assert order["price"] <= limits[k, contract]
                            assert int(tape.minute[i]) - 1 < 900
                            identities[order["gid"]] = (day, k, i, contract, units, order["price"], order["fees"])
                        realized[order["gid"]] += order["premium"] * (-1 if buy else 1) - order["fees"]
                        counts["m_native_orders"] += 1
                    for gid, key in identities.items():
                        bought[key] = realized[gid]
                assert cumulative == row["summary"]["net_paise"] and sweep == row["audit"]["sweep"]
                assert wallet["summary"] == row["audit"]
                orders_by[variant] = bought
            a, b = orders_by["combined"], orders_by["early"]
            shared = a.keys() & b.keys()
            comparisons[fee][arm] = dict(common_buys=len(shared), combined_only=len(a.keys() - b.keys()),
                early_only=len(b.keys() - a.keys()), same_purchase_delta_paise=sum(b[k] - a[k] for k in shared))
    return dict(counts=counts, pairs=comparisons)


def verify():
    assert read(HERE / "benchmark-freeze.json") == (B.binding() | {"scenarios": [list(row) for row in B.SCENARIOS]})
    assert read(sleeves.FREEZE) == sleeves.binding()
    assert V.verify() == read(HERE / "EN584-results.json")
    assert G.diagnose() == read(HERE / "EN585-results.json")
    assert G.ablation() == read(sleeves.COUNTS)
    assert G.activation() == read(HERE / "EN587-results.json")
    observed = sleeves.normalized(read(G.LEDGER)["NIFTY"])
    assert observed == read(HERE / "EN586-results.json")["normalized"]
    own = paid_native_checks()
    forward_start = forward.start()
    a = read(HERE / "EN584-results.json")
    return dict(scope="Self-verification of exposure guard, new simulated pricing and cash, and saved counts",
        benchmark_books=len(a["normalized_daily_book_hashes"]) * 32,
        benchmark_orders=sum(x["order_count"] for d in a["benchmark"].values() for x in d.values()),
        archive_orders=sum(x["order_count"] for d in a["archives"].values() for v in d.values() for x in v.values()),
        sleeve_shared_books=len(observed["book_hashes"]) * 16,
        sleeve_shared_orders=sum(x["order_count"] for x in observed["summaries"].values()),
        native_m=own, minute_clock_rows=16_680, forward_starts_strictly_after=forward_start,
        external_result_validation="WAIVED_BY_OWNER", acquisition=False, deployed=False)


if __name__ == "__main__":
    result = verify()
    if len(sys.argv) > 1:
        write_new(Path(sys.argv[1]), result)
    print("Self audit",
          {k: result[k] for k in ("benchmark_books", "benchmark_orders", "archive_orders",
                                 "sleeve_shared_books", "sleeve_shared_orders")},
          dict(result["native_m"]["counts"]))

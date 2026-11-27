"""Sequential one-lot replay using EN421 confirmed cash and full-premium reservations."""
from collections import Counter, defaultdict
from dataclasses import asdict
from functools import lru_cache
from statistics import mean

import numpy as np

import core40 as C
from capital39 import Ledger
from core40 import A, L, R
from test_capital39 import oracle


def book_day(t, candidates, arm, opening, budget, mode="LEGACY_TURNOVER", slots=1):
    sp = R.L4.spec_of(t)
    fixed = L.paise(sp.order)
    ledger = Ledger(opening, budget, mode, slots, fixed, "NORMALIZED_M", sp.exchange)
    pending = defaultdict(list)
    current = {}
    orders, decisions, marks = [], [], []
    peak_used = peak_open = 0
    counts = Counter()
    groups = defaultdict(list)
    for action in candidates:
        groups[action.bar].append(action)
    for i in range(t.n):
        arrivals = pending.pop(i, [])
        for kind, key, action, out in sorted(arrivals, key=lambda x: x[0]):
            if kind == "0SELL":
                gross = L.gross(sp, out.sell)
                fee = L.fee(sp, out.sell, False)
                ledger.record("sell_fill", "S" + key, 1, gross, fee - fixed, fixed)
                del current[key]
                orders.append(dict(kind="SELL", key=key, bar=i, decision=out.decision, price=out.sell,
                                   gross=gross, fee=fee, cash=ledger.cash, reason=out.reason,
                                   mark=out.trigger_net))
            elif kind == "1BUY":
                gross = L.gross(sp, out.buy)
                fee = L.fee(sp, out.buy, True)
                ledger.record("buy_fill", "B" + key, 1, gross, fee)
                current[key] = action
                orders.append(dict(kind="BUY", key=key, bar=i, decision=action.bar, price=out.buy,
                                   gross=gross, fee=fee, cash=ledger.cash))
            elif kind == "2CANCEL":
                ledger.record("cancel", "B" + key)
                counts["NONFILL"] += 1
            else:
                ledger.record("sell_intent", "S" + key, key, 1)
                decisions.append((key, i, out.reason, out.trigger_net))
            amounts = ledger.amounts()
            peak_used = max(peak_used, amounts["used"])
            peak_open = max(peak_open, amounts["open_cost"])
        if current or orders:
            vals = [ledger.cash - opening, ledger.cash - opening]
            for action in current.values():
                for index, column in enumerate((2, 3)):
                    raw = t.q[i, action.j, column]
                    if np.isfinite(raw) and raw > 0:
                        bid = R.L4.bid_of(raw)
                        vals[index] += max(0, L.gross(sp, bid) - L.fee(sp, bid, False))
                    elif index == 1:
                        vals[index] += sum(ledger.campaigns[k].lots[0] for k, a in current.items() if a is action)
            marks.append((i, *vals))
        for action in groups.get(i, ()):
            key = str(len(decisions)) + "_" + str(ledger.buy_intents)
            if not ledger.can_buy(key, 1, action.reserve - fixed):
                counts["RISK_OR_SLOT"] += 1
                continue
            ledger.record("buy_intent", "B" + key, key, 1, action.reserve - fixed)
            decisions.append((key, i, "BUY_INTENT", asdict(action)))
            counts["ATTEMPT"] += 1
            peak_used = max(peak_used, ledger.amounts()["used"])
            out = label(t, action, arm)
            if out.filled is None:
                when = out.cancel_at
                assert when > i
                pending[when].append(("2CANCEL", key, action, out))
            else:
                pending[out.filled].append(("1BUY", key, action, out))
                if out.decision is not None:
                    pending[out.decision].append(("3SALE_INTENT", key, action, out))
                if out.sold is not None:
                    pending[out.sold].append(("0SELL", key, action, out))
    assert not pending
    amounts = ledger.amounts()
    snap = ledger.snapshot()
    if snap["journal"]:
        rebuilt = oracle(snap["config"], snap["journal"])
        assert rebuilt[0] == ledger.cash and rebuilt[2] == amounts["used"]
    else:
        assert ledger.cash == opening and amounts["used"] == 0 and not orders
    assert ledger.cash == opening + sum((o["gross"] if o["kind"] == "SELL" else -o["gross"]) - o["fee"]
                                       for o in orders)
    costs = sum(ledger.campaigns[k].lots[0] for k in current)
    return dict(day=t.day, opening=opening, budget=budget, cash=ledger.cash, net=ledger.cash-opening,
                unresolved=len(current), unresolved_paid=costs, campaigns=len(ledger.campaigns), orders=orders,
                decisions=decisions, risk_peak=peak_used, exposure_peak=peak_open, actions=dict(counts),
                journal=snap, marks=marks, expenses=sum(o["fee"] for o in orders),
                turnover=sum(o["gross"] for o in orders if o["kind"] == "BUY"))


def label(t, action, arm):
    memo = C.cache(t, "outcome")
    key = (action.bar, action.j, action.policy, action.multiple, action.stop, action.horizon, arm)
    if key not in memo:
        memo[key] = C.evaluate(t, action, arm)
    return memo[key]


def metrics(rows, dd=None):
    net = [r["net"] for r in rows]
    wins = sorted((n for n in net if n > 0), reverse=True)
    losses = sorted(n for n in net if n < 0)
    exits, action_counts, by_year = Counter(), Counter(), Counter()
    tranche_net, target_difference = [], []
    for row in rows:
        action_counts.update(row["actions"])
        by_year[row["day"][:4]] += row["net"]
        debits = {}
        for o in row["orders"]:
            if o["kind"] == "BUY":
                debits[o["key"]] = o["gross"] + o["fee"]
            else:
                exits[o["reason"]] += 1
                value = o["gross"] - o["fee"] - debits[o["key"]]
                tranche_net.append(value)
                if o["reason"] == "TARGET" and o["mark"] is not None:
                    target_difference.append(value - o["mark"])
    positive, negative = [n for n in tranche_net if n > 0], [n for n in tranche_net if n < 0]
    win = mean(positive) if positive else None
    loss = -mean(negative) if negative else None
    return dict(net=sum(net), by_year=by_year, without_top={n: sum(net)-sum(wins[:n]) for n in (1, 2, 5)},
                funded_dates=sum(r["campaigns"] > 0 for r in rows), win_dates=len(wins), loss_dates=len(losses),
                campaigns=sum(r["campaigns"] for r in rows), dd=dd, worst=min(net, default=0),
                worst_decile=mean(sorted(net)[:max(1, (len(net)+9)//10)]) if net else None,
                unresolved=sum(r["unresolved"] for r in rows), unresolved_paid=sum(r["unresolved_paid"] for r in rows),
                exits=exits, orders=sum(len(r["orders"]) for r in rows), actions=action_counts,
                expenses=sum(r["expenses"] for r in rows), gross_profit=sum(positive), gross_loss=sum(negative),
                before_fees=sum(net)+sum(r["expenses"] for r in rows), average_win=win, average_loss=loss,
                realized_break_even_rate=loss/(win+loss) if win and loss else None,
                realized_win_rate=len(positive)/len(tranche_net) if tranche_net else None,
                target_fill_minus_decision=mean(target_difference) if target_difference else None)


def path(book, by_date, arm, floor=None, mode="LEGACY_TURNOVER", slots=1):
    pnl, sweep, peak, high, dd = 0, 0, A.OPENING, 0, 0
    blocked = False
    rows = []
    for t in book:
        if floor is None:
            cash, budget = A.OPENING, C.CAP
        else:
            cash = A.OPENING + pnl - sweep
            budget, peak, _ = A.allowance(cash, peak, floor)
            if blocked:
                budget = 0
        row = book_day(t, by_date.get(t.day, ()), arm, cash, budget, mode, slots)
        rows.append(row)
        if floor is None:
            continue
        for _, low, close in row["marks"]:
            dd = max(dd, high - (pnl + low))
            high = max(high, pnl + close)
        dd = max(dd, high - (pnl + row["net"]))
        pnl += row["net"]
        high = max(high, pnl)
        sweep = max(sweep, pnl // 2)
        blocked |= bool(row["unresolved"])
    summary = metrics(rows, dd if floor is not None else None)
    if floor is not None:
        summary.update(ending_cash=A.OPENING + pnl - sweep, vault=sweep)
    return dict(metrics=summary, days=rows)


def matching(left, right):
    def tranches(rows):
        records = {}
        for row in rows:
            actions = {d[0]: d[3] for d in row["decisions"] if d[2] == "BUY_INTENT"}
            opened = {}
            for o in row["orders"]:
                if o["kind"] == "BUY":
                    a = actions[o["key"]]
                    key = (row["day"], a["bar"], a["symbol"], a["lot"], o["bar"])
                    opened[o["key"]] = key
                    records[key] = -o["gross"]-o["fee"]
                else:
                    records[opened[o["key"]]] += o["gross"]-o["fee"]
        return records
    a, b = tranches(left), tranches(right)
    shared = a.keys() & b.keys()
    return dict(common=len(shared), matched_net=[sum(a[k] for k in shared), sum(b[k] for k in shared)],
                exclusive_net=[sum(a[k] for k in a.keys()-shared), sum(b[k] for k in b.keys()-shared)],
                exclusive_count=[len(a)-len(shared), len(b)-len(shared)])

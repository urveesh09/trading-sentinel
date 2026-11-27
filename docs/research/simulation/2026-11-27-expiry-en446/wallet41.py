"""Sequential research replay with an explicitly bound evaluator and EN421 capital."""
from collections import Counter, defaultdict
from dataclasses import asdict

import numpy as np

import core40 as C
from wallet40 import metrics, matching
from capital39 import Ledger
from core40 import A, L, R
from test_capital39 import oracle


def book_day(t, candidates, arm, opening, budget, *, evaluator, mode="FIFO_LOT", slots=1):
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
            out = evaluator(t, action, arm)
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


def path(book, by_date, arm, floor=None, *, evaluator, mode="FIFO_LOT", slots=1):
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
        row = book_day(t, by_date.get(t.day, ()), arm, cash, budget, evaluator=evaluator, mode=mode, slots=slots)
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

"""Independent journal reconstruction and adversarial capital tests."""
from collections import defaultdict
import json
import random
import unittest

from capital39 import Ledger, MODES


def oracle(config, journal):
    opening, allowance, mode, slots, fixed, _, _ = config
    cash = opening
    outstanding = defaultdict(list)
    balances = defaultdict(list)
    pending = {}
    sell_orders = {}
    buy_orders = 0
    turnover = paid = 0

    def apportion(total, n):
        return [total // n + (index < total % n) for index in range(n)]

    for sequence, event in enumerate(journal):
        op, order, *args = event
        if op == "buy_intent":
            gid, n, reserve = args
            pending[order] = (gid, n, reserve)
            buy_orders += 1
        elif op == "sell_intent":
            gid, n = args
            sell_orders[order] = (gid, n)
        elif op == "cancel":
            if order in pending:
                del pending[order]
            else:
                del sell_orders[order]
        elif op == "buy_fill":
            n, gross, fee = args
            gid, remaining, reserve = pending.pop(order)
            if remaining > n:
                pending[order] = (gid, remaining - n, reserve)
            parts = apportion(gross + fee, n)
            outstanding[gid] += parts
            cash -= gross + fee
            turnover += gross + fee
        else:
            assert op == "sell_fill", event
            n, gross, variable, f = args
            gid, remaining = sell_orders.pop(order)
            if remaining > n:
                sell_orders[order] = (gid, remaining - n)
            net = gross - variable - f
            for received in apportion(net, n):
                balances[gid].append((outstanding[gid].pop(0), received))
            cash += net
            paid += f

        active = {g for g, open_lots in outstanding.items() if open_lots}
        active.update(g for g, _, _ in pending.values())
        pending_open = sum(n * (reserve + fixed) for _, n, reserve in pending.values())
        open_expense = sum(sum(cost + fixed for cost in costs) for costs in outstanding.values())
        destroyed = opening - cash + fixed * sum(map(len, outstanding.values())) + pending_open
        gross_loss = sum(max(0, cost - net) for lots in balances.values() for cost, net in lots)
        quarantine = sum(max(0, net - cost) for lots in balances.values() for cost, net in lots)
        free = cash - quarantine - fixed * sum(map(len, outstanding.values())) - pending_open
        assert destroyed <= allowance and free >= 0 and len(active) <= slots and buy_orders <= 12, (sequence, event)
        if mode == "FIFO_LOT":
            used = gross_loss + open_expense + pending_open
        elif mode == "WHOLE_CAMPAIGN":
            gross_by_campaign = sum(max(0, sum(cost - net for cost, net in rows))
                                    for gid, rows in balances.items() if gid not in active)
            original_already_sold = sum(cost + fixed for gid in active for cost, _ in balances[gid])
            used = gross_by_campaign + original_already_sold + open_expense + pending_open
        else:
            used = turnover + paid + fixed * sum(map(len, outstanding.values())) + pending_open
        assert used <= allowance and destroyed <= used, (mode, sequence, event, destroyed, used)
    return cash, free, used, gross_loss, quarantine


class Proof(unittest.TestCase):
    def test_releases_only_on_confirmed_sale(self):
        for mode, used in zip(MODES, (7050, 7100, 2550)):
            ledger = Ledger(30000, 10000, mode, 2, 50, "TEST", "NFO")
            ledger.record("buy_intent", "buy", "A", 2, 3500)
            ledger.record("buy_fill", "buy", 2, 6900, 100)
            ledger.record("sell_intent", "sell", "A", 2)
            self.assertEqual(ledger.amounts()["used"], 7100)
            ledger.record("sell_fill", "sell", 1, 5000, 25, 50)
            # Legacy retains the second lot's exit escrow and the accrued fee.
            fifo_used = 3550 if mode == "FIFO_LOT" else 7100
            self.assertEqual(ledger.amounts()["used"], fifo_used)
            self.assertEqual(ledger.quarantine, 1425)
            ledger.record("sell_fill", "sell", 1, 950, 0, 0)
            self.assertEqual(ledger.amounts()["used"], 1125 if mode == "WHOLE_CAMPAIGN" else used)
            self.assertEqual(ledger.amounts()["free"], 27450)

    def test_duplicate_out_of_order_cancellation_and_exit(self):
        ledger = Ledger(30000, 10000, "FIFO_LOT", 1, 50, "TEST", "BFO")
        self.assertTrue(ledger.apply(0, "buy_intent", "o", "g", 2, 4000))
        self.assertTrue(ledger.apply(1, "buy_fill", "o", 1, 3900, 100))
        self.assertFalse(ledger.apply(1, "buy_fill", "o", 1, 3900, 100))
        with self.assertRaises(ValueError):
            ledger.apply(3, "cancel", "o")
        self.assertEqual(ledger.amounts()["used"], 8100)
        ledger = Ledger.restore(json.loads(json.dumps(ledger.snapshot())))
        self.assertFalse(ledger.can_buy("g", 1, 1))
        ledger.apply(2, "cancel", "o")
        ledger.apply(3, "sell_intent", "s", "g", 1)
        self.assertEqual(ledger.amounts()["used"], 4050)
        ledger.apply(4, "sell_fill", "s", 1, 0, 0, 50)
        self.assertEqual(ledger.amounts()["used"], 4050)

    def test_missing_tariff_and_unsupported_fee(self):
        missing = Ledger(30000, 10000, "FIFO_LOT", 1, 50, None, "BFO")
        self.assertFalse(missing.can_buy("g", 1, 10))
        ledger = Ledger(30000, 10000, "FIFO_LOT", 1, 50, "TEST", "BFO")
        ledger.record("buy_intent", "o", "g", 2, 4900)
        ledger.record("buy_fill", "o", 2, 9700, 100)
        ledger.record("sell_intent", "s", "g", 2)
        with self.assertRaises(ValueError):
            ledger.record("sell_fill", "s", 1, 100, 101, 0)
        ledger.record("sell_fill", "s", 1, 100, 100, 50)
        with self.assertRaises(ValueError):
            ledger.record("sell_fill", "s", 1, 50, 1, 10)
        ledger.record("sell_fill", "s", 1, 50, 1, 0)
        self.assertEqual(ledger.amounts()["used"], 9801)

    def test_1200_independent_adversarial_paths(self):
        transitions = 0
        for seed in range(1200):
            rng = random.Random(seed)
            config = (rng.randrange(10000, 55000), rng.randrange(1000, 10001),
                      MODES[seed % 3], 1 + seed % 2, rng.randint(1, 120), "TEST", "NFO")
            ledger = Ledger(*config)
            for step in range(80):
                order = str(step)
                try:
                    scenario = rng.randrange(10)
                    if scenario < 3:
                        group = rng.choice([f"g{j}" for j in range(8)])
                        n, reserve = rng.randrange(1, 5), rng.randrange(200, 4000)
                        if ledger.can_buy(group, n, reserve):
                            ledger.record("buy_intent", order, group, n, reserve)
                    elif scenario < 5 and ledger.buys:
                        key, buy = rng.choice(list(ledger.buys.items()))
                        n = rng.randint(1, buy.remaining)
                        fee = rng.randint(0, 100)
                        ledger.record("buy_fill", key, n, rng.randint(1, n * buy.unit_reserve - fee), fee)
                    elif scenario == 5 and ledger.buys:
                        ledger.record("cancel", rng.choice(list(ledger.buys)))
                    elif scenario == 6:
                        group = rng.choice(list(ledger.campaigns) or ["none"])
                        if group in ledger.campaigns and ledger.campaigns[group].lots and not ledger.sells:
                            ledger.record("sell_intent", order, group, rng.randint(1, len(ledger.campaigns[group].lots)))
                    elif scenario < 9 and ledger.sells:
                        key, sale = rng.choice(list(ledger.sells.items()))
                        n = rng.randint(1, sale.remaining)
                        gross = rng.randint(0, 6000 * n)
                        ledger.record("sell_fill", key, n, gross, rng.randint(0, min(100, gross)),
                                      rng.randint(0, config[4]) if sale.first_fill else 0)
                    elif scenario == 9 and ledger.sells:
                        ledger.record("cancel", rng.choice(list(ledger.sells)))
                except (ValueError, AssertionError) as exc:
                    raise AssertionError((seed, step, ledger.journal)) from exc
                if step % 13 == 0:
                    ledger = Ledger.restore(json.loads(json.dumps(ledger.snapshot())))
                    if ledger.journal:
                        self.assertFalse(ledger.apply(len(ledger.journal) - 1, *ledger.journal[-1]))
            if ledger.journal:
                cash, free, used, gross_loss, quarantine = oracle(config, ledger.journal)
                self.assertEqual((cash, free, used, gross_loss, quarantine),
                                 (ledger.cash, ledger.amounts()["free"], ledger.amounts()["used"],
                                  ledger.amounts()["gross_lot_loss"], ledger.quarantine))
                transitions += len(ledger.journal)
        self.assertGreater(transitions, 16000)
        print(f"independently reconstructed {transitions} transitions across 1200 seeded sequences")


if __name__ == "__main__":
    unittest.main(verbosity=2)

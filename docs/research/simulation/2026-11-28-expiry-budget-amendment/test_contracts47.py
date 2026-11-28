"""Budget and clock acceptance tests; synthetic mechanics, no market scores."""
import unittest

from contracts47 import (ElapsedDecisionClock, fit_quantity, intent_allowance,
                         session_allowance)


class Budget(unittest.TestCase):
    def plan(self, **changes):
        args = dict(ceiling_price_paise=6000,lot_units=65,capacity_units=6500,
                    session_limit=1_000_000,committed_risk=0,spendable_cash=3_000_000,
                    buy_fee_bound=lambda units:2360,max_exit_fee_per_lot=2360)
        return fit_quantity(**(args|changes))

    def test_whole_lot_above_old_ticket_limit_is_fundable(self):
        plan=self.plan()
        self.assertEqual((plan.lots,plan.units),(2,130))
        self.assertEqual(plan.total_reserve,787_080)
        self.assertGreater(plan.total_reserve,250_000)

    def test_no_inherited_three_lot_ceiling(self):
        plan=self.plan(ceiling_price_paise=700)
        self.assertEqual(plan.lots,20)
        self.assertEqual(plan.total_reserve,959_560)
        self.assertLessEqual(plan.total_reserve,1_000_000)

    def test_session_budget_not_a_permanent_floor(self):
        self.assertEqual(session_allowance(3_000_000),1_000_000)
        self.assertEqual(session_allowance(2_700_000),1_000_000)
        self.assertEqual(session_allowance(900_000),900_000)
        self.assertEqual(session_allowance(0),0)

    def test_prior_loss_open_and_pending_room_is_not_reset(self):
        self.assertIsNone(self.plan(committed_risk=950_000))
        self.assertEqual(intent_allowance(session_limit=1_000_000,
                         committed_risk=950_000,spendable_cash=2_000_000),50_000)

    def test_actual_cash_remains_binding(self):
        self.assertIsNone(self.plan(spendable_cash=100_000))
        self.assertEqual(self.plan(spendable_cash=500_000).lots,1)

    def test_physical_capacity_is_binding(self):
        self.assertIsNone(self.plan(capacity_units=64))
        self.assertEqual(self.plan(capacity_units=100).lots,1)

    def test_staged_fraction_is_explicit_not_fixed_ticket_cap(self):
        plan=self.plan(fraction_bps=5000)
        self.assertEqual(plan.intent_allowance,500_000)
        self.assertEqual(plan.lots,1)
        self.assertGreater(plan.total_reserve,250_000)

    def test_initial_plus_add_share_one_budget(self):
        first=self.plan(fraction_bps=5000)
        second=self.plan(committed_risk=first.total_reserve)
        self.assertEqual((first.lots,second.lots),(1,1))
        self.assertLessEqual(first.total_reserve+second.total_reserve,1_000_000)
        self.assertIsNone(self.plan(committed_risk=first.total_reserve+second.total_reserve))

    def test_fees_and_fraction_can_refuse_the_trade(self):
        self.assertIsNone(self.plan(buy_fee_bound=lambda units:1_000_001))
        self.assertIsNone(self.plan(fraction_bps=0))

    def test_invalid_or_overspent_input_does_not_allocate(self):
        for changes in (dict(session_limit=1_000_001),dict(committed_risk=1_000_001),
                        dict(fraction_bps=10_001),dict(capacity_units=-1),
                        dict(lot_units=0),dict(ceiling_price_paise=0),
                        dict(buy_fee_bound=lambda units:-1),dict(buy_fee_bound=lambda units:1.5)):
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                self.plan(**changes)
        with self.assertRaises(ValueError):session_allowance(True)


class Clock(unittest.TestCase):
    def test_shifted_polls_do_not_miss_checkpoint(self):
        gate=ElapsedDecisionClock(60,61)
        self.assertFalse(gate.ready(60))
        self.assertTrue(gate.ready(64))
        self.assertFalse(gate.ready(64))
        self.assertEqual(gate.next_due_seconds,121)
        self.assertTrue(gate.ready(125))
        self.assertEqual(gate.next_due_seconds,181)

    def test_late_callback_coalesces_and_restart_keeps_state(self):
        gate=ElapsedDecisionClock(10,10)
        self.assertTrue(gate.ready(37))
        self.assertEqual(gate.next_due_seconds,40)
        restored=ElapsedDecisionClock(**vars(gate))
        self.assertFalse(restored.ready(38))
        self.assertTrue(restored.ready(40))

    def test_second_decisions_remain_once_per_due_checkpoint(self):
        gate=ElapsedDecisionClock(1,1)
        self.assertTrue(gate.ready(1))
        self.assertFalse(gate.ready(1))
        self.assertTrue(gate.ready(3))
        self.assertEqual(gate.next_due_seconds,4)

    def test_backward_clock_requires_reconciliation(self):
        gate=ElapsedDecisionClock(1,1)
        gate.ready(3)
        with self.assertRaises(ValueError):gate.ready(2)


if __name__=="__main__":unittest.main()

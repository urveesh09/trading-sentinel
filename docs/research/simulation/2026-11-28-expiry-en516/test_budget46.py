from unittest import TestCase
from budget46 import room
from capital39 import Ledger

class BudgetTests(TestCase):
    def test_pending_initial_and_add_share_one_allowance(self):
        ledger=Ledger(3_000_000,1_000_000,"FIFO_LOT",1,2360,"MODEL","NFO")
        b={"ledger39":ledger}
        self.assertEqual(room(b,5000),500000)
        ledger.record("buy_intent","B1","P",2,240000)
        self.assertEqual(room(b),515280)
        ledger.record("buy_fill","B1",2,410000,2360)
        self.assertEqual(room(b),582920)
        ledger.record("buy_intent","B2","P",4,140000)
        self.assertEqual(room(b),13480)
        ledger.record("cancel","B2")
        self.assertEqual(room(b),582920)
        ledger.record("sell_intent","S1","P",2)
        ledger.record("sell_fill","S1",2,360000,1000,2360)
        self.assertEqual(room(b),944280)

    def test_earlier_loss_survives_later_profitable_campaign(self):
        ledger=Ledger(2_700_000,1_000_000,"FIFO_LOT",1,2000,"MODEL","NFO")
        b={"ledger39":ledger}
        for n,gross in enumerate((140000,250000)):
            ledger.record("buy_intent",f"B{n}",str(n),1,200000)
            ledger.record("buy_fill",f"B{n}",1,150000,2000)
            ledger.record("sell_intent",f"S{n}",str(n),1)
            ledger.record("sell_fill",f"S{n}",1,gross,0,2000)
        self.assertEqual(room(b),986000)
        self.assertGreater(ledger.quarantine,0)
        self.assertGreater(ledger.cash,2700000)

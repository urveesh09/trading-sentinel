from types import SimpleNamespace
import unittest

from economics45 import cash_check, outcome


class EconomicsTests(unittest.TestCase):
    def test_cash_paths_and_unresolved(self):
        spec = SimpleNamespace(order=20,buy_rate=.01,sell_rate=.02)
        day = dict(opening=30_000, cash=29_950, orders=[
            dict(side="BUY",price=10.,lots=1,decision_i=0,i=1,units=10,premium=10000,fees=2100,cash=17900,risk39=14000,pid="0"),
            dict(side="SELL",price=12.30,lots=1,decision_i=1,i=2,units=10,premium=12300,fees=2246,cash=27954,risk39=0,pid="0")],
            gross=2300,fees=4346,net=-2046,risk_peak=14000,unresolved=0)
        day["cash"] = 27954
        self.assertEqual(cash_check(day,10,spec,15_000),2)
        row = dict(day,orders=day["orders"][:1],unresolved=1,cash=17900,gross=-10000,fees=2100,net=-12100)
        self.assertEqual(cash_check(row,10,spec,15_000),1)
        self.assertEqual(outcome(row,None,0,{}),"UNRESOLVED")
        self.assertEqual(outcome(dict(row,unresolved=0,campaigns=0,
                         trace_counts={"BUY_REJECT":1}),None,1,{0:{}}),"LIMIT_OR_CAPACITY_NONFILL")
        self.assertEqual(outcome(dict(row,unresolved=0,campaigns=0,
                         trace_counts={},refusal_counts={"UNAFFORDABLE":1}),None,1,{0:{}}),"CASH_OR_RESERVE_REFUSAL")


if __name__ == "__main__":
    unittest.main()

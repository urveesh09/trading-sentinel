from types import SimpleNamespace
import unittest

from opportunity45 import targets, merge_rows, classify, mark


class OpportunityTests(unittest.TestCase):
    def setUp(self):
        self.sp = SimpleNamespace(lot=10,order=20,buy_rate=0.,sell_rate=0.)

    def test_first_later_target_after_costs(self):
        outcome,state = targets(self.sp,1,2,10,[(2,100),(3,float("nan")),(4,15.9),(5,16),(6,21)],10)
        self.assertEqual(state,"RESOLVED")
        self.assertEqual(outcome["target"][20]["sale"],5)
        self.assertEqual(outcome["target"][50]["sale"],6)
        self.assertNotIn(100,outcome["target"])

    def test_nonfill_and_unresolved(self):
        self.assertEqual(targets(self.sp,1,2,11,[],10)[1],"ENTRY_LIMIT_OR_RESERVE")
        self.assertEqual(targets(self.sp,1,2,None,[],10)[1],"NO_ENTRY_PRICE_OR_CAPACITY")
        self.assertEqual(targets(self.sp,1,2,10,[(2,100)],10)[1],"UNRESOLVED_NO_LATER_SALE")

    def test_touch_order_and_merge(self):
        case = [dict(decision=2,sale=3),dict(decision=3,sale=8),dict(decision=10,sale=11)]
        self.assertEqual([len(row["entries"]) for row in merge_rows(case)],[2,1])
        self.assertEqual(classify(case[:2],1,{2:-1},{},[]),"WRONG_SIDE")
        self.assertEqual(classify(case[:2],1,{4:1},{},[]),"LATE_THESIS")
        self.assertEqual(classify(case[:2],1,{2:1},{2:1},[]),"NATIVE_ENTRY_REFUSED_OR_UNFILLED")

    def test_matched_early_exit_attribution(self):
        hit = dict(decision=1, buy=1, sale=4, contract="CE", threshold=20, buy_paise=100)
        buy = dict(decision=1, arrival=1, side="BUY", lots=1, contract="CE", pid="one", premium=100, fees=1)
        sell = dict(arrival=3, side="SELL", lots=1, pid="one", premium=115, fees=1)
        self.assertEqual(classify([hit],1,{1:1},{1:1},[buy,sell]),"CLOSED_BEFORE_OBSERVED_TARGET")
        self.assertEqual(classify([hit],1,{1:1},{1:1},[buy,dict(sell,premium=125)]),
                         "CAPTURED_ON_NATIVE_TRANCHE")

    def test_packet_missing_or_inadequate_depth(self):
        q = SimpleNamespace(first=lambda *args:None)
        self.assertEqual(mark(q,1,3,5,"BUY",10),(None,None))
        q = SimpleNamespace(first=lambda *args:(7,0), arrays={7:{"recv":[4]}},walk=lambda *args:(0,None))
        self.assertEqual(mark(q,1,3,5,"BUY",10),(4,None))


if __name__ == "__main__":
    unittest.main()

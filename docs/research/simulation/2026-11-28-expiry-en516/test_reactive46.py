from dataclasses import replace
from unittest import TestCase

from dispatch46 import Cue, Depth, Fee, quantity, replay
from quotes46 import Quote, OPEN, LOT
from reactive46 import friction, trend_setup

FEE=Fee(2360,.0006,.0016)

def quote(k,elapsed,bid,ask,qty=65):
    return Quote(1,k,OPEN+elapsed,int(OPEN+elapsed),((bid,qty),) if bid else (),
                 ((ask,qty),) if ask else (),float(bid)/100)

class Tape:
    def __init__(self,rows):
        self.rows=rows
    def events(self,token,first,last):
        return (q for q in self.rows if q.token==token and first<=q.recv<last)
    def at(self,token,now):
        return next((q for q in reversed(self.rows) if q.token==token and q.recv<=now and now-q.exch<=2),None)

class ReplayTests(TestCase):
    def run_replay(self,rows,policy="dip",profile="one"):
        cue=Cue(1,OPEN+1,0,OPEN+1,"fixture",1010,5)
        return replay(Tape(rows),[cue],FEE,.25,policy,profile)

    def test_funded_causal_and_fees(self):
        rows=[quote(0,1,990,1000),quote(1,1.1,995,1000),quote(2,1.5,995,1005),
              quote(3,2.,1000,1010),quote(4,2.5,995,1000),quote(5,2.8,990,1000)]
        out=self.run_replay(rows)
        buy,sell=out["orders"]
        self.assertEqual([buy["packet"],sell["packet"]],[2,5])
        self.assertEqual(sell["reason"],"BID_DIP")
        self.assertEqual(out["realized_net"],sell["premium"]-buy["premium"]-buy["fees"]-sell["fees"])
        self.assertLess(out["realized_net"],0)

    def test_no_buy_above_limit_or_at_decision(self):
        out=self.run_replay([quote(0,1,990,1000),quote(1,1.5,990,1020)])
        self.assertEqual(out["attempts"],{"ENTRY_NONFILL":1})
        self.assertEqual(out["final_risk"]["used"],0)

    def test_missing_exit_remains_open_and_fully_reserved(self):
        out=self.run_replay([quote(0,1,990,1000),quote(1,1.5,990,1005),quote(2,481.8,0,200)])
        self.assertEqual(out["open_lots"],1)
        self.assertEqual(out["realized_net"],0)
        self.assertGreater(out["final_risk"]["open_cost"],65_000)
        self.assertLess(out["confirmed_cash_delta"],0)

    def test_unchanged_depth_retains_debit_when_other_level_changes(self):
        depth=Depth()
        first=replace(quote(0,1,990,1000),ask=((1000,65),(1005,65)))
        repeat=replace(quote(1,2,990,1000),ask=((1000,65),(1005,130)))
        self.assertEqual(depth.walk(first,True,65,1000,commit=True),[(1000,65)])
        self.assertEqual(depth.walk(repeat,True,65,1000,commit=True),[])
        restored=replace(repeat,packet=2,ask=((1000,130),))
        self.assertEqual(depth.walk(restored,True,130,1000,commit=True),[(1000,130)])

    def test_budget_quantity_has_no_three_lot_clamp(self):
        q=quote(0,1,495,500,1300)
        self.assertGreater(quantity(q,505,FEE,1_000_000,"maximum"),3)
        pricey=quote(0,1,5995,6000,650)
        self.assertEqual(quantity(pricey,6000,FEE,1_000_000,"maximum"),2)
        self.assertGreater(FEE.reserve(6000),250_000)

    def test_efficiency_quantity_declines_when_capacity_missing(self):
        q=quote(0,1,495,500,65)
        self.assertGreater(friction(q,FEE),5)
        self.assertEqual(quantity(q,505,FEE,1_000_000,"efficient"),0)

    def test_identical_prefix_first_dip_same_decision(self):
        base=[quote(0,1,990,1000),quote(1,2,990,1005),quote(2,3,1100,1110),
              quote(3,4,1095,1100),quote(4,4.5,1090,1100)]
        up=self.run_replay(base+[quote(5,20,2000,2010)])
        down=self.run_replay(base+[quote(5,20,100,110)])
        self.assertEqual(up["orders"],down["orders"])
        self.assertEqual(up["orders"][1]["decision"],OPEN+4)

    def test_native_wall_clock_trend_threshold(self):
        bars=[{"s":[p,p+.5,p-.5,p]} for p in range(100,112)]
        self.assertEqual(trend_setup(bars),(1,111.875))
        self.assertIsNone(trend_setup([{"s":[10,11,9,10]}]*12))

"""Known-answer assertions on clocks, matching, wallet and chronological selection."""
from dataclasses import replace
from types import SimpleNamespace
import unittest
import numpy as np

from pipeline43 import (
    CLOCKS, DELAYS, FIXED, FLOOR, MAX_RISK, OPENING, LOT, TICK,
    book, dispatch, episode, fee, gross, outcome, picks, predict, select, sim_data,
)


class PipelineTests(unittest.TestCase):
    def test_all_paths_and_independent_cash(self):
        clock=CLOCKS[0]
        for delay in DELAYS:
            ep=episode(clock,1,5000,25000)
            fill=outcome(ep,delay)
            a,b=fill.buy,fill.sell
            self.assertEqual((a.receipt,b.receipt),(clock+delay+1,clock+1200+delay+1))
            independently=b.bid*LOT-a.ask*LOT-2*FIXED-int(a.ask*LOT*.0005+.5)-int(b.bid*LOT*.0018+.5)
            self.assertEqual(fill.net,independently)
            self.assertEqual(dispatch([ep],delay,OPENING,OPENING-FLOOR,audit=True),(independently,1,0))
            none=episode(clock,1,5000,25000,False)
            lost=episode(clock,1,5000,25000,True,False)
            self.assertEqual(dispatch([none],delay,OPENING,MAX_RISK,audit=True),(0,0,0))
            self.assertEqual(dispatch([lost,ep],delay,OPENING,MAX_RISK,audit=True),
                             (-a.ask*LOT-fee(a.ask,True),1,1))

    def test_causality_and_quantity_cache(self):
        ep=episode(CLOCKS[0],-1,5000,7000)
        base=outcome(ep,0)
        bigger=outcome(ep,0,lots=2)
        self.assertEqual((base.buy,base.sell),(bigger.buy,bigger.sell))
        self.assertLess(base.net,bigger.net)
        self.assertEqual(outcome(ep,0,lots=3).status,"NONFILL")
        future=replace(ep,quotes=ep.quotes[:-2])
        self.assertEqual(outcome(future,0).buy,base.buy)
        self.assertEqual(outcome(future,0).status,"UNRESOLVED")
        self.assertEqual(ep.contract,"PLANTED-PE")
        shifted=replace(ep,quotes=ep.quotes[:-2]+tuple(replace(q,bid=q.bid-TICK) for q in ep.quotes[-2:]))
        self.assertEqual(outcome(shifted,0).buy,base.buy)
        self.assertNotEqual(outcome(shifted,0).net,base.net)
        capped=replace(ep,limit=5000)
        self.assertEqual(outcome(capped,1).status,"NONFILL")
        self.assertEqual(outcome(capped,0).status,"SOLD")
        self.assertEqual(outcome(capped,2).status,"NONFILL")
        different=replace(ep,contract="other")
        outcome.cache_clear()
        outcome(ep,0)
        outcome(different,0)
        self.assertEqual(outcome.cache_info().misses,2)

    def test_selector_exact_match(self):
        rng=np.random.default_rng(43)
        for _ in range(30):
            est=rng.integers(-3,8,(5,5,2,2))
            comparison=rng.integers(-3,8,(5,5,2,2))
            rows=[SimpleNamespace(index="P",date=d,action=SimpleNamespace(bar=c,side=s))
                  for d in range(5) for c in range(5) for s in (-1,1)]
            for ctrl in (comparison,None):
                selected=select(rows,est.reshape(-1,2),None if ctrl is None else ctrl.reshape(-1,2))
                vector=picks(est,ctrl).ravel()
                self.assertEqual(selected,[2*i+v for i,v in enumerate(vector) if v>=0])

    def test_fit_and_offset_ignore_gate_and_future(self):
        x,prices,goals,y=sim_data(np.random.default_rng(43),"MODERATE",200)
        support=np.ones(200,dtype=bool)
        pre=predict(x,y,support,45,0)
        altered=y.copy()
        altered[35:]+=123456
        post=predict(x,altered,support,45,0)
        np.testing.assert_array_equal(pre,post)
        np.testing.assert_array_equal(pre,predict(x[:50],y[:50],support[:50],45,0))
        support[:30:4]=False
        self.assertIsNone(predict(x,y,support,45,0))

    def test_primary_fee_and_two_lot_admission(self):
        ep=episode(CLOCKS[0],1,5000,25000)
        require=gross(ep.limit)+fee(ep.limit,True)+FIXED
        self.assertEqual(dispatch([ep],0,OPENING,require-1),(0,0,0))
        self.assertEqual(dispatch([ep],0,OPENING,require)[1],1)

    def test_true_net_translates_through_book(self):
        x,prices,goals,y=sim_data(np.random.default_rng(43),"RARE",12)
        chosen=(x[:,:,:,0]>0).argmax(axis=-1)
        result=book(chosen,prices,goals,audit=True)
        selected=np.take_along_axis(y,chosen[:,:,None,None],axis=2).squeeze(axis=2)
        np.testing.assert_array_equal(result[:,:,0],selected.sum(axis=1))
        np.testing.assert_array_equal(result[:,:,1],5)


if __name__=="__main__":
    unittest.main()

"""Targeted regressions around new schemas, clocks, inference and joint risk."""
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
import unittest

import numpy as np
from native44 import KEY_COLUMNS, STEP, parse, schema, insert, window
from inference44 import e_logs, sign_p, utility
from learning44 import masks, prior_prediction
from intent44 import response
from portfolio44 import shared
from quote44 import ReceivedAdapter


class Native(unittest.TestCase):
    def setUp(self):
        self.path = Path("NIFTY-2026-02-10-ATM-10second.csv")
        self.base = dict(expiry="2026-02-10", opt="CE", strike="25400",
                         datetime_ist="2026-02-10 13:00:00", open="10", high="11",
                         low="9", close="10", volume="65", oi="150", source_seconds="10",
                         missing_source_seconds="0", invalid_volume_source_seconds="0")

    def bar(self, **kwargs):
        row = self.base | kwargs
        return parse(row, schema(row), self.path, "a"*64, 7)

    def test_observed_schemas_are_identical(self):
        prior = self.base.copy()
        prior["option"] = prior.pop("opt")
        prior["open_interest"] = prior.pop("oi")
        prior["observed_source_seconds"] = prior.pop("source_seconds")
        self.assertEqual(parse(prior, schema(prior), self.path, "a"*64, 7), self.bar())
        self.assertIsNone(schema(KEY_COLUMNS))

    def test_wrong_identity_and_clock_are_rejected(self):
        for values in (dict(opt="P"), dict(expiry="2026-02-11"),
                       dict(datetime_ist="2026-02-10T13:00:00+00:00"), dict(underlying="SENSEX")):
            with self.subTest(values=values), self.assertRaises(ValueError):
                self.bar(**values)

    def test_conflicting_duplicate_stays_rejected(self):
        bars, rejected = {}, set()
        first = self.bar()
        for b in [first, first, self.bar(volume="130"), first]:
            insert(bars, rejected, b)
        self.assertEqual(len(rejected), 1)
        self.assertFalse(bars)

    def test_completed_interval_boundary_and_tail(self):
        a = self.bar()
        b = self.bar(datetime_ist="2026-02-10 13:00:10", source_seconds="9", missing_source_seconds="1")
        self.assertEqual(a.end-a.start, STEP)
        self.assertTrue(a.complete)
        self.assertFalse(b.complete)
        self.assertEqual(window({(v.key,v.start): v for v in (a,b)},a.key,a.start,a.start+3*STEP),
                         dict(expected=3,present=2,complete=1,complete_positive=1))


class Inference(unittest.TestCase):
    def test_exact_sign_enumeration_small_cadence(self):
        self.assertEqual(sign_p(np.full((1,4), 1.))[0], 1/16)
        self.assertEqual(sign_p(np.full((1,4), -1.))[0], 1.)

    def test_log_space_and_bounds(self):
        self.assertTrue(np.isfinite(e_logs(np.full(1200,1e300))).all())
        self.assertTrue(np.all(e_logs(np.zeros(20)) == 0))
        with self.assertRaises(ValueError):
            e_logs([-1.001])
        self.assertEqual(utility([-1,0,1]).tolist(),[-1,0,.5])

    def test_outcomes_after_prior_offset_never_change_prediction(self):
        rng=np.random.default_rng(42)
        data=rng.choice((-1.,1.),(80,5,2,4))
        y=20000*data[:,:,:,:2]
        t=np.ones(80,dtype=bool)
        domain, support=masks(t)
        fit=prior_prediction(data,y,support["MATCHED_OPPORTUNITIES"],domain,60,"MATCHED_OPPORTUNITIES")
        bumped=y.copy()
        bumped[50:]+=1e10
        same=prior_prediction(data,bumped,support["MATCHED_OPPORTUNITIES"],domain,60,"MATCHED_OPPORTUNITIES")
        for x,z in zip(fit,same,strict=True):
            np.testing.assert_array_equal(x,z)


class Expression(unittest.TestCase):
    def test_response_only_uses_earlier_prices(self):
        close=np.arange(25.)+100.
        q=np.zeros((25,1,5))
        q[:,0,3]=2*close
        t=SimpleNamespace(close=close, q=q, minute=np.arange(25), n=25)
        self.assertEqual(response(t,22,0,1),2)
        t.q[22,0,3]=1e20
        self.assertEqual(response(t,22,0,1),2)
        self.assertIsNone(response(t,22,0,-1))


class Received(unittest.TestCase):
    def adapter(self):
        a=object.__new__(ReceivedAdapter)
        q=dict(token=1,recv=np.array([10.,11.1,12.1,12.2,20.]),
               exch=np.array([9.,0.,12.,12.,20.]),registered=10.1,
               ap=np.array([[10.],[10.],[12.],[10.],[10.]]),aq=np.full((5,1),65),
               bp=np.full((5,1),9.9),bq=np.full((5,1),65))
        a.arrays={1:q}
        a.mapping={2:1}
        a.lot=65
        return a

    def test_fresh_availability_and_registration(self):
        a=self.adapter()
        self.assertIsNone(a.first(2,10.0,12.0))
        self.assertEqual(list(a.segment(2,10,12.15)),[(1,2)])
        self.assertTrue(a.marketable((1,3),10.))
        self.assertFalse(a.marketable((1,2),10.))
        self.assertIsNone(a.first(3,10,22))

    def test_depth_is_consumed_once(self):
        a=self.adapter()
        debits={}
        self.assertEqual(a.walk(a.arrays[1],3,"BUY",1,10.,debits),(1,10.))
        self.assertEqual(a.walk(a.arrays[1],3,"BUY",1,10.,debits),(0,None))

    def test_one_refresh_must_wait_and_preserve_ceiling(self):
        a=self.adapter()
        a.mode="ONE_REFRESH_SOURCE_CEILING"
        a.delay=.5
        a.now=lambda i: i
        a.arrays[1]["recv"][3]=13.2
        a.arrays[1]["exch"][3]=13.
        order={"decided":11., "plan":{"j":2,"limit":10.}}
        self.assertEqual(a.buy_ready(12.15,order),"WAIT")
        self.assertEqual(a.buy_ready(13.3,order),"READY")
        self.assertEqual(a.current[2],(1,3))
        order["plan"]["limit"]=9.5
        self.assertEqual(a.buy_ready(13.3,order),"DROP")


class Portfolio(unittest.TestCase):
    def test_two_slots_one_cash_and_fifo(self):
        spec=SimpleNamespace(order=1.,exchange="NFO")
        a=[(1,"buy_intent","B1","C0",1,40_000),(2,"buy_fill","B1",1,35_000,100),
           (3,"sell_intent","S1","C0",1),(3,"sell_fill","S1",1,50_000,0,100)]
        b=[(1,"buy_intent","B1","C0",1,40_000),(2,"buy_fill","B1",1,35_000,100),
           (2,"sell_intent","S1","C0",1),(2,"sell_fill","S1",1,25_000,0,100)]
        cash, quarantine,risk,events=shared(300_000,85_000,spec,[("B",a),("L",b)])
        self.assertEqual(cash,304_600)
        self.assertEqual(quarantine,14_800)
        self.assertEqual(risk,80_200)
        self.assertEqual(len(events),8)
        with self.assertRaises(ValueError):
            shared(300_000,80_100,spec,[("B",a),("L",b)])


if __name__=="__main__":
    unittest.main()

"""Separate causal source clock from unchanged native option management."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from .test_bars import breeze_fixture
from .bars import BarTape
from .bar_replay import BarRules, bar_cues, simulate
from .engine import Intent, Settings
from .audit import audit_bars


class EntryClockTest(TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tape = BarTape(breeze_fixture(Path(self.tmp.name)/'data.sqlite',native=60))
        self.cfg = Settings(.25,hold=30,ttl=120,cooldown=0)
        self.rules = BarRules(60,1)

    @staticmethod
    def enter(clock,limit=200):
        def callback(view):
            if view.clock == clock:
                token = next(iter(view.options))
                assert view.latest(token).end <= clock
                return Intent(token,limit,'external-native-source')
        return callback

    def test_subminute_cue_uses_old_mark_and_later_minute_open(self):
        seen=[]
        fn=self.enter(131)
        def callback(view):
            intent=fn(view)
            if intent:seen.append(view.latest(intent.token).end)
            return intent
        row=simulate(self.tape,self.cfg,self.rules,callback,period=60,entry_period=10,entry_phase=1)
        self.assertEqual(seen,[120])
        self.assertEqual(row['orders'][0]['decision'],131)
        self.assertEqual(row['orders'][0]['proxy_open'],180)
        audit_bars(self.tape,self.cfg,self.rules,row)

    def test_opt_in_does_not_change_old_defaults(self):
        a=simulate(self.tape,self.cfg,self.rules,self.enter(120),period=60)
        b=simulate(self.tape,self.cfg,self.rules,self.enter(120),period=60,entry_period=60,entry_phase=0)
        self.assertEqual(a,b)

    def test_default_still_rejects_upsampled_decisions(self):
        with self.assertRaises(ValueError):
            list(bar_cues(self.tape,self.enter(131),self.rules,period=10))
        with self.assertRaises(ValueError):
            simulate(self.tape,self.cfg,self.rules,self.enter(131),period=10,entry_period=10)

    def test_nonfill_remains_nonfill(self):
        row=simulate(self.tape,self.cfg,self.rules,self.enter(131,5),period=60,entry_period=10,entry_phase=1)
        self.assertEqual(row['orders'],[])
        audit_bars(self.tape,self.cfg,self.rules,row)

    def test_invalid_source_clocks_rejected(self):
        for n,p in ((0,0),(-1,0),(True,0),(10,10),(10,-1)):
            with self.assertRaises(ValueError):
                simulate(self.tape,self.cfg,self.rules,self.enter(131),period=60,entry_period=n,entry_phase=p)
        with self.assertRaises(ValueError):
            simulate(self.tape,self.cfg,self.rules,self.enter(131),period=60,entry_phase=1)

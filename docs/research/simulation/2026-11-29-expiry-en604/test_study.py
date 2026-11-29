"""Causal episode fixtures, no market outcomes used."""
from unittest import TestCase
import phase605 as P

T = P.OPEN


def cue(at, phase, side, spot=100):
    return (T+at, phase, side, spot, T+at-1)


class PhaseTest(TestCase):
    def test_two_distinct_phases_available_only_later(self):
        events = [cue(1,0,1), cue(11,10,1)]
        self.assertEqual(P.machine(events[:1],2), [])
        got = P.machine(events,2)
        self.assertEqual([(r['clock'],r['phases']) for r in got], [(T+11,[0,10])])

    def test_repeated_same_phase_is_not_confirmation(self):
        self.assertEqual(P.machine([cue(1,0,1),cue(11,0,1)],2), [])

    def test_opposite_support_cancels(self):
        self.assertEqual(P.machine([cue(1,0,1),cue(11,10,-1),cue(21,20,1)],2), [])

    def test_future_confirmation_cannot_extend_episode(self):
        self.assertEqual(P.machine([cue(1,0,1),cue(61,10,1)],2), [])

    def test_new_verdict_replaces_old_vote(self):
        self.assertEqual(P.machine([cue(1,0,1),cue(6,0,0),cue(11,10,1)],2), [])

    def test_one_cue_per_episode(self):
        events=[cue(1,0,1),cue(11,10,1),cue(21,20,1)]
        self.assertEqual(len(P.machine(events,1)),1)
        self.assertEqual(len(P.machine(events,2)),1)

    def test_unknown_is_not_valid_quiet(self):
        events=[cue(1,0,1),cue(11,10,-1)]
        events += [cue(80+p,p,None) for p in (0,10,20,30,40,50)]
        events += [cue(160,0,1),cue(170,10,1)]
        self.assertEqual(P.machine(sorted(events),2),[])

    def test_no_entries_at_or_after_end(self):
        e=(P.END,0,1,100,P.END-1)
        self.assertEqual(P.machine([e],1),[])

    def test_prefix_has_no_future_cluster_vote(self):
        events=[cue(1,0,1),cue(11,10,1),cue(21,20,1)]
        for n in range(1,31):
            short=P.machine([e for e in events if e[0]<T+n],2,stop=T+n)
            full=[e for e in P.machine(events,2) if e['clock']<T+n]
            self.assertEqual(short,full)


class ScorePathTest(TestCase):
    def fixture(self,stable=False,unresolved=False):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from dataclasses import replace
        import sqlite3
        from contextlib import closing
        from docs.research.simulation.expiry_replay.test_bars import breeze_fixture
        from docs.research.simulation.expiry_replay.bars import BarTape
        from docs.research.simulation.expiry_replay.evidence import File
        import study604 as S
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        path=Path(tmp.name)/'case.sqlite'
        spec=breeze_fixture(path,native=60,volume_end=181 if unresolved else 300)
        if stable:
            with closing(sqlite3.connect(path)) as c, c:
                c.execute("update candles set open=1.05,high=1.05,low=1.05,close=1.05 where kind='option'")
            spec=replace(spec,database=File(path,S.digest(path)))
        return BarTape(spec)

    def run_case(self,stable=False,unresolved=False,profile='CROSS_OPEN'):
        from money606 import entry
        from docs.research.simulation.expiry_replay.bar_replay import BarRules,simulate
        from docs.research.simulation.expiry_replay.engine import Settings
        from docs.research.simulation.expiry_replay.audit import audit_bars
        tape=self.fixture(stable,unresolved)
        cue=dict(clock=131,side=1,strike=100,spot=99)
        cfg=Settings(.25,ttl=60,hold=30,cooldown=0)
        rules=BarRules(60,1)
        book=simulate(tape,cfg,rules,entry(tape,profile,[cue]),period=60,entry_period=10,entry_phase=1)
        audit_bars(tape,cfg,rules,book)
        return book

    def test_forced_cross_funded_and_sold(self):
        self.assertEqual(len(self.run_case(stable=True)['orders']),2)

    def test_phased_entry_full_dispatch(self):
        self.assertEqual(len(self.run_case(stable=True,profile='PHASE2')['orders']),2)

    def test_nonfill_does_not_become_filled(self):
        book=self.run_case()
        self.assertEqual(book['orders'],[])
        self.assertEqual(book['trace'][0]['result'],'NONFILL')

    def test_no_exit_keeps_inventory_and_risk(self):
        book=self.run_case(stable=True,unresolved=True)
        self.assertEqual(book['open_lots'],1)
        self.assertGreater(book['final_risk']['used'],0)


if __name__ == '__main__':
    import unittest
    unittest.main()

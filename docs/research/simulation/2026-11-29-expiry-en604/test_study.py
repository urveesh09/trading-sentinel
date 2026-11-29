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


if __name__ == '__main__':
    import unittest
    unittest.main()

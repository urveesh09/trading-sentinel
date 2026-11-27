"""Calibrations count matured events and distinguish support from economics."""
import unittest
import numpy as np

from gates43 import gate, path, p_pair


class GateTests(unittest.TestCase):
    def test_support_and_loss(self):
        net=np.zeros((150,2),dtype=int)
        net[::12]=120
        campaigns=(net!=0).astype(int)
        funded=campaigns>0
        unresolved=np.zeros_like(funded)
        self.assertEqual(gate("CALENDAR_10",80,net,funded,campaigns,unresolved)["reason"],"INSUFFICIENT_SUPPORT")
        self.assertEqual(gate("EVENT_10",108,net,funded,campaigns,unresolved)["reason"],"INSUFFICIENT_SUPPORT")
        good=gate("EVENT_5",80,net,funded,campaigns,unresolved)
        self.assertEqual(good["reason"],"ELIGIBLE")
        self.assertEqual(good["first"],0)
        net[48]=-600
        self.assertEqual(gate("EVENT_5",80,net,funded,campaigns,unresolved)["reason"],"ECONOMIC_REJECT")
        net[48]=120
        unresolved[48]=True
        self.assertEqual(gate("EVENT_5",80,net,funded,campaigns,unresolved)["reason"],"UNRESOLVED")

    def test_event_closes_after_previous_day(self):
        net=np.ones((150,2),dtype=int)
        fa=net>0
        empty=np.zeros_like(fa)
        before=path(net,fa,net,empty)
        net[100:]=-1000
        after=path(net,fa,np.ones_like(net),empty)
        for case in before:
            self.assertEqual(before[case]["windows"][100],after[case]["windows"][100])

    def test_exact_joint_event_rank(self):
        self.assertEqual(p_pair(np.ones((5,2))),1/32)
        self.assertEqual(p_pair(np.zeros((5,2))),1)
        self.assertEqual(p_pair(np.full((5,2), 4_000_000, dtype=np.int32)),1/32)

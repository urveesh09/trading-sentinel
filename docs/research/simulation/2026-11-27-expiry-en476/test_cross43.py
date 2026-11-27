"""Exact quantity sizing and management binding controls."""
import unittest

from cross43 import binding, contribution, exact_two


class CrossTests(unittest.TestCase):
    def test_quantity_and_binding(self):
        self.assertEqual([exact_two(a) for a in range(5)],[0,0,2,2,2])
        for source in ("B","P21"):
            config, original, b = binding(source,"B")
            _, _, p = binding(source,"P21")
            self.assertEqual(config.context,source)
            self.assertEqual(b["r30"]["exit"],"FIRST_TRUE")
            self.assertNotIn("r30",p)
            self.assertEqual(original.get("entry22"),b.get("entry22"))
            self.assertEqual(original.get("limit26"),p.get("limit26"))
            self.assertFalse(b["add"])
            self.assertFalse(p["add"])

    def test_paired_decomposition_keeps_negative_exclusives(self):
        buy=dict(side="BUY",decision_i=1,i=2,contract="CE",units=130,price=10,
                 lots=2,premium=130000,fee=1000,gid="A",fees=1000)
        sale=dict(buy,side="SELL",i=3,premium=150000)
        a=dict(net=18000,orders=[buy,sale])
        b=dict(net=0,orders=[])
        actual=contribution(a,b)
        self.assertEqual(actual["old_only"],1)
        self.assertEqual(actual["old_only_net"],18000)

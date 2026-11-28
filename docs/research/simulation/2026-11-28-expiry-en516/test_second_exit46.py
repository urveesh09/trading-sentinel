from unittest import TestCase
from dispatch46 import Fee
from second_exit46 import path

class ExitTest(TestCase):
    def setUp(self):
        self.order=dict(i=285,premium=65000,fees=2400,units=65)
        self.time=(556+285)*60
        self.fee=Fee(2360,.0004,.002)

    def test_no_same_second_execution(self):
        t=self.time
        result=path([(t+1,10,9,3,500),(t+3,6,5,6,500),(t+4,5,5,5,500)],
                    self.order,"second","ordinary","raw_units",self.fee,lambda x:.05)
        self.assertEqual(result["reason"],"NET_STOP")
        self.assertEqual(result["decision"],t+3)
        self.assertEqual(result["exit"]["interval_start"],t+4)

    def test_unavailable_sale_is_unresolved(self):
        result=path([],self.order,"second","adverse","raw_units",self.fee,lambda x:.05)
        self.assertTrue(result["unresolved"])
        self.assertIsNone(result["net"])

    def test_two_breaches_are_needed(self):
        t=self.time
        rows=[(t+1,10,3,3,500),(t+2,9,8,8,500),(t+4,6,5,6,500)]
        result=path(rows,self.order,"confirmed_second","ordinary","raw_units",self.fee,lambda x:.05)
        self.assertEqual(result["reason"],"TIME")
        self.assertTrue(result["unresolved"])

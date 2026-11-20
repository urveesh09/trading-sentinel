import unittest
from evaluate12_v2 import supported_changes

class Counter(unittest.TestCase):
    def test_supported_cash_is_a_real_changed_decision(self):
        original=[dict(day='a',parents=[dict(entry_i=2,net=1)])]
        cash=[dict(day='a',parents=[])]
        self.assertEqual(supported_changes(cash,original,{'a':{'ready':True}}),1)
        self.assertEqual(supported_changes(cash,original,{'a':{'ready':False}}),0)
    def test_unchanged_bank_is_not_learning(self):
        ds=[dict(day='a',parents=[dict(entry_i=2,net=1)])]
        self.assertEqual(supported_changes(ds,ds,{'a':{'ready':True}}),0)

if __name__=='__main__':unittest.main()

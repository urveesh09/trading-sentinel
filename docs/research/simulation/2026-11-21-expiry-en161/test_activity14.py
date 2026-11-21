import unittest
from types import SimpleNamespace
from activity14 import active

class Activity(unittest.TestCase):
    def test_armed_state_native_stop_counts(self):self.assertTrue(active(SimpleNamespace(family='EN163'),dict(armed14=True,mechanisms14=[])))
    def test_native_replacement_exit_counts(self):self.assertTrue(active(SimpleNamespace(family='EN169'),dict(meta14={'replacement14':True})))
    def test_unarmed_native_exit_does_not_count(self):self.assertFalse(active(SimpleNamespace(family='EN163'),dict(armed14=False,mechanisms14=[])))
    def test_decision_state_counts(self):self.assertTrue(active(SimpleNamespace(family='EN168'),dict(model_decided14=True)))

if __name__=='__main__':unittest.main()

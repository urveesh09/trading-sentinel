from copy import deepcopy
from dataclasses import replace
import unittest
import audit14 as A
import prefix14 as P
R=A.R
import test13 as T
import numpy as np

class Cache(unittest.TestCase):
    def test_wrong_length_stale_signal_evicted(self):
        t=T.tape();r=R.E.L7.E032;cache=R.E.L4.M.L.CACHE
        key=(id(t),*(getattr(r,k) for k in ('setup','look','efficiency','stretch','start','end','confirmation')))
        cache[key]=np.ones(t.n+30,dtype=np.int8)
        a=P.signal_for_prefix(t,r)
        self.assertEqual(len(a),t.n);self.assertNotIn(key,cache)
    def test_unrelated_cache_preserved(self):
        t=T.tape();cache=R.E.L4.M.L.CACHE;key=(-123456,'audit');sentinel=np.array([7]);cache[key]=sentinel
        P.signal_for_prefix(t,R.E.L7.E032);self.assertIs(cache.pop(key),sentinel)
    def test_exception_cleans_scope(self):
        t=T.tape();key=(id(t),'error');cache=R.E.L4.M.L.CACHE
        with self.assertRaises(RuntimeError):
            with P.ephemeral_signal_scope(t):cache[key]=np.array([1]);raise RuntimeError('test')
        self.assertNotIn(key,cache)
    def test_partial_prefix_future_mutation_no_effect(self):
        a=T.tape();b=deepcopy(a);i=230;b.x[i+1:]*=100;b.f[i+1:]*=.1;b.q[i+1:,:,:4]*=4
        at=a.now[i]
        self.assertEqual(P.direction(a,i,at,a.x[i],a.f[i],a.q[i],'S'),P.direction(b,i,at,b.x[i],b.f[i],b.q[i],'S'))

class PositiveControls(unittest.TestCase):
    def test_both_sides_can_capture_hero_in_same_engine(self):
        from mechanics14 import positive_control
        for d in (1,-1):self.assertGreater(positive_control(d,True)['result']['cashout_multiple'],10)
    def test_banker_exits_before_later_hero(self):
        from mechanics14 import positive_control
        for d in (1,-1):self.assertLess(positive_control(d,False)['result']['cashout_multiple'],3)
    def test_oracle_never_sells_before_entry(self):
        t=T.tape();o=A.opportunity(t,2500)
        if o['best']:self.assertGreater(o['best']['exit_i'],o['best']['entry_i'])

if __name__=='__main__':unittest.main()

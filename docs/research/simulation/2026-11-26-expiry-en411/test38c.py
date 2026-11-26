"""Versioned exact planned-quantity regression plus the complete V2 mechanics suite."""
from copy import deepcopy
import sys
import unittest
import round38c as V
import test38
import test38b


class EffectiveQuantity(unittest.TestCase):
    def test_fee_cap_uses_effective_no_chase_limit(self):
        test38.Mechanics.setUpClass()
        fixture=test38.Mechanics()
        t,pm=fixture.fixture();i=fixture.k;p=deepcopy(pm[i]);j=p['j']
        t.q[i,j]=[7.,7.,7.,7.,100000.]
        p['limit']=7.6
        c=V.Q.REG['EN412:0001'];s=V.Q.settings(c)
        st=dict(settings=s,bank=V.Q.E.R.create(3000000,1000000),trace=[])
        with V.Q.P.scope(t,s,V.Q.L.B):
            preview=V.Q.E.entry_plan(t,i,deepcopy(p),s)
            V.fee_cap(t,i,st,p,s,250000,c.x)
        z=st['trace'][-1];sp=V.Q.R.L4.spec_of(t)
        self.assertLess(z['limit'],p['limit'])
        self.assertEqual(z['limit'],preview['limit'])
        n=V.Q.E.R.fit(sp,preview['limit'],250000,3000000)
        raw_n=V.Q.E.R.fit(sp,p['limit'],250000,3000000)
        self.assertNotEqual(n,raw_n)
        self.assertEqual(z['base_lots'],min(n,z['capacity']))
        self.assertEqual(p['limit'],7.6)


if __name__=='__main__':
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(test38.Mechanics),
                             unittest.defaultTestLoader.loadTestsFromTestCase(test38b.Binding),
                             unittest.defaultTestLoader.loadTestsFromTestCase(EffectiveQuantity)])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful():
        V.Q.atomic(V.Q.HERE/'tests-v3.json',dict(status='PASS',tests=result.testsRun,
            sources={n:V.Q.sha(V.Q.HERE/n) for n in ('round38c.py','run38c.py','test38c.py','verify38c.py','report38c.py')}))
    sys.exit(0 if result.wasSuccessful() else 1)

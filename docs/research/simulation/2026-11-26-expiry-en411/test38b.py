"""The unchanged mechanics suite plus actual source-binding regression."""
import sys
import unittest
import round38b as V
import test38


class Binding(unittest.TestCase):
    def test_effective_trend_parameters_change_events(self):
        different=False
        for t in V.Q.Run.books()['NIFTY']:
            a=V.source(t,V.Q.REG['EN411:0001'])
            b=V.source(t,V.Q.REG['EN411:0004'])
            if set(a)!=set(b):different=True;break
        self.assertTrue(different)


if __name__=='__main__':
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(test38.Mechanics),
                             unittest.defaultTestLoader.loadTestsFromTestCase(Binding)])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful():
        V.Q.atomic(V.Q.HERE/'tests-v2.json',dict(status='PASS',tests=result.testsRun,
          sources={n:V.Q.sha(V.Q.HERE/n) for n in ('round38b.py','run38b.py','test38b.py','verify38b.py','report38b.py')}))
    sys.exit(0 if result.wasSuccessful() else 1)

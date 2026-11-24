"""Before-score tests on real tapes: money, causal prefixes, restarts and detector ownership."""
import sys,time,unittest
import run28 as Q
import families28 as F
import signals28 as S
import engine27 as E
import test25 as T
BOOKS=None
def books():
    global BOOKS
    if BOOKS is None:BOOKS=Q.load()
    return BOOKS
class Checks(unittest.TestCase):
    def test_registry(self):self.assertEqual(sum(c.kind=='CELL' for c in Q.REG.values()),28)
    def test_correction_profile(self):
        for c in Q.REG.values():
            if c.family==292:self.assertEqual(F.settings(c)['entry22']['exit'],'LEASE')
    def test_correct_comparator(self):self.assertEqual(F.settings(Q.REG['REF28:S60L'])['entry22']['exit'],'LEASE')
    def test_cash_risk_and_initial_cap(self):
        for n in range(294,299):
            c=F.central(n)
            for t in books()['NIFTY'][::25]:
                z=Q.day(t,c);b=z['bank'];cash=b['opening']
                for e in b['events']:cash+=(1 if e['side']=='SELL' else -1)*e['premium']-e['fees']
                self.assertEqual(cash,b['cash']);self.assertLessEqual(b['max_committed'],b['budget']);self.assertGreaterEqual(cash,0)
    def test_future_prefix(self):
        for n in range(294,299):
            c=F.central(n);s=F.settings(c)
            for t in books()['NIFTY'][::60]:
                k=300;z=T.perturbed(t,k-1)
                a=Q.engine_run(t,c,s,F.signature(c),c.id,stop_at=k)
                b=Q.engine_run(z,c,s,F.signature(c),c.id,stop_at=k)
                self.assertEqual(E.encode(a),E.encode(b),(n,t.day))
    def test_restart(self):
        for n in range(294,299):
            c=F.central(n);s=F.settings(c);t=books()['NIFTY'][70]
            a=Q.engine_run(t,c,s,F.signature(c),c.id)
            p=Q.engine_run(t,c,s,F.signature(c),c.id,stop_at=300)
            b=Q.engine_run(t,c,s,F.signature(c),c.id,state=E.decode(E.encode(p['state'])))
            self.assertEqual(E.encode(a),E.encode(b))
    def test_strict_detector_retained(self):
        c=F.central(295)
        for t in books()['NIFTY'][::14]:
            strict=Q.V.V27.P23.planmap(t,F.settings(Q.REG['REF28:L']))
            out=Q.planmap(t,c);self.assertTrue(set(strict)<=set(out))
            for i in strict:self.assertEqual(out[i]['meta']['role28'],'STRICT')
    def test_add_disabled_control(self):
        for c in Q.REG.values():
            if c.control=='NO_ADD':self.assertNotIn('r25',F.settings(c))
    def test_gain_add_own_contract(self):
        c=F.central(298);seen=0
        for t in books()['NIFTY']:
            z=Q.day(t,c)
            for g in z['groups']:
                for p in g['positions'][1:]:self.assertEqual(p['lots'],1);self.assertEqual(p['j'],g['positions'][0]['j']);seen+=1
        self.assertGreater(seen,0)
def receipt():
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    Q.atomic(Q.HERE/'test28.json',dict(status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),utc=time.time()));assert r.wasSuccessful()
if __name__=='__main__':receipt()

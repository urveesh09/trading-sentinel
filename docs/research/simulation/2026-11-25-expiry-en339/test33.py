"""No financial totals printed. Real tapes,settings and stateful writer exercised."""
from copy import copy
import unittest
import numpy as np
import run33 as R


class Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.book=R.Q.minute_books();cls.t=R.Q.DATA.load('NIFTY','2026-11-09')

    def test_grid(self):
        self.assertEqual(len(R.OWN),19)
        for c in R.OWN.values():self.assertLessEqual(R.V.V.OLD.budget0(R.settings(c)),10000)

    def test_references_complete_day_records(self):
        for c in R.REG.values():
            if c.id in R.OWN:continue
            for t in (self.t,self.book['NIFTY'][20],self.book['SENSEX'][5]):
                if not R.S.native(t) and not R.F.minute_supported(c):continue
                for model in ('ordinary','adverse','catastrophe'):
                    self.assertEqual(R.day(t,c,model),R.Q.day(t,c,model))

    def test_intent_identity_and_lots(self):
        for cid in ('EN341:0001','EN341:0002','EN341:0003'):
            c=R.REG[cid];s=R.native_settings(c)
            a=R.S.planmap(self.t,R.mapped(c),s)
            b=R.S.planmap(self.t,R.Q.REG['REF32:EN319:0007'],R.Q.F.native_settings(R.Q.REG['REF32:EN319:0007']))
            self.assertEqual(a,b);d=R.day(self.t,c)
            self.assertTrue(all(g['original_lots']==1 for g in d['groups']))

    def test_future_fit_boundary(self):
        t=self.book['NIFTY'][100];i=180;j=0;z=copy(t);z.q=t.q.copy();z.close=t.close.copy()
        z.q[i+1:]+=100;z.close[i+1:]-=100
        for W in (10,30):
            for decay in ('ZERO','MIN_NEGATIVE'):self.assertEqual(R.response(t,i,j,W,decay),R.response(z,i,j,W,decay))

    def test_fit_independent_lstsq(self):
        t=self.book['NIFTY'][100];hits=0
        for i in range(80,200,10):
            for j in (10,15,20):
                for W in (10,30):
                    a=R.response(t,i,j,W,'MIN_NEGATIVE')
                    if a is None:continue
                    dx=np.diff(t.close[i-W-1:i]);dy=np.diff(t.q[i-W-1:i,j,3]);ok=np.isfinite(dx)&np.isfinite(dy);dx,dy=dx[ok],dy[ok]
                    b=np.linalg.lstsq(dx[:,None],dy,rcond=None)[0][0];sd=np.std(dx,ddof=1)
                    v=np.clip((t.close[i]-t.close[i-3])/3,-3*sd,3*sd)
                    self.assertAlmostEqual(a,2*(b*v+min(0,np.median(dy-b*dx))),places=8);hits+=1
        self.assertGreater(hits,0)

    def test_scopes_restore_on_exception(self):
        old=(R.S.response,R.H.entry)
        for cid in ('EN339:0001','EN342:0002'):
            try:
                with R.mechanism(R.REG[cid]):raise ValueError('test')
            except ValueError:pass
            self.assertEqual(old,(R.S.response,R.H.entry))

    def test_every_arm_actual_writer(self):
        for c in R.OWN.values():
            for model in ('ordinary','adverse','catastrophe'):
                for delay in (1,10):
                    d=R.day(self.t,c,model,budget=1250,arrival_seconds=delay)
                    R.V24.finance(self.t,d)
            if c.family in (339,343):
                for t in (self.book['NIFTY'][50],self.book['SENSEX'][5]):
                    for model in ('ordinary','adverse','catastrophe'):
                        d=R.day(t,c,model,budget=1250,entry_delay=1,sell_delay=1);R.V29.finance(t,d)

    def test_declared_aliases(self):
        aliases={'EN340:0002':'CTL32:335:STALL_ONLY','EN340:0004':'CTL32:335:HOLD_ONLY',
                 'EN342:0001':'EN331:0001','EN342:0003':'EN331:0003','EN343:0004':'REF32:EN319:0007'}
        for cid,old in aliases.items():
            for sc in ('ordinary','adverse','catastrophe'):
                a=R.day(self.t,R.REG[cid],sc);b=R.Q.day(self.t,R.Q.REG[old],sc)
                self.assertEqual(a['bank'],b['bank']);self.assertEqual(a['marks'],b['marks'])


if __name__=='__main__':
    z=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics))
    R.V.atomic(R.HERE/'test33.json',dict(status='PASS' if z.wasSuccessful() else 'FAIL',tests=z.testsRun,failures=len(z.failures),errors=len(z.errors)))
    raise SystemExit(not z.wasSuccessful())

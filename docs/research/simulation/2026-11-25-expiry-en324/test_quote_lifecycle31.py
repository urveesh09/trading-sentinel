"""Real-packet lifecycle invariants before quote financial scoring; no P&L output."""
import unittest,sys
import quote_run31 as Q

class Lifecycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z,cls.a=Q.run(.25,.02)
    def test_actual_receipt_arrival_age_and_recognition(self):
        fs=self.z['quote31']['fills'];self.assertGreater(len(fs),0)
        for f in fs:
            self.assertGreaterEqual(f['recv'],f['arrival']);self.assertLessEqual(f['recv'],f['arrival']+2)
            self.assertLessEqual(f['recv'],f['recognized']);self.assertTrue(0<=f['recv']-f['exch']<=2)
    def test_packet_depth_shared_and_conserved(self):
        for key,qty in self.z['quote31']['debits'].items():
            tok,k,side,j=key.split(':');a=self.a.arrays[int(tok)];q=a['aq' if side=='BUY' else 'bq'][int(k),int(j)]
            self.assertLessEqual(qty,q);self.assertGreaterEqual(qty,0)
    def test_budget_cash_and_original_limit(self):
        z=self.z;b=z['bank'];self.assertLessEqual(b['max_committed'],b['budget']);self.assertGreaterEqual(b['cash'],0)
        pm=self.a.plans()
        for g in z['groups']:
            p=g['positions'][0];self.assertLessEqual(p['entry'],pm[p['decision_i']]['limit'])
        self.assertLessEqual(len(z['groups']),2)
    def test_restart_pending_exit_and_fill(self):
        full=self.z
        cuts=sorted({e['i']+1 for e in full['trace'] if e['event'] in ('BUY_FILLED','EXIT_INTENT')})
        for k in cuts:
            a,_=Q.run(.25,.02,stop_at=k)
            b,_=Q.run(.25,.02,state=Q.E.decode(Q.E.encode(a['state'])))
            self.assertEqual(Q.E.encode(full),Q.E.encode(b))
    def test_no_exit_keeps_full_loss_reserved(self):
        z,_=Q.run(.25,.02,noexit=True)
        self.assertGreater(z['unresolved'],0);self.assertGreaterEqual(z['net'],-z['bank']['budget']/100)

if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Lifecycle))
    Q.Q.atomic(Q.P.HERE/'quote-lifecycle-tests31.json',dict(status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun))
    if not r.wasSuccessful():raise SystemExit(1)

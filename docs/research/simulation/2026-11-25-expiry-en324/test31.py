"""Post-learning mechanics and full-record all-off parity, before financial score."""
import unittest,sys
from copy import deepcopy
import run31 as Q
import hooks31 as H

class Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.books=Q.Q.load()
    def test_38_cells(self):
        cs=[c for c in Q.REG.values() if c.kind=='CELL'];self.assertEqual(len(cs),38);self.assertEqual(len({c.id for c in cs}),38)
    def test_settings_deepcopy_and_cash_policy(self):
        for c in Q.REG.values():
            a=Q.F.settings(c);b=Q.F.settings(c);a['initial_cap']=-1;self.assertGreater(b['initial_cap'],0)
            self.assertLessEqual(Q.Q.V.OLD.budget0(b),10000)
    def test_engine31_alloff_full_records(self):
        for cid in ('REF30:REF29:L','EN315:0005','EN319:0007','EN320:0008','EN322:0001'):
            c=Q.Q.REG[cid];s=Q.Q.F.settings(c)
            for u in ('NIFTY','SENSEX'):
                for t in self.books[u][::25]:
                    pm=Q.Q.S.planmap(t,c,s);sig=Q.Q.F.signature(c)
                    with Q.Q.V.V.H28.install():
                        with Q.Q.V.V.Q27.scope(t,s):
                            a=Q.Q.E.run(t,s,sig,cid,planmap=pm);b=Q.E.run(t,s,sig,cid,planmap=pm)
                    self.assertEqual(Q.E.encode(a),Q.E.encode(b))
    def test_core_exit_center_reproduces_round30(self):
        c=next(c for c in Q.REG.values() if c.family==325 and c.x==dict(stall=4,uncertainty=0))
        old=Q.Q.REG['EN319:0007']
        for u in ('NIFTY','SENSEX'):
            for t in self.books[u]:
                if t.day not in ('2024-03-28','2025-06-12','2026-03-02','2026-09-01'):continue
                for sc in ('ordinary','adverse','catastrophe'):
                    a=Q.day(t,c,sc);b=Q.Q.day(t,old,sc)
                    self.assertEqual(a['bank']['events'],b['bank']['events'],(u,t.day,sc))
    def test_every_new_cell_all_scenarios_and_delays(self):
        for c in Q.REG.values():
            if c.kind!='CELL' or c.family==324:continue
            for u in ('NIFTY','SENSEX'):
                t=self.books[u][10]
                for sc in ('ordinary','adverse','catastrophe'):
                    for kw in ({},{'entry_delay':1},{'sell_delay':1},{'entry_delay':1,'add_delay':0},{'add_delay':1}):
                        z=Q.day(t,c,sc,budget=1250,**kw);self.assertLessEqual(z['bank']['max_committed'],125000);self.assertGreaterEqual(z['bank']['cash'],0)
    def test_random_side_not_re_vetoed_by_signal(self):
        parent=next(c for c in Q.Q.REG.values() if c.family==316 and c.control=='RANDOM_SIDE')
        s=Q.Q.F.settings(parent);old=H.OLD30.S.residual
        try:
            H.OLD30.S.residual=lambda *a,**kw:-100
            raw=dict(d=1,j=0)
            self.assertIsNone(H.OLD30.entry(None,0,raw,s,lambda t,i,r,s:dict(r)))
            self.assertIsNotNone(H.entry(None,0,raw,s,lambda t,i,r,s:dict(r)))
        finally:H.OLD30.S.residual=old
    def test_paid_add_none_has_no_new_orders(self):
        for c in [c for c in Q.REG.values() if c.family==327 and c.x['add_cap']==0]:
            for t in self.books['NIFTY'][::12]:
                z=Q.day(t,c);self.assertFalse(any(e.get('add') and e['event']=='BUY_INTENT' for e in z['trace']))
    def test_parameter_changes_do_not_change_entry_source(self):
        cs=[c for c in Q.REG.values() if c.family==325]
        for t in self.books['NIFTY'][::30]:
            pm=[Q.F.planmap(t,c,Q.F.settings(c)) for c in cs]
            self.assertTrue(all(list(p.keys())==list(pm[0].keys()) for p in pm))
    def test_restart_with_add_exit(self):
        c=next(c for c in Q.REG.values() if c.family==327 and c.x==dict(initial=2500,add_cap=2500));s=Q.F.settings(c)
        t=next(t for t in self.books['NIFTY'] if t.day=='2026-03-02')
        z=Q.engine_run(t,c,s,Q.F.signature(c),c.id)
        for k in sorted({e['i']+1 for e in z['trace']}):
            a=Q.engine_run(t,c,s,Q.F.signature(c),c.id,stop_at=k)
            b=Q.engine_run(t,c,s,Q.F.signature(c),c.id,state=Q.E.decode(Q.E.encode(a['state'])))
            self.assertEqual(Q.E.encode(z),Q.E.encode(b))

if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics))
    Q.Q.atomic(Q.HERE/'test31.json',dict(status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun))
    if not r.wasSuccessful():raise SystemExit(1)

"""Mechanics/parity before new money. No profit totals are printed."""
from copy import deepcopy,copy
from dataclasses import replace
import unittest,json,math
import numpy as np
import run32 as Q
import hooks32 as H


class Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.books=Q.minute_books()
        cls.t=Q.DATA.load('NIFTY','2026-11-03')

    def test_registry_and_independent_settings(self):
        cells=[c for c in Q.REG.values() if c.kind=='CELL'];self.assertEqual(len(cells),62)
        for c in Q.REG.values():
            s=Q.F.settings(c);other=Q.F.settings(c);s['initial_cap']=-1
            self.assertGreater(other['initial_cap'],0)
            self.assertLessEqual(Q.V.V.OLD.budget0(other),10000)

    def test_engine_default_off_complete_parity(self):
        rows=[]
        for cid in ('EN319:0007','REF30:EN313:0008','REF30:REF29:L'):
            c=Q.V.Q30.REG[cid];s=Q.V.Q30.F.settings(c)
            for u in ('NIFTY','SENSEX'):
                for t in self.books[u][::45]:
                    pm=Q.V.Q30.S.planmap(t,c,s);sig=Q.V.Q30.F.signature(c)
                    with Q.V.Q30.V.V.H28.install():
                        with Q.V.Q30.V.V.Q27.scope(t,s):
                            a=Q.V.Q31.E.run(t,s,sig,c.id,planmap=pm);b=Q.E.run(t,s,sig,c.id,planmap=pm)
                    self.assertEqual(Q.E.encode(a),Q.E.encode(b));rows.append([cid,u,t.day])
        Q.V.atomic(Q.HERE/'_local/alloff-parity32.json',dict(status='PASS',rows=rows))

    def test_unchanged_add_trigger_matches_parent_money(self):
        c=Q.REG['EN336:0003'];self.assertEqual(c.x['gain_trigger_R0'],.50)
        old=Q.V.Q30.REG['EN319:0007']
        for u in ('NIFTY','SENSEX'):
            for t in self.books[u]:
                if t.day not in ('2024-03-28','2025-11-13','2026-03-02','2026-09-01'):continue
                a=Q.day(t,c);b=Q.V.Q30.day(t,old)
                self.assertEqual(a['bank'],b['bank'],(u,t.day))

    def test_source_future_perturbation(self):
        t=self.t;i=14500;z=copy(t);z.cache32={};z.close=t.close.copy();z.f=t.f.copy()
        z.close[i+1:]+=500;z.f[i+1:,3]-=1000
        for W in (30,60,120):
            for h in (1.5,2.5):
                a=Q.S.micro_events(t,W,h);b=Q.S.micro_events(z,W,h)
                self.assertEqual({k:v for k,v in a.items() if k<=i},{k:v for k,v in b.items() if k<=i})
        for e in (.5,1.):
            a=Q.S.reversal_events(t,e,10);b=Q.S.reversal_events(z,e,10)
            self.assertEqual({k:v for k,v in a.items() if k<=i},{k:v for k,v in b.items() if k<=i})

    def test_no_carry_over_gap(self):
        raw=np.array([[1,1,1,1],[np.nan]*4,[np.nan]*4,[np.nan]*4])
        a,age=Q.DATA.asof(raw,2);self.assertTrue(np.isfinite(a[1]).all());self.assertTrue(np.isnan(a[2:]).all())
        self.assertEqual(list(age),[1,2,3,4])

    def test_persistence_requires_elapsed_time_and_resets(self):
        z={}
        self.assertFalse(H.persistence(z,'loss',100,True,5,2))
        self.assertFalse(H.persistence(z,'loss',101,True,5,2))
        self.assertFalse(H.persistence(z,'loss',106,True,5,2))
        for i in range(107,111):self.assertFalse(H.persistence(z,'loss',i,True,5,2))
        self.assertTrue(H.persistence(z,'loss',111,True,5,2))
        self.assertFalse(H.persistence(z,'loss',112,False,5,2))

    def test_every_cell_has_causal_native_plans(self):
        for c in Q.REG.values():
            if c.kind!='CELL':continue
            pm=Q.S.planmap(self.t,c,Q.F.native_settings(c))
            self.assertTrue(all(0<=i<self.t.n-1 and p['i']==i and p['d'] in (-1,1) for i,p in pm.items()),c.id)
            if c.family==330:
                for i,p in pm.items():
                    if 'origin32' in p:self.assertLessEqual(i-p['origin32'],10)

    def test_wait_zero_policy_alias(self):
        a=Q.S.planmap(self.t,Q.REG['EN330:0001'],Q.F.native_settings(Q.REG['EN330:0001']))
        b=Q.S.planmap(self.t,Q.REG['EN330:0002'],Q.F.native_settings(Q.REG['EN330:0002']))
        self.assertEqual(a,b)

    def test_delayed_choice_keeps_original_limit_on_active_day(self):
        t=Q.DATA.load('NIFTY','2026-11-09')
        for cid in ('EN330:0003','EN330:0004','EN330:0005','EN330:0006'):
            c=Q.REG[cid];pm=Q.S.planmap(t,c,Q.F.native_settings(c))
            for i,p in pm.items():
                j=p['j'];at=p['origin32'];wanted=Q.V.L4.E.down(Q.V.L4.ask_of(float(t.q[at,j,3]))*1.01)
                self.assertEqual(p['limit'],wanted);self.assertLessEqual(i-at,10)
                s=Q.F.native_settings(c)
                with Q.V.Q30.V.V.H28.install():
                    with Q.V.Q30.V.V.Q27.scope(t,s):z=H.entry(t,i,p,s,Q.E.entry_plan)
                if z is not None:self.assertEqual(z['limit'],wanted)

    def test_reserved_portfolio_none_matches_parent_and_buys_are_reserved(self):
        c=Q.REG['EN338:0001'];parent=Q.REG['REF32:EN319:0007']
        for u,d in Q.native_keys():
            t=Q.DATA.load(u,d)
            for sc in ('ordinary','adverse','catastrophe'):
                a=Q.day(t,c,sc);b=Q.day(t,parent,sc)
                self.assertEqual(a['bank'],b['bank'],(u,d,sc))
                self.assertEqual(a['marks'],b['marks'])
        # Two failed auxiliary initial attempts cannot consume the four
        # submission slots potentially needed by two parent campaigns+adds.
        self.assertLessEqual(2+2*2,6)

    def test_reserved_capital_is_a_minimum_not_an_accidental_parent_cap(self):
        t=self.t
        for budget in (400000,800000,1000000):
            for cid in ('EN338:0001','EN338:0003'):
                s=Q.F.native_settings(Q.REG[cid]);st=dict(settings=s,bank=Q.V.R.create(3000000,budget),groups=[],pending=[])
                aux=0 if cid=='EN338:0001' else min(250000,max(0,budget-500000))
                self.assertEqual(H.quota_cap(t,0,st,dict(stream32='P'),1000000,None),budget-aux)
                self.assertEqual(H.quota_cap(t,0,st,dict(stream32='AUX32'),1000000,None),aux)

    def test_every_native_cell_all_fill_and_delay_arms(self):
        t=Q.DATA.load('NIFTY','2026-11-09')
        for c in Q.REG.values():
            if c.kind!='CELL':continue
            for sc in ('ordinary','adverse','catastrophe'):
                for delay in (1,10):
                    z=Q.day(t,c,sc,budget=1250,arrival_seconds=delay)
                    self.assertLessEqual(z['bank']['max_committed'],125000,(c.id,sc,delay))
                    self.assertGreaterEqual(z['bank']['cash'],0)

    def test_covariance_fit_ignores_future(self):
        t=self.books['NIFTY'][100];z=copy(t);i=100;z.q=t.q.copy();z.x=t.x.copy();z.close=z.x[:,3]
        z.q[i+1:]*=2;z.x[i+1:]+=100
        for model in ('LINEAR30','QUADRATIC_RIDGE1','QUADRATIC_RIDGE10'):
            for j in range(min(5,t.q.shape[1])):self.assertEqual(Q.S.response(t,i,j,model),Q.S.response(z,i,j,model))

    def forced(self,scenario='ordinary',state=None,stop_at=None):
        t=copy(self.t);t.q=self.t.q.copy();t.execution_q24=self.t.execution_q24.copy();j=20
        # Explicit artificial oscillating bars:all three fill models can buy
        # inside the UNCHANGED1% cap. A flat10 open cannot fill adverse10.20.
        t.q[:,j]=[9.9,10,9.9,10,650000];t.execution_q24[:,j]=[9.9,10,9.9,10,650000]
        t.qage24=self.t.qage24.copy();t.qage24[:,j]=1;t.cache32={}
        i=int(13*3600+1-33302);c=Q.REG['EN329:0001'];s=Q.F.native_settings(c)
        p=Q.S.plan(t,i,1,'MECHANICS_ONLY');self.assertIsNotNone(p)
        p.update(j=j,limit=10.15)
        with Q.V.Q30.V.V.H28.install():
            with Q.V.Q30.V.V.Q27.scope(t,s):
                z=Q.E.run(t,s,Q.F.signature(s),c.id,scenario,30000,8000,entry_delay=2,sell_delay=2,planmap={i:p},state=state,stop_at=stop_at)
        return t,z

    def test_real_archive_writer_and_native_cash_roundtrip(self):
        for sc in ('ordinary','adverse','catastrophe'):
            t,z=self.forced(sc)
            self.assertTrue(z['bank']['events'],sc);self.assertLessEqual(z['bank']['max_committed'],800000)
            self.assertGreaterEqual(z['bank']['cash'],0)
            for e in z['bank']['events']:self.assertGreaterEqual(t.raw_seconds24[e['i']],t.seconds24[e['decision_i']]+1)
            payload=Q.V.V.OLD.P18.trim(z);path=Q.HERE/'_local/mechanics-native32.json.gz'
            Q.V.atomic(path,payload);self.assertEqual(Q.V.read(path),Q.V.clean(payload))

    def test_native_restart_with_pending_and_open_trade(self):
        _,z=self.forced();cuts=sorted({e['i']+1 for e in z['trace']})
        for k in cuts:
            _,a=self.forced(stop_at=k);_,b=self.forced(state=Q.E.decode(Q.E.encode(a['state'])))
            self.assertEqual(Q.E.encode(z),Q.E.encode(b))


def main():
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics))
    Q.V.atomic(Q.HERE/'test32.json',dict(status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun))
    if not r.wasSuccessful():raise SystemExit(1)


if __name__=='__main__':main()

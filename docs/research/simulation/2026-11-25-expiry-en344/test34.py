"""Mechanical and causal tests;no new financial totals printed."""
from copy import copy,deepcopy
from dataclasses import replace
import unittest
import numpy as np
import run34 as Q
import hooks34 as H
from verify24 import finance as native_finance
from verify29 import finance as minute_finance


class Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.books=Q.R.Q32.minute_books();cls.t=Q.R.DATA.load('NIFTY','2026-11-09')

    def test_exact_grid_and_contexts(self):
        z=[c for c in Q.REG.values() if c.kind=='CELL']
        self.assertEqual(len(z),78);self.assertEqual(len({c.id.split('~')[0] for c in z}),68)
        for c in z:
            for native in (False,True):
                a=Q.F.settings(c,native);b=Q.F.settings(c,native);a['initial_cap']=-1
                self.assertGreater(b['initial_cap'],0);self.assertLessEqual(Q.R.V.V.OLD.budget0(b),10000)

    def test_forecast_matches_frozen_boundary(self):
        for t in (self.books['NIFTY'][80],self.t):
            indices=range(60,200,17) if not getattr(t,'native32',False) else range(14000,19000,371)
            for i in indices:
                for j in (2,8,14):
                    if j>=t.q.shape[1]:continue
                    for W in (10,30):
                        for d in ('ZERO','MIN_NEGATIVE'):
                            a=Q.EC.forecast(t,i,j,W,d);b=Q.R.Q33.response(t,i,j,W,d)
                            self.assertEqual(a,b)

    def test_new_source_future_perturbation_all_axes(self):
        t=self.books['NIFTY'][90];i=180;z=copy(t);z.cache34={};z.close=t.close.copy();z.q=t.q.copy();z.f=t.f.copy();z.x=t.x.copy()
        z.close[i+1:]+=500;z.x[i+1:]+=500;z.f[i+1:,3]-=700;z.q[i+1:,:,3]*=3
        for c in Q.REG.values():
            if c.kind!='CELL' or c.family not in (344,345,346,347,348,349,350,351):continue
            a=Q.S.new_map(t,c,2500);b=Q.S.new_map(z,c,2500)
            aa={k:Q.R.clean(v) for k,v in a.items() if k<=i};bb={k:Q.R.clean(v) for k,v in b.items() if k<=i}
            self.assertTrue(aa==bb,c.id)

    def test_default_off_engine_complete_record(self):
        for name in ('B','C10','L','P21'):
            c=Q.REG['REF34:'+name];t=self.books['NIFTY'][80];s=Q.F.settings(c)
            with Q.scope(t,s,c):
                pm=Q.S.planmap(t,c,s)
                old=Q.R.Q32.E.run(t,s,Q.F.signature(s),c.id,planmap=pm)
                new=Q.E.run(t,s,Q.F.signature(s),c.id,planmap=pm)
            self.assertTrue(Q.E.encode(old)==Q.E.encode(new),name)

    def test_bank_aliases_actual_native(self):
        pairs=[('EN352:0001~B','S15'),('EN358:0002','B'),('EN358:0004','S15')]
        for cid,name in pairs:
            for u,date in Q.R.Q32.native_keys():
                t=Q.R.DATA.load(u,date)
                for sc in ('ordinary','adverse','catastrophe'):
                    a=Q.day(t,Q.REG[cid],sc);b=Q.day(t,Q.REG['REF34:'+name],sc)
                    self.assertTrue(a['bank']==b['bank'],(cid,u,date,sc,'bank'))
                    self.assertTrue(a['marks']==b['marks'],(cid,u,date,sc,'marks'))

    def test_every_primary_actual_writer_supported_models_delays(self):
        for c in [c for c in Q.REG.values() if c.kind=='CELL']:
            for sc in ('ordinary','adverse','catastrophe'):
                for delay in (1,10):
                    z=Q.day(self.t,c,sc,budget=1250,arrival_seconds=delay);native_finance(self.t,z)
            if Q.F.minute_supported(c):
                for u in ('NIFTY','SENSEX'):
                    t=self.books[u][min(50,len(self.books[u])-1)]
                    for sc in ('ordinary','adverse','catastrophe'):
                        z=Q.day(t,c,sc,budget=1250,entry_delay=1,sell_delay=1);minute_finance(t,z)

    def test_native_lift_retains_j_limit_and_clock(self):
        for cid in ('EN344:0004','EN346:0003','EN348:0004','EN350:0001'):
            c=Q.REG[cid];s=Q.F.settings(c,True)
            with Q.scope(self.t,s,c):pm=Q.S.planmap(self.t,c,s)
            m=self.t.minute_tape24
            for i,p in pm.items():
                k=p['minute_reference24'];self.assertEqual(p['source_minute34'],k)
                self.assertEqual(int(self.t.seconds24[i]),int(m.minute[k]*60+1))
                self.assertLessEqual(p['limit'],Q.R.V.L4.E.down(Q.R.V.L4.ask_of(float(m.q[k,p['j'],3]))*1.01)+1e-8)

    def test_economic_ceiling_tick_and_net(self):
        t=self.books['NIFTY'][100];hits=0
        for i,p in Q.S.economical(t).items():
            for retain in (.25,.50):
                z=Q.EC.limit(t,i,p['j'],retain)
                if z is None:continue
                e=z['economics'];A=z['limit'];sp=Q.R.V.L4.spec_of(t);L=sp.lot
                net=(z['terminal']-A)*L-Q.R.V.L4.fee(sp,A,L,True)-Q.R.V.L4.fee(sp,z['terminal'],L,False)
                self.assertGreaterEqual(net+1e-7,retain*z['initial_net']);self.assertLessEqual(A,e['ask']*1.02+1e-8)
                self.assertAlmostEqual(A/.05,round(A/.05),places=7);hits+=1
        self.assertGreater(hits,0)

    def test_persistence_and_reload_cooldown(self):
        z={};self.assertFalse(H.OLD.persistence(z,'x',100,True,60,61));self.assertFalse(H.OLD.persistence(z,'x',130,True,60,61))
        self.assertTrue(H.OLD.persistence(z,'x',160,True,60,61));self.assertFalse(H.OLD.persistence(z,'x',230,True,60,61))
        st=dict(settings=Q.F.settings(Q.REG['EN355:0001~B']),cool34={'P':9999})
        self.assertFalse(H.cooling(self.t,15000,st,dict(role34='RELOAD')));self.assertTrue(H.cooling(self.t,15000,st,dict(role34='P')))

    def test_reservations_and_local_settings(self):
        c=Q.REG['EN358:0006'];s=Q.F.settings(c,True)
        for budget in (400000,800000,1000000):
            st=dict(settings=s,groups=[],pending=[],bank=dict(budget=budget,events=[]))
            p=H.quota_cap(self.t,100,st,dict(role34='P'),budget,None);a=H.quota_cap(self.t,100,st,dict(role34='A'),budget,None)
            self.assertEqual(p+a,budget);self.assertGreaterEqual(p,min(budget,500000))
        st={'settings':s};aux=H.order_settings(st,dict(role34='A'),s,None)
        self.assertFalse(aux.get('r25'));self.assertFalse(aux['r32']['add']);self.assertEqual(aux['r30']['exit'],'NATIVE')

    def test_restart_pending_and_open_states(self):
        for cid in ('EN344:0004','EN355:0001~B','EN358:0006'):
            c=Q.REG[cid];s=Q.F.settings(c,True)
            with Q.scope(self.t,s,c):
                pm=Q.S.planmap(self.t,c,s);full=Q.E.run(self.t,s,Q.F.signature(s),c.id,entry_delay=2,sell_delay=2,planmap=pm)
                for cut in (14521,17942,18121,18400):
                    a=Q.E.run(self.t,s,Q.F.signature(s),c.id,entry_delay=2,sell_delay=2,planmap=pm,stop_at=cut)
                    b=Q.E.run(self.t,s,Q.F.signature(s),c.id,entry_delay=2,sell_delay=2,planmap=pm,state=Q.E.decode(Q.E.encode(a['state'])))
                    self.assertTrue(Q.E.encode(full)==Q.E.encode(b),(cid,cut))

    def test_effective_settings_restored(self):
        c=Q.REG['EN344:0004'];a=Q.F.settings(c,True);old=Q.R.Q32.F.settings
        _=Q.score_one([self.t],c)
        self.assertIs(Q.R.Q32.F.settings,old);self.assertEqual(a,Q.F.settings(c,True))

    def test_actual_worker_roundtrip_known_identity(self):
        import time
        old=Q.CACHE;Q.CACHE=Q.HERE/('_local/worker-rehearsal34-'+str(time.time_ns()))
        try:
            cid,ix=Q.worker('EN358:0002')
            self.assertEqual(len(ix),6)
            for key,item in ix.items():
                p=Q.CACHE/item['file'];self.assertEqual(Q.R.sha(p),item['sha256'])
                z=Q.R.read(p);self.assertIn('wallet',z);self.assertIn('days',z)
            Q.R.atomic(Q.HERE/'_local/worker-rehearsal34.json',dict(status='PASS',files=len(ix),path=str(Q.CACHE)))
        finally:Q.CACHE=old

    def test_same_clock_parent_collision_after_contract_resolution(self):
        c=Q.REG['EN358:0006'];s=Q.F.settings(c,True);raw=dict(role34='A',d=1,j=0)
        st=dict(settings=s,pending=[dict(decided=100,add=False,plan=dict(d=1,j=0,role34='P'))],trace=[])
        self.assertIsNone(H.entry(self.t,100,raw,s,None,st=st));self.assertEqual(st['trace'][0]['event'],'SOURCE_COLLISION34')

    def test_legacy_scorer_uses_actual_controller_settings(self):
        for cid in ('REF34:B','EN351:0004'):
            c=Q.REG[cid];s=Q.F.settings(c,True);s['risk21']=None;s.get('r29',{}).pop('risk29',None)
            direct=Q.R.V.V.OLD.P18.trim(Q.engine_run(self.t,c,s))
            stored=Q.score_one([self.t],c,'LEGACY')['days']['adverse'][0]
            self.assertTrue(direct==stored,cid)


if __name__=='__main__':
    z=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics))
    Q.R.atomic(Q.HERE/'test34.json',dict(status='PASS' if z.wasSuccessful() else 'FAIL',tests=z.testsRun,failures=len(z.failures),errors=len(z.errors)))
    raise SystemExit(not z.wasSuccessful())

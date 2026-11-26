"""Mechanical/causal tests;never select rules from performance."""
from copy import deepcopy,copy
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch
import socket,time,unittest
import numpy as np
import run35 as Q
import labels35 as L
import hooks35 as H
from verify24 import finance


class Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=Q.R.P.R.DATA.load('NIFTY','2026-11-09')

    def test_finite_grid_and_contexts(self):
        self.assertEqual(sum(c.kind=='CELL' for c in Q.REG.values()),31)
        self.assertEqual(sum(len(v) for v in Q.F.diagnostic_grid().values()),24)
        self.assertEqual(set(c.family for c in Q.REG.values() if c.kind=='CELL'),set(range(360,366)))

    def test_offline_guard(self):
        with self.assertRaises(RuntimeError):socket.create_connection(('127.0.0.1',9))

    def test_default_clock_financial_identities(self):
        for cid,base in [('EN365:0001','REF34:B'),('EN365:0002','REF34:S15'),('EN365:0003','EN352:0003~MG'),
                         ('CTL35:362:NOGB:0.5~B','EN352:0003~B'),('CTL35:362:NOGB:0.5~MG','EN352:0003~MG'),
                         ('CTL35:364:NATIVE:OFF','EN358:0007'),('CTL35:364:NATIVE:ON','EN358:0008')]:
            for sc in ('ordinary','adverse'):
                a=Q.day(self.t,Q.REG[cid],sc);b=Q.R.P.day(self.t,Q.R.P.REG[base],sc)
                self.assertEqual(a['bank'],b['bank'],(cid,sc,'bank'));self.assertEqual(a['marks'],b['marks'],(cid,sc,'marks'))

    def test_strict_prior_calibration(self):
        def row(y):return dict(predictions={'10|MIN_NEGATIVE|2':2.},labels={'2':dict(move=y)})
        data=dict(dates={'NIFTY':['2024-01-01','2024-01-02','2024-01-03']},by_day={
            ('NIFTY','2024-01-01'):[row(1.) for _ in range(40)],('NIFTY','2024-01-03'):[row(1e9)]*100})
        x=dict(window=20,prior=0,minimum=30);a=L.coefficient(data,'NIFTY','2024-01-03',x)
        self.assertEqual(a['value'],.5);self.assertLess(max(a['training_dates']),'2024-01-03')
        self.assertAlmostEqual(L.coefficient(data,'NIFTY','2024-01-03',dict(x,prior=20))['value'],1/3)
        self.assertIsNone(L.coefficient(data,'NIFTY','2024-01-03',dict(x,window=1))['value'])

    def test_real_future_labels_cannot_change_current_weight(self):
        data=L.getdata();u='NIFTY';day=data['dates'][u][30];x=dict(window=20,prior=20,minimum=30)
        a=L.coefficient(data,u,day,x);alt=deepcopy(data)
        for (und,date),rows in alt['by_day'].items():
            if und==u and date>=day:
                for row in rows:
                    if row['labels']['2']:row['labels']['2']['move']=1e10
        self.assertEqual(a,L.coefficient(alt,u,day,x))

    def test_lambda_one_and_zero_source_maps(self):
        t=self.t;c=Q.REG['CTL35:363:FIXED:1'];s=Q.F.settings(c,True);p=Q.F.proxy(c)
        with Q.R.P.scope(t,s,p):
            raw=H.PLAN(t,p,s,2500);actual=H.planmap(t,p,s,2500)
        self.assertEqual(raw.keys(),actual.keys())
        c0=Q.REG['CTL35:363:FIXED:0'];s0=Q.F.settings(c0,True)
        with Q.R.P.scope(t,s0,Q.F.proxy(c0)):self.assertFalse(H.planmap(t,Q.F.proxy(c0),s0,2500))

    def test_lambda_one_keeps_deadline_finances(self):
        a=Q.day(self.t,Q.REG['CTL35:363:FIXED:1']);b=Q.day(self.t,Q.REG['EN360:0003'])
        self.assertEqual(a['bank'],b['bank']);self.assertEqual(a['marks'],b['marks'])

    def test_inner_review_deferred_not_starved_or_duplicated(self):
        c=Q.REG['EN365:0001'];s=Q.F.settings(c,True);s['r35'].update(period=5,phase=0)
        original=Q.R.P.day(self.t,Q.R.P.REG['REF34:B']);cut=original['bank']['events'][0]['i']+1
        # Unit-only seeded entry,not a claimed tradable phase fill.
        with patch.object(Q.POLL,'polling',lambda *a:nullcontext()):part=Q.engine_run(self.t,Q.F.proxy(c),s,stop_at=cut)
        self.assertFalse(part['complete']);st=part['state'];g=st['groups'][0]
        now=H.clock(self.t,g)['macro']+4;i=int(now-self.t.seconds24[0]);bids={g['anchor']['j']:g['anchor']['entry']}
        calls=[]
        def default(*a):calls.append(a[1]);return None,H.openlots(g)
        H.native_decide(self.t,i,st,g,bids,default);H.native_decide(self.t,i,st,g,bids,default)
        self.assertEqual(calls,[i]);self.assertTrue(g['clock35']['macro_due'])
        additions=[]
        with patch.dict(H.BASE,add=lambda t,i,st,submit:additions.append(H.DATA.macro(t,i))):
            H.add(self.t,i,st,None);H.add(self.t,i,st,None)
        self.assertEqual(additions,[True]);self.assertFalse(H.DATA.macro(self.t,i))

    def test_restart_with_funded_shifted_clock(self):
        c=Q.REG['EN365:0002'];s=Q.F.settings(c,True);s['r35'].update(period=5,phase=2)
        known=Q.R.P.day(self.t,Q.R.P.REG['REF34:S15']);cut=known['bank']['events'][0]['i']+1
        with patch.object(Q.POLL,'polling',lambda *a:nullcontext()):part=Q.engine_run(self.t,Q.F.proxy(c),s,stop_at=cut)
        state=Q.R.P.E.decode(Q.R.P.E.encode(part['state']))
        a=Q.engine_run(self.t,Q.F.proxy(c),s,state=state)
        reviews=[e for e in a['trace'] if e['event'] in ('NATIVE_REVIEW35','FAST_REVIEW35')]
        self.assertGreater(sum(e['event']=='NATIVE_REVIEW35' for e in reviews),2)
        self.assertGreater(sum(e['event']=='FAST_REVIEW35' for e in reviews),5)
        self.assertEqual(len(reviews),len({(e['event'],e['gid'],e['i']) for e in reviews}))
        self.assertTrue(all(int(self.t.seconds24[e['i']])%5==2 for e in reviews))
        finance(self.t,a)

    def test_horizon_anchors_are_actual_clocks(self):
        for anchor in ('SOURCE','FILL'):
            c=Q.REG['EN360:'+('0003' if anchor=='SOURCE' else '0004')];s=Q.F.settings(c,True)
            raw=Q.engine_run(self.t,Q.F.proxy(c),s);self.assertTrue(raw['groups']);g=raw['groups'][0];i=g['anchor']['entry_i']
            d=g['deadline35'];base=self.t.minute[g['anchor']['decision_i']] if anchor=='SOURCE' else self.t.raw_seconds24[i]/60
            self.assertAlmostEqual(d['at'],base+2)

    def test_macro_context_restores_after_exception(self):
        old=H.DATA.macro
        with self.assertRaises(ValueError):
            with H.logical_macro(self.t,100,True):raise ValueError('mechanics only')
        self.assertIs(H.DATA.macro,old)

    def test_auxiliary_review_cannot_trigger_parent_addition(self):
        c=Q.REG['EN364:0001'];s=Q.F.settings(c,True);i=18000
        parent=dict(closed_i=None,role34='P',clock35=dict(macro_due=False))
        aux=dict(closed_i=None,role34='A',clock35=dict(macro_due=True))
        st=dict(settings=s,groups=[parent,aux]);calls=[]
        with patch.dict(H.BASE,add=lambda *a:calls.append(True)):H.add(self.t,i,st,None)
        self.assertFalse(calls)

    def test_giveback_boundary_and_persistence(self):
        raw=Q.R.P.engine_run(self.t,Q.R.P.REG['REF34:B'],Q.R.P.F.settings(Q.R.P.REG['REF34:B'],True))
        g=deepcopy(raw['groups'][0]);g['sell']=None
        for p in g['positions']:p['open']=p['lots']
        t=copy(self.t);t.close=np.ones_like(t.close)*100;i=18000
        while int(t.seconds24[i])%15:i+=1
        g['clock35']=dict(macro=0,fast=float(t.seconds24[i]),macro_due=False)
        g['profit35']=dict(armed=float(t.seconds24[i])-30,peak_bid=g['anchor']['entry']*2,peak_net=1000.,win_since=None,last_win=None)
        bids={p['j']:p['entry'] for p in g['positions']};st=dict(trace=[]);risk=g['R']
        with patch.object(Q.R.P.E.I,'net',lambda *a:850.),patch.object(Q.R.P.R.S32,'at',lambda *a:0):
            a=H.profit_review(t,i,st,g,bids,None,H.openlots(g),dict(arm=.5,giveback=.15))
            b=H.profit_review(t,i+15,st,g,bids,None,H.openlots(g),dict(arm=.5,giveback=.15))
        self.assertIsNone(a[0]);self.assertEqual(b[0],'BANK_ALL29');self.assertEqual(g['R'],risk)

    def test_deadline_cannot_override_a_stop(self):
        c=Q.REG['EN360:0003'];s=Q.F.settings(c,True)
        raw=Q.engine_run(self.t,Q.F.proxy(c),s);g=deepcopy(raw['groups'][0]);i=g['anchor']['entry_i']
        g['sell']=None;g['deadline35']['at']=0
        st=dict(settings=s,trace=[])
        self.assertEqual(H.after(self.t,i,st,g,{},'STOP',1),('STOP',1))

    def test_all_primary_arms_are_financially_bounded(self):
        for c in Q.REG.values():
            if c.kind!='CELL':continue
            for sc in ('ordinary','adverse','catastrophe'):
                d=Q.day(self.t,c,sc,entry_delay=3 if sc=='catastrophe' else 0)
                finance(self.t,d);self.assertLessEqual(d['bank']['max_committed'],d['bank']['budget'])
                for g in d['groups']:
                    if g.get('deadline35'):
                        for p in g['positions']:
                            for e in p['events']:
                                if e.get('reason','').startswith('DEADLINE_'):
                                    self.assertGreaterEqual(float(self.t.minute[e['decision_i']])+1e-8,g['deadline35']['at'])

    def test_actual_worker_roundtrip(self):
        old=Q.CACHE;folder=Q.HERE/'_local'/('worker35-'+str(time.time_ns()));folder.mkdir()
        Q.CACHE=folder
        try:cid,ix=Q.worker('EN365:0001')
        finally:Q.CACHE=old
        self.assertEqual(cid,'EN365:0001');self.assertEqual(len(ix),6)
        self.assertTrue(any(d['groups'] for item in ix.values() for d in Q.R.read(folder/item['file'])['days']['ordinary']))
        for item in ix.values():self.assertEqual(Q.R.sha(folder/item['file']),item['sha256'])


if __name__=='__main__':
    source={n:Q.R.sha(Q.HERE/n) for n in Q.FILES}
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics);r=unittest.TextTestRunner(verbosity=2).run(suite)
    assert source=={n:Q.R.sha(Q.HERE/n) for n in Q.FILES},'Source changed during tests'
    Q.R.atomic(Q.HERE/'test35.json',dict(status='PASS' if r.wasSuccessful() else 'FAIL',source=source,tests=r.testsRun,failures=len(r.failures),errors=len(r.errors)))
    raise SystemExit(0 if r.wasSuccessful() else 1)

"""Real replay-path fixtures plus direct boundary tests; no strategy-score printing."""
from copy import copy,deepcopy
from unittest.mock import patch
import json
import sys
import unittest

import numpy as np
import round38 as Q
import run38 as Run


class Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        book=Q.Run.books()['NIFTY']; ref=Run.original_reference('NIFTY')
        n=next(n for n,d in enumerate(ref['days']['ordinary']) if d['groups'])
        cls.t=book[n]
        prior=ref['days']['ordinary'][n]['groups'][0]['positions'][0]
        cls.k=prior['decision_i'];cls.j=prior['j']
        s=Q.settings(Q.REG['B'])
        with Q.P.scope(cls.t,s,Q.L.B):
            cls.plan=deepcopy(Q.P.S.planmap(cls.t,Q.L.B,s,2500)[cls.k])
        cls.plan.update(j=cls.j,limit=25.)

    def fixture(self,mode='funded'):
        t=copy(self.t); t.q=np.array(t.q,copy=True)
        t.x=np.array(t.x,copy=True);t.f=np.array(t.f,copy=True);t.close=np.array(t.close,copy=True)
        p=deepcopy(self.plan);k=self.k;j=self.j
        t.q[k:,j]=[20.,20.,20.,20.,100000.]
        if mode=='nonfill': t.q[k+1:,j,:4]=40
        if mode=='unresolved':t.q[k+2:,j]=np.nan
        return t,{k:p}

    def test_every_family_dispatcher(self):
        for c in Q.REG.values():
            if c.family==420 and c.x['profile'].startswith('PRIOR'):continue
            for arm in ('ordinary','initial_plus1'):
                t,pm=self.fixture()
                d,z=Q.replay(t,c,arm,injected=pm)
                self.assertTrue(d['complete'])
                self.assertLessEqual(z['commitment'],z['budget'])
                self.assertEqual(z['cash']-z['opening'],round(z['net']*100))
                self.assertTrue(all(e['i']>e['decision_i'] for e in z['orders']))

    def test_nonfill_unresolved_and_zero_budget(self):
        for mode in ('funded','nonfill','unresolved'):
            t,pm=self.fixture(mode);d,z=Q.replay(t,Q.REG['B'],injected=pm)
            self.assertEqual(bool(z['orders']),mode!='nonfill')
            self.assertEqual(bool(z['unresolved']),mode=='unresolved')
        t,pm=self.fixture();d,z=Q.replay(t,Q.REG['B'],budget=0,injected=pm)
        self.assertFalse(z['orders'])

    def test_hook_cleanup_exception(self):
        funcs={n:getattr(Q.H,n) for n in ('after','native_decide','buy_ready','candidate')}
        partial=Q.E.PARTIAL
        with self.assertRaisesRegex(ValueError,'fixture'):
            with Q.hooks(Q.REG['EN416:0001']):raise ValueError('fixture')
        self.assertEqual(funcs,{n:getattr(Q.H,n) for n in funcs})
        self.assertEqual(partial,Q.E.PARTIAL)

    def test_future_prefix_and_cache_identity(self):
        t=self.t;cut=self.k
        other=deepcopy(t)
        for key in list(vars(other)):
            if key.startswith('cache'):setattr(other,key,{})
        other.close[cut+1:]=np.nan;other.x[cut+1:]=np.nan;other.f[cut+1:]=np.nan;other.q[cut+1:]=np.nan
        for cid in ('B','EN411:0001','EN411:0004'):
            c=Q.REG[cid]
            a,_=Q.replay(t,c,stop_at=cut+1)
            b,_=Q.replay(other,c,stop_at=cut+1)
            self.assertEqual(Q.clean(a['state']['pending']),Q.clean(b['state']['pending']))
            self.assertEqual(Q.clean(a['state']['bank']),Q.clean(b['state']['bank']))
        self.assertNotEqual(Q.settings(Q.REG['EN411:0001'])['entry22'],Q.settings(Q.REG['EN411:0004'])['entry22'])

    def test_restart_for_all_stateful_families(self):
        for cid in ('B','EN413:0001','EN414:0001','EN415:0001','EN416:0001','EN417:0001'):
            t,pm=self.fixture();c=Q.REG[cid]
            whole,_=Q.replay(t,c,injected=pm)
            first,_=Q.replay(t,c,injected=pm,stop_at=self.k+2)
            state=Q.E.decode(Q.E.encode(first['state']))
            rest,row=Q.replay(t,c,injected=pm,state=state)
            self.assertEqual(Q.clean(Q.row(t,whole)),Q.clean(row))

    def test_age_uses_arrival_open_not_close(self):
        t,pm=self.fixture();k=self.k;i=k+1;d=self.plan['d']
        order=dict(add=False,decided=k,plan=dict(d=d))
        st=dict(trace=[])
        t.x[i,0]=t.close[k]+d*10;t.f[i,0]=t.f[k,3]+d*10
        t.close[i]=t.close[k]-d*1000;t.f[i,3]=t.f[k,3]-d*1000
        with patch.object(Q.H,'buy_ready',return_value='READY'):
            with Q.hooks(Q.REG['EN413:0001']):
                self.assertEqual(Q.H.buy_ready(t,i,st,order),'READY')
                self.assertEqual(Q.H.buy_ready(t,i+1,st,order),'DROP')

    def test_fee_cap_never_changes_cached_raw_plan(self):
        t,pm=self.fixture();raw=deepcopy(pm[self.k]);raw.pop('j',None)
        before=deepcopy(raw)
        st=dict(settings=Q.settings(Q.REG['EN412:0001']),bank=Q.E.R.create(3000000,1000000),trace=[])
        with Q.hooks(Q.REG['EN412:0001']):Q.H.plan_cap(t,self.k,st,raw,250000)
        self.assertEqual(raw,before)

    def test_prior_size_is_supported_and_past_only(self):
        c=Q.REG['EN418:0001']
        self.assertEqual(Q.prior_cap(c,[]),2500)
        self.assertEqual(Q.prior_cap(c,[(100,90,True)]*6),3500)
        self.assertEqual(Q.prior_cap(c,[(-100,-90,True)]*6),1250)
        self.assertEqual(Q.prior_cap(c,[(100,90,False)]*60),2500)

    def test_tail_integer_support_and_safety_priority(self):
        t,pm=self.fixture();k=self.k+5
        for lots in (1,2,3):
            g=dict(id='T',R=100.,sell=None,anchor={'j':self.j},positions=[{'j':self.j,'open':lots}],failed_add=False)
            with patch.object(Q.H,'after',return_value=('TIME',lots)),patch.object(Q.E.I,'net',return_value=200):
                with Q.hooks(Q.REG['EN416:0001']):
                    why,n=Q.H.after(t,k,dict(trace=[]),g,{self.j:20},None,lots)
            self.assertEqual((why,n),('TIME',1) if lots==1 else ('TAIL_BANK38',lots-1))
            if lots>=2:self.assertLessEqual(g['tail38']['deadline'],t.minute[k]+8)
        g=dict(id='T',R=100.,sell=None,anchor={'j':self.j},positions=[{'j':self.j,'open':3}])
        with patch.object(Q.H,'after',return_value=('STOP',3)),patch.object(Q.E.I,'net',return_value=200):
            with Q.hooks(Q.REG['EN416:0001']):self.assertEqual(Q.H.after(t,k,dict(trace=[]),g,{self.j:20},None,3),('STOP',3))

    def test_cash_throttle_never_increases_room(self):
        c=Q.REG['EN419:0001'];state=Q.R.OLD29.K.new_state()
        normal=Q.allowance(c,'AUTHORIZED10',30000,0,state)
        reduced=Q.allowance(c,'AUTHORIZED10',30000,3000,state)
        self.assertLessEqual(reduced,normal/2)
        self.assertEqual(Q.allowance(c,'AUTHORIZED10',19000,3000,state),0)

    def test_earlier_selection_ignores_same_and_future_outcomes(self):
        book=[type('Tape',(),{'day':f'2026-01-{n+1:02}'})() for n in range(12)]
        def make(which,alter=False):
            rows={a:[dict(net=0 if which=='B' else 100,orders=[]) for _ in book] for a in ('ordinary','adverse')}
            if alter:
                for a in rows:
                    for r in rows[a][8:]:r['net']=-1e6
            return dict(independent=rows)
        c=Q.REG['EN420:0003']
        with patch.object(Run,'read_case',side_effect=lambda cid,u:make(cid)):
            a,log=Run.select_prior(c,'NIFTY',book)
        with patch.object(Run,'read_case',side_effect=lambda cid,u:make(cid,True)):
            b,_=Run.select_prior(c,'NIFTY',book)
        self.assertEqual(a[:9],b[:9])
        self.assertEqual(a[0],'B')
        self.assertEqual(log[8]['prior_end'],book[7].day)


if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful():
        Q.atomic(Q.HERE/'tests.json',dict(status='PASS',tests=result.testsRun,
            sources={n:Q.sha(Q.HERE/n) for n in ('round38.py','run38.py','test38.py','verify38.py','report38.py')},
            scope='Actual offline replay fixtures, hook boundaries, restart and past-only selection. Not strategy profitability.'))
    sys.exit(0 if result.wasSuccessful() else 1)

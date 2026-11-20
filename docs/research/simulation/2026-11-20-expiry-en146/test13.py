"""Outcome-free source, cash, clock, whole-lot and policy-mechanism checks."""
from copy import deepcopy
from datetime import timedelta
from dataclasses import replace
from unittest.mock import patch
import json,unittest
import numpy as np
import round13
import test12 as T,engine12 as E12,engine13 as E,policies13 as P,families13 as F,data13 as D
import fine13 as X,provisional13 as V,run12 as R12

def tape():return D.attach(T.tape())
def config(f='REF',base='S',**x):return F.Config('TEST',f,x,base,'CONTROL','REF:'+base)
def dump(o):return json.dumps(o,sort_keys=True,default=lambda z:z.tolist() if isinstance(z,np.ndarray) else z.item() if isinstance(z,np.generic) else str(z))

class Registry(unittest.TestCase):
    def test162_cells(self):
        r=F.registry();self.assertEqual(sum(c.kind=='CELL' for c in r),162);self.assertEqual(len(r),len({c.id for c in r}))
    def test_source_gates(self):
        for f in ('EN147','EN150','EN154'):self.assertIsNotNone(F.gate(config(f),'NIFTY'))
        self.assertIsNotNone(F.gate(config('EN149'),'SENSEX'))
        self.assertIsNone(F.gate(config('EN160','B1'),'SENSEX'))
    def test_no_oi_substitution(self):self.assertIsNotNone(F.gate(config(base='T'),'SENSEX_TRANSPORT'))

class Engine(unittest.TestCase):
    def test_reference_parity(self):
        for b in ('S','T','B0','B1'):
            t=tape();a=E.run_day(t,config(base=b));old=E12.run_day(t,F.OLD.Config('OLD','REF',{},b,'REFERENCE'))
            self.assertEqual(R12.score9.canon_day(a),R12.score9.canon_day(old))
    def test_zero_budget(self):self.assertEqual(E.run_day(tape(),config(),budget=0)['trades'],0)
    def test_exit_while_halted(self):
        t=tape();s=E.run_day(t,config(),stop_at=228)['state'];self.assertIsNotNone(s['pos'])
        self.assertIsNone(E.run_day(t,config(),state=s,budget=0)['state']['pos'])
    def test_restart(self):
        t=tape();c=config('EN149',progress_noise=1,minimum_net_R=.25)
        full=E.run_day(t,c,sell_delay=2);part=E.run_day(t,c,sell_delay=2,stop_at=230)
        resumed=E.run_day(t,c,sell_delay=2,state=json.loads(dump(part['state'])))
        self.assertEqual(dump(full),dump(resumed))
    def test_prefix_fresh_rebuild(self):
        a=tape();b=tape();b.q[231:,:,:4]*=4;b.f[231:]*=.5;b=D.attach(b)
        self.assertEqual(dump(E.run_day(a,config(),stop_at=231)),dump(E.run_day(b,config(),stop_at=231)))
    def test_delay_moves_fill_clock(self):
        t=tape();d=E.run_day(t,config(),sell_delay=2)
        for p in d['positions']:
            for e in p['events']:
                if e['side']=='SELL':self.assertGreaterEqual(e['i'],e['decision_i']+3)
    def test_unresolved_is_not_fill(self):
        t=tape();s=E.run_day(t,config(),stop_at=228)['state'];j=s['pos']['j'];t.q[228:,j,4]=0
        r=E.run_day(t,config(),state=s);self.assertEqual(r['unresolved'],1);self.assertGreaterEqual(r['net'],-2500.05)
    def test_all_bar_families_pipeline(self):
        for c in F.registry():
            if c.kind!='CELL' or F.gate(c,'NIFTY'):continue
            r=E.run_day(tape(),c)
            self.assertGreaterEqual(r['net'],-2500.05,c.id)
            self.assertLessEqual(r['trades'],2);self.assertLessEqual(r['intents'],2)

class Decisions(unittest.TestCase):
    def test_taper_never_raises_old_allowance(self):
        for p in (.5,1,2):
            c=config('EN148',power=p,daily_ceiling=2500)
            for dd in (0,500,1500,2999,3000,3999,4000,8000):
                budget,scale,old=E.allowance(c,30000,dd);self.assertLessEqual(budget,2500*old)
                if dd>=4000:self.assertEqual(budget,0)
    def test_no_profit_sweep_refill(self):
        w=E.wallet([tape()],config());self.assertEqual(w['wallet'],30000+w['P']-w['swept'])
    def test_first_only_retry(self):
        t=tape();s=dict(closed=[dict(net=-10)])
        self.assertFalse(P.retry(t,230,1,config('EN159',retry='FIRST_ONLY'),s))
    def test_positive_closed_net_blocks_profit_retry(self):
        self.assertFalse(P.retry(tape(),230,1,config('EN159',retry='DENY_AFTER_PROFIT'),dict(closed=[dict(net=1)])))
    def test_put_regression_sign(self):
        t=tape();j=int(np.flatnonzero(t.kinds==-1)[0]);t.f[:31,3]=np.arange(31)**1.2+20000;t.q[:31,j,3]=100-.5*(t.f[:31,3]-20000)
        fit=P.response(t,30,j);self.assertIsNotNone(fit);self.assertLess(fit[1],0)
    def test_long_put_uses_positive_option_profit(self):
        t=tape();p=E.run_day(t,config(),stop_at=228)['state']['pos'];p['direction']=-1
        p['future_entry13']=100.;p['noise13']=1.;t.f[230,3]=98.
        with patch.object(P,'whole_net',return_value=100):self.assertTrue(P.thesis(E.L4.spec_of(t),t,230,p,10,dict(progress_noise=1,minimum_net_R=0)))
    def test_zero_noise_no_thesis(self):
        t=tape();p=E.run_day(t,config(),stop_at=228)['state']['pos'];p['noise13']=0
        self.assertFalse(P.thesis(E.L4.spec_of(t),t,230,p,10,dict(progress_noise=1,minimum_net_R=0)))
    def test_stale_oi_not_deterioration(self):
        t=tape();t.oi8[:]=100.;self.assertFalse(P.oi_changed(t,230,3))
    def test_bad_feature_fit_native_fallback(self):
        t=tape();j=10;t.f[:230,3]=100.;self.assertIsNone(P.response(t,230,j))
    def test_order_budget_caps(self):
        t=tape();c=config('EN158',extra_friction=0);r=F.rule(c);n=[]
        pick=P.pick(E.L4.spec_of(t),t,226,1,r,1250,30000,{},n,c)
        if pick:self.assertLessEqual(pick[2],E.L4.ask_of(t.q[226,pick[0],3]))

class Fine(unittest.TestCase):
    def row(self,k,volume=65,price=10):return dict(start=k,completed=k+1,received=k+1,open=price,high=price,low=price,close=price,volume=volume)
    def order(self,**kw):return X.Order('one','NIFTY','SELL',2,65,0,1,**kw)
    def test_credit_fills_after_five_seconds(self):
        o=self.order();fills=[f for k in range(10) for f in o.observe(self.row(k))]
        self.assertEqual(sum(f['lots'] for f in fills),2);self.assertEqual(fills[0]['at'],5)
    def test_restart_credit(self):
        a=self.order();b=self.order()
        for k in range(3):a.observe(self.row(k));b.observe(self.row(k))
        b=X.Order(**json.loads(dump(b.snapshot())))
        for k in range(3,10):a.observe(self.row(k));b.observe(self.row(k))
        self.assertEqual(a.snapshot(),b.snapshot())
    def test_same_observation_once(self):
        o=self.order();r=self.row(0,650);o.observe(r);old=o.snapshot();o.observe(r);self.assertEqual(o.snapshot(),old)
    def test_no_prearrival_volume(self):
        o=self.order();o.arrival=4
        for k in range(4):self.assertEqual(o.observe(self.row(k,650)),[])
    def test_cannot_consume_price_outside_limit(self):
        o=self.order();o.limit=20
        for k in range(5):o.observe(self.row(k))
        self.assertEqual(o.credit,[])
    def test_missing_observation_adds_nothing(self):
        o=self.order();r=self.row(0);r['close']=float('nan');o.observe(r);self.assertEqual(o.credit,[])
    def test_cancel_retains_late_fill_authority(self):
        o=self.order();o.cancel();self.assertEqual(o.status,'CANCEL_PENDING');o.acknowledge_fill(1,10,2);self.assertEqual(o.remaining,1)
    def test_cancel_ack_disposes_credit(self):
        o=self.order();o.observe(self.row(0));o.cancel();o.acknowledge_cancel();self.assertEqual(o.credit,[])
    def test_deadline_does_not_invent_fill(self):
        o=self.order(deadline=2);o.observe(self.row(3,650));self.assertEqual(o.status,'CANCEL_PENDING');self.assertEqual(o.fills,[])
    def test_stale_receipt(self):
        o=self.order();r=self.row(0,650);r['received']=20;self.assertEqual(o.observe(r),[])
    def test_two_orders_no_shared_instrument(self):
        e=X.Executor();e.submit(self.order())
        with self.assertRaises(AssertionError):e.submit(X.Order('two','NIFTY','BUY',1,65,0,20))
    def test_completed_price_only(self):
        o=self.order();r=self.row(0,650);r['open']=1;r['low']=1;r['high']=10
        fill=o.observe(r);self.assertGreater(fill[0]['price'],5)
    def test_common_kernel_candidate_control_identical(self):
        def policy(prefix,state):return [] if state else [dict(id='x',instrument='NIFTY',side='SELL',lots=1,lot=65,arrival=prefix[-1][1]['completed'],limit=1)]
        rows=[('NIFTY',self.row(k)) for k in range(12)]
        self.assertEqual(X.stream(rows,policy),X.stream(rows,policy))
    def test_consumed_move_cancel(self):
        intent=dict(at=0,deadline=10,direction=1,future=100,noise=2,consumed=.5)
        self.assertTrue(X.arrival_allowed(intent,2,100.5));self.assertFalse(X.arrival_allowed(intent,2,102))
        self.assertFalse(X.arrival_allowed(intent,11,100))

class Provisional(unittest.TestCase):
    def test_confirmation_needs_new_observation(self):
        c=V.Confirmation(2);self.assertEqual(c.observe(1,1),0);self.assertEqual(c.observe(1,1),0);self.assertEqual(c.observe(1,2),1);self.assertEqual(c.observe(1,3),0)
    def test_missing_restarts_confirmation(self):
        c=V.Confirmation(2);c.observe(1,1);c.observe(0,2,False);self.assertEqual(c.observe(1,3),0)
    def test_prefix_drops_future(self):
        t=tape();i=225;at=t.now[i]-timedelta(seconds=30)
        a=V.prefix_tape(t,i,at,t.x[i].copy(),t.f[i].copy(),t.q[i].copy())
        self.assertEqual(a.n,i+1);self.assertEqual(a.now[-1],at)
        t.x[i+1:]*=100;b=V.prefix_tape(t,i,at,t.x[i].copy(),t.f[i].copy(),t.q[i].copy())
        self.assertEqual(dump(a.features),dump(b.features))
    def test_constituent_source_gate(self):self.assertEqual(V.constituent_shock({}, {}, {}, 1,2,1,10),0)
    def test_constituent_stale_rejected(self):
        weights={str(k):.1 for k in range(10)};q={k:dict(mid=101,past_mid=100,received=0,source=0) for k in weights};noise={k:.001 for k in weights}
        self.assertEqual(V.constituent_shock(weights,q,noise,.001,2,1,10),0)

if __name__=='__main__':unittest.main()

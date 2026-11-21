from copy import deepcopy
from dataclasses import replace
from unittest.mock import patch
import json,unittest
import numpy as np
import round14
import run14 as R,families14 as F,policies14 as P,engine14 as E,models14 as M
import test13 as T

def tape():
    t=T.tape();t.cache14={};t.events14={};t.notes14={};t.null14={};t.base14={k:t.base13['S'].copy() for k in ('N','S','T','B1')};return t
def config(f='REF',**x):return F.Config('TEST',f,x)
def canon(d):return R.O.R12.score9.canon_day(d)

class Registry(unittest.TestCase):
    def test80(self):self.assertEqual(sum(c.kind=='CELL' for c in F.registry()),80)
    def test_risk_control_alias(self):
        c=next(c for c in F.registry() if c.id=='EN164:0001:NATIVE');self.assertEqual(F.fingerprint(c),F.fingerprint(config()))
    def test_sensex_price_only(self):
        c=next(c for c in F.registry() if c.family=='EN162');self.assertIsNotNone(F.gate(c,'SENSEX'));self.assertIsNone(F.gate(config('EN163'),'SENSEX'))
    def test_native_normalization(self):
        r=F.native();self.assertEqual((r.put_mult,r.max_lots,r.max_intents,r.day_budget),(1.,3,2,2500.))

class Engine(unittest.TestCase):
    def test_reference_hooks_off(self):
        t=tape();c=config();t.base13['N']=t.base14['N']
        with patch.object(R.O.F,'rule',return_value=F.rule(c)):old=R.O.E.run_day(t,c)
        self.assertEqual(canon(E.run_day(t,c)),canon(old))
    def test_zero_budget(self):self.assertEqual(E.run_day(tape(),config(),budget=0)['trades'],0)
    def test_exit_continues_during_halt(self):
        t=tape();c=config();a=E.run_day(t,c,stop_at=228)
        self.assertIsNotNone(a['state']['pos']);self.assertIsNone(E.run_day(t,c,state=a['state'],budget=0)['state']['pos'])
    def test_restart_pending_exit(self):
        t=tape();c=next(c for c in F.registry() if c.id=='EN163:0001');a=E.run_day(t,c,sell_delay=2);b=E.run_day(t,c,sell_delay=2,stop_at=231)
        state=json.loads(T.dump(b['state']));z=E.run_day(t,c,state=state,sell_delay=2)
        self.assertEqual(T.dump(a),T.dump(z))
    def test_delayed_fill(self):
        d=E.run_day(tape(),config(),sell_delay=2)
        for p in d['positions']:
            for e in p['events']:
                if e['side']=='SELL':self.assertGreaterEqual(e['i'],e['decision_i']+3)
    def test_source_gap_cannot_fill(self):
        t=tape();s=E.run_day(t,config(),stop_at=228)['state'];j=s['pos']['j'];t.q[228:,j,4]=0
        d=E.run_day(t,config(),state=s);self.assertEqual(d['unresolved'],1);self.assertGreaterEqual(d['net'],-2500.05)
    def test_all80_pipeline(self):
        for c in F.registry():
            if c.kind!='CELL':continue
            t=tape()
            if c.family=='EN165':t.null14[P.key(c)]=P.breadth(t,c)
            d=E.run_day(t,c);self.assertGreaterEqual(d['net'],-2500.05,c.id);self.assertLessEqual(d['intents'],2);self.assertLessEqual(d['trades'],2)
    def test_actual_recovery_required(self):
        t=tape();sp=E.L4.spec_of(t);p=dict(entry=5.,lots=3,open=1,stop=3.,peak=13.,events=[dict(side='SELL',price=2.,lots=2,fees=24)],recovery_needed14=1000)
        c=next(c for c in F.registry() if c.id=='EN161:0001');P.after_sell(t,230,p,{},c,dict(reason='RECOVER14'),2,2)
        self.assertFalse(p.get('funded14',False));self.assertTrue(p['recover_intent14'])
    def test_funded_only_after_real_sale(self):
        t=tape();p=dict(entry=5.,lots=3,open=1,stop=3.,peak=13.,events=[dict(side='SELL',price=13.,lots=2,fees=24)],recovery_needed14=1000)
        c=next(c for c in F.registry() if c.id=='EN161:0001');P.after_sell(t,230,p,{},c,dict(reason='RECOVER14'),2,13)
        self.assertTrue(p['funded14']);self.assertTrue(p['runner'])

class Policies(unittest.TestCase):
    def test_early_ticket_reserved(self):
        t=tape();t.base14['S'][226]=1;s=E.initial();s['intents']=1;c=next(c for c in F.registry() if c.id=='EN162:0001');self.assertIsNone(P.decision(t,226,c,s,2500))
    def test_sleeve_budget_scales_with_brake(self):
        t=tape();s=E.initial();c=next(c for c in F.registry() if c.id=='EN162:0001');v=P.entry_room(t,226,c,s,1250,625,{})
        self.assertEqual(v,250.)
    def test_replacement_cap_uses_real_profit(self):
        t=tape();c=next(c for c in F.registry() if c.id=='EN169:0001');self.assertEqual(P.entry_room(t,300,c,E.initial(),1250,2500,dict(room_cap14=100)),100)
    def test_replacement_cannot_open_new_core_after_stop(self):
        t=tape();c=next(c for c in F.registry() if c.id=='EN169:0001');s=E.initial();s['closed']=[dict(direction=1,net=-10,events=[dict(side='SELL',reason='STOP')])]
        self.assertIsNone(P.decision(t,300,c,s,2500))
    def test_no_fractional_lots(self):
        d=E.run_day(tape(),config())
        for p in d['positions']:
            self.assertIn(p['lots'],(1,2,3));self.assertTrue(all(isinstance(e['lots'],int) for e in p['events']))
    def test_risk_sizing_does_not_increase_lots(self):
        t=tape();c=next(c for c in F.registry() if c.id=='EN164:0001');r=F.rule(c);sp=E.L4.spec_of(t);old=P.OLD.P11.pick(sp,t,226,1,r,1250,30000,{},[]);new=P.pick(sp,t,226,1,r,1250,30000,{},[],c)
        if new:self.assertIsNotNone(old);self.assertLessEqual(new[1],old[1])
    def test_default_selector_dispatch_preserved(self):
        t=tape();c=config();answer=(3,1,10.)
        with patch.object(P.OLD.P11,'pick',return_value=answer) as dispatch:
            self.assertEqual(P.pick(E.L4.spec_of(t),t,226,1,F.rule(c),1250,30000,{},[],c),answer)
            dispatch.assert_called_once()
    def test_missing_required_pairs_no_breadth_signal(self):
        t=tape();t.q[:,:,:]=np.nan;c=config('EN165',lookback=5,pairs=5,agreement=.8);self.assertFalse(P.breadth(t,c).any())
    def test_common_vol_increase_has_no_direction(self):
        t=tape();t.q[:,:,:4]=np.arange(t.n)[:,None,None]+10;t.q[:,:,4]=100000;c=config('EN165',lookback=5,pairs=3,agreement=.6);self.assertFalse(P.breadth(t,c).any())
    def test_new_entry_prefix_same_after_future_mutation(self):
        a=tape();b=tape();b.q[231:,:,:4]*=9;b.f[231:]*=.1;b.x[231:]*=5
        for c in [config('EN165',lookback=5,pairs=3,agreement=.6),config('EN166',approach_noise=.5,premium_confirmation=1,hold=12)]:
            self.assertTrue(np.array_equal(P.signal(a,c)[:231],P.signal(b,c)[:231]))
    def test_breadth_can_fire_without_native_signal(self):
        t=tape();t.f[:,3]=25000+np.arange(t.n)*.4;t.q[:,:,4]=100000
        for j,d in enumerate(t.kinds):
            v=5+np.maximum(0,np.arange(t.n)-210)*(.6 if d==1 else -.2)
            t.q[:,j,:4]=np.maximum(1,v)[:,None]
        c=config('EN165',lookback=5,pairs=3,agreement=.6)
        self.assertTrue(P.breadth(t,c).any())
    def test_crossing_can_fire(self):
        t=tape();t.close[:]=24990;t.close[225:]=25001;t.f[:,3]=t.close+30;t.noise13[:]=2;t.q[:,:,4]=100000
        for j,d in enumerate(t.kinds):t.q[:,j,:4]=(5+np.maximum(0,np.arange(t.n)-210)*.2)[:,None]
        c=config('EN166',approach_noise=0,premium_confirmation=1,hold=12)
        self.assertNotEqual(P.crossing(t,c)[0][225],0)
    def test_wallet_halt_never_resets(self):self.assertEqual(E.lab9.scale_of(4000),0)

class Models(unittest.TestCase):
    def rows(self):return [dict(day='2024-%02d-%02d'%(1+i//28,1+i%28),x=[1,2,3,4,5],delta={'24':100.}) for i in range(110)]
    def test_future_training_labels_excluded(self):
        p=M.predictor(self.rows(),'2024-02-01',24,10);self.assertEqual(len(p.rows),28);self.assertEqual(p.choose([1,2,3,4,5]),'BANK')
    def test_threshold_never_weakened(self):
        p=M.predictor(self.rows()[:99],'2025-01-01',24,10);self.assertEqual(p.choose([1,2,3,4,5]),'BANK');self.assertEqual(p.qualified,0)
    def test_positive_control_trains(self):
        p=M.predictor(self.rows(),'2025-01-01',24,10);self.assertEqual(p.choose([1,2,3,4,5]),'CONTINUE');self.assertEqual(p.qualified,1)
    def test_bad_feature_banks(self):self.assertEqual(M.predictor(self.rows(),'2025-01-01',24,10).choose([np.nan]*5),'BANK')

class PositiveControls(unittest.TestCase):
    def test_same_engine_supports_hero_both_directions(self):
        for d in (1,-1):
            t=tape();j=int(np.flatnonzero(t.kinds==d)[0]);t.q[:,j,:4]=5;t.q[:,j,4]=100000
            for z,v in enumerate((5,7,10,14,25,45,70)):t.q[226+z,j,:4]=v
            t.q[233:,j,:4]=70;sig=np.zeros(t.n,np.int8);sig[225]=d;r=replace(F.native(),target=9,split=False,hold=60,underlying_stop=0,arm=99,lock_arm=0)
            with patch.object(F,'rule',return_value=r),patch.object(P,'pick',return_value=(j,1,10)):
                a=E.run_day(t,config(),direct=sig)
            self.assertGreater(a['net'],3000)

if __name__=='__main__':unittest.main()

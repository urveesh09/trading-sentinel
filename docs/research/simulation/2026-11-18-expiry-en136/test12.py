"""Outcome-independent mechanics, causal boundaries and whole-family rehearsal."""
from copy import deepcopy
from dataclasses import replace
import json,unittest
from unittest.mock import patch
import numpy as np
import round12
import test11 as T,engine12 as E,policies12 as P,families12 as F,learn12 as L,basket12 as K
from packet12 import Exit
from seconds12 import persistent

def tape():
    t=T.tape();t.und='NIFTY';t.signals12={};t.innovation12={};t.sec12={};t.active_second12=False
    t.q9={'REF':.1};t.oi8=np.tile(np.linspace(100.,300.,len(t.strikes)),(t.n,1));t.oi_source8={'available':True}
    return t
def conf(f='EN136',**x):
    return F.Config('TEST',f,dict(calls='NONE',puts='NONE',hold=8,management='BANK_ALL_100',**x),'S')
def dump(x):return json.dumps(x,sort_keys=True,default=lambda v:v.item() if isinstance(v,np.generic) else str(v))

class Orders(unittest.TestCase):
    def test_registry124_unique(self):
        r=F.registry();self.assertEqual(sum(c.kind=='CELL' for c in r),124);self.assertEqual(len(r),len({c.id for c in r}))
    def test_literal_anchors(self):
        self.assertEqual(F.anchor('S').id,'EN126:0002');self.assertEqual(F.anchor('T').id,'EN129:0011')
    def test_source_gate(self):
        c=conf();self.assertIsNone(F.source_gate(c,'SENSEX'));c.settings['calls']='AGREE'
        self.assertIsNotNone(F.source_gate(c,'SENSEX'));self.assertIsNotNone(F.source_gate(F.Config('P','EN143',{}),'NIFTY'))
    def test_pending_exit_restart(self):
        t=tape();c=conf();c.settings['override']={'hold':1,'target':100.,'arm':100.}
        full=E.run_day(t,c,sell_delay=3);part=E.run_day(t,c,sell_delay=3,stop_at=230)
        resumed=E.run_day(t,c,sell_delay=3,state=json.loads(dump(part['state'])))
        self.assertEqual(dump(full),dump(resumed))
    def test_prefix_unchanged(self):
        t=tape();c=conf();a=E.run_day(t,c,stop_at=230)
        t.q[230:,:,:4]*=4;b=E.run_day(t,c,stop_at=230);self.assertEqual(dump(a),dump(b))
    def test_no_entry_halt(self):self.assertEqual(E.run_day(tape(),conf(),budget=0)['trades'],0)
    def test_exit_during_halt(self):
        t=tape();c=conf();p=E.run_day(t,c,stop_at=228)['state'];self.assertIsNotNone(p['pos'])
        z=E.run_day(t,c,state=p,budget=0);self.assertIsNone(z['state']['pos'])
    def test_actual_delayed_fill(self):
        t=tape();c=conf();c.settings['override']={'hold':1,'target':100.,'arm':100.}
        z=E.run_day(t,c,sell_delay=2);sell=next(e for e in z['positions'][0]['events'] if e['side']=='SELL')
        self.assertEqual(sell['i'],sell['decision_i']+3)
    def test_unresolved_is_not_sale(self):
        t=tape();c=conf();s=E.run_day(t,c,stop_at=228)['state'];j=s['pos']['j'];t.q[228:,j,4]=0
        z=E.run_day(t,c,state=s);self.assertEqual(z['unresolved'],1);self.assertGreaterEqual(z['net'],-2500)
    def test_capacity_once(self):
        t=tape();sp=E.L4.spec_of(t);t.q[230,10,4]=sp.lot*5;used={}
        self.assertEqual(E.execute(sp,t,230,10,'BUY','ordinary',1,used)[0],1)
        self.assertEqual(E.execute(sp,t,230,10,'SELL','ordinary',1,used)[0],0)

class Mechanisms(unittest.TestCase):
    def test_recovery_whole_lots(self):
        t=tape();sp=E.L4.spec_of(t);p=E.run_day(t,conf(),stop_at=228)['state']['pos'];p['entry']=10.;p['open']=2;p['lots']=2;p['fees']=sp.order
        n=P.recover_quantity(sp,p,20.,0.);self.assertIn(n,(1,2));self.assertEqual(P.recover_quantity(sp,p,20.,1e9),2)
    def test_banking_single_lot_sells_all(self):
        t=tape();sp=E.L4.spec_of(t);p=E.run_day(t,conf(),stop_at=228)['state']['pos'];p['lots']=p['open']=1;p['reserve0']=1000.;p['entry_i']=240
        c=F.Config('ONE','EN138',dict(target_pct=100,realized_floor_R=.5),'S');r=F.config_rule(c)
        reason,n=P.manage(sp,t,241,p,r,p['entry']*2.1,t.q[241,p['j']],c)
        self.assertEqual(n,1)
    def test_missing_innovation_blocks(self):
        t=tape();t.oi8[:]=np.nan
        c=F.Config('OI','EN139',dict(innovation_minutes=3,condition='INCREMENT_ONLY',scope='BOTH'),'T')
        self.assertEqual(np.count_nonzero(P.signal(t,c)),0)
    def test_oi_future_prefix(self):
        t=tape();a=P.innovation(t,3).copy();t.oi8[250:]*=100;t.innovation12={};b=P.innovation(t,3)
        np.testing.assert_equal(a[:250],b[:250])
    def test_persistence_resets_on_gap(self):
        self.assertEqual(persistent(True,False,14),0);self.assertEqual(persistent(True,True,14),15)
    def test_basket_room_and_lots(self):
        t=tape();c=F.Config('B','EN140',dict(allocation='MIXED',reserve_ceiling=1250),'S');sp=E.L4.spec_of(t)
        p=K.plan(sp,t,226,1,c,1250,30000)
        if p:self.assertLessEqual(sum(n for j,n,px in p),3);self.assertLessEqual(sum(E.L4.reserve(sp,px,n) for j,n,px in p),1250.01)
    def test_basket_restart(self):
        t=tape();c=F.Config('B','EN140',dict(allocation='LEGACY_ONLY',reserve_ceiling=1250),'S')
        full=K.run_day(t,c);part=K.run_day(t,c,stop_at=229);z=K.run_day(t,c,state=json.loads(dump(part['state'])))
        self.assertEqual(dump(full),dump(z))
    def test_basket_loss_no_depth(self):
        t=tape();c=F.Config('B','EN140',dict(allocation='LEGACY_ONLY',reserve_ceiling=1250),'S')
        part=K.run_day(t,c,stop_at=228);self.assertIsNotNone(part['state']['parent'])
        for p in part['state']['parent']['children']:t.q[228:,p['j'],4]=0
        z=K.run_day(t,c,state=part['state']);self.assertGreaterEqual(z['net'],-1250.05)
    def test_two_child_restart_and_no_third_buy(self):
        t=tape();js=list(np.flatnonzero(t.kinds==1)[:2]);c=F.Config('B','EN140',dict(allocation='MIXED',reserve_ceiling=1250),'S')
        for j in js:t.q[:,j,:]=[4.5,4.6,4.4,4.5,6500]
        picks=[(int(j),1,5.2) for j in js]
        with patch.object(K,'plan',return_value=picks):
            whole=K.run_day(t,c);part=K.run_day(t,c,stop_at=228)
            self.assertEqual(len(part['state']['parent']['children']),1);self.assertIsNotNone(part['state']['pending'])
            resumed=K.run_day(t,c,state=json.loads(dump(part['state'])))
        self.assertEqual(dump(whole),dump(resumed));self.assertEqual(whole['intents'],2)
        self.assertEqual(len(whole['positions'][0]['children']),2)
    def test_second_buy_failure_keeps_owned_child(self):
        t=tape();js=list(np.flatnonzero(t.kinds==1)[:2]);c=F.Config('B','EN140',dict(allocation='MIXED',reserve_ceiling=1250),'S')
        for j in js:t.q[:,j,:]=[4.5,4.6,4.4,4.5,6500]
        picks=[(int(j),1,5.2) for j in js]
        with patch.object(K,'plan',return_value=picks):
            part=K.run_day(t,c,stop_at=228);t.q[228:,js[1],4]=0
            out=K.run_day(t,c,state=part['state'])
        self.assertEqual(out['intents'],2);self.assertEqual(out['rejected'],1)
        self.assertEqual(len(out['positions'][0]['children']),1);self.assertGreaterEqual(out['net'],-1250.05)

class Models(unittest.TestCase):
    def rows(self):return [dict(date=k,day=str(k),base=b,net=(k%3-1)*50,funded=k%2==0) for k in range(100) for b in ('S','T')]
    def test_controller_prior_only(self):
        rows=self.rows();m=L.controller_model(rows,80,'EXPANDING','NET_R')
        changed=[dict(r,net=1e9) if r['date']>=80 else r for r in rows]
        self.assertEqual(dump(m),dump(L.controller_model(changed,80,'EXPANDING','NET_R')))
    def test_controller_support(self):self.assertFalse(L.controller_model(self.rows(),20,'EXPANDING','NET_R')['ready'])
    def test_controller_fallback(self):
        c=F.Config('M','EN144',dict(fallback='T'),'S');self.assertEqual(L.controller_action(c,None),'T')
    def test_continuation_support(self):self.assertIsNone(L.continuation_model([],self.rows(),'S',1,90))
    def test_continuation_ignores_future(self):
        rows=[dict(date=i,base='S',h=1,x=[i%3,i%4,0],y=.1) for i in range(45)]
        a=L.continuation_model(rows,self.rows(),'S',1,40)
        b=L.continuation_model([dict(r,y=-9.) if r['date']>=40 else r for r in rows],self.rows(),'S',1,40)
        self.assertEqual(dump(a),dump(b))

class FineTime(unittest.TestCase):
    def fixture(self):
        t=tape();p=E.run_day(t,conf(),stop_at=228)['state']['pos'];j=p['j']
        t.sec12[j]=np.repeat(t.q[:,j],60,axis=0);t.sec_future12=np.repeat(t.f[:,3],60)
        t.seconds_delay12=0
        return t,p,j
    def test_target_fill_can_gap_below_target(self):
        from seconds12 import overlay
        t,p,j=self.fixture();a=t.sec12[j];k=228*60+5;entry=p['entry']
        a[k,:4]=entry*2.2;a[k+1,:4]=entry*.5;a[:,4]=65000
        c=F.Config('F','EN137',dict(target_pct=100,observation='1SECOND_CLOSE'),'S')
        overlay(E.L4.spec_of(t),t,228,p,{},c,'ordinary')
        self.assertEqual(p['open'],0);e=p['events'][-1]
        self.assertEqual(e['fill_second'],k+1);self.assertLess(e['price'],entry)
    def test_gap_breaks_persistent_stop(self):
        from seconds12 import overlay
        t,p,j=self.fixture();a=t.sec12[j];k=228*60;a[k:k+14,:4]=p['stop']*.9
        a[k+14]=np.nan;a[k+15:k+29,:4]=p['stop']*.9
        c=F.Config('F','EN142',dict(persistence_seconds=15,confirmation='PREMIUM_ONLY'),'S')
        before=len(p['events']);overlay(E.L4.spec_of(t),t,228,p,{},c,'ordinary')
        self.assertEqual(len(p['events']),before)

class Packets(unittest.TestCase):
    def packet(self,**kw):return dict(received=100.,source=100.,bids=[(10.,130)],**kw)
    def test_only_whole_lots(self):
        a=Exit(100,2,65,1,'ONE_TICK');self.assertEqual(a.observe(dict(received=100.,source=100.,bids=[(10.,1)])),[])
    def test_stale_quote(self):
        a=Exit(100,2,65,1,'ONE_TICK');self.assertEqual(a.observe(dict(received=102.,source=100.,bids=[(10.,65)])),[])
    def test_consumption_restart(self):
        a=Exit(100,2,65,3,'ONE_TICK');self.assertEqual(len(a.observe(self.packet())),2)
        b=Exit(**json.loads(dump(a.snapshot())));self.assertEqual(b.observe(self.packet()),[])
    def test_stop_preempts_deadline(self):
        a=Exit(100,5,65,1,'ONE_TICK');a.observe(self.packet(),mandatory=True);self.assertTrue(a.urgent)
    def test_missing_bid_stays_pending(self):
        a=Exit(100,0,65,1,'ONE_TICK');a.observe(dict(received=100,source=100,bids=[]));self.assertEqual(a.remaining,1)

class Pipeline(unittest.TestCase):
    def test_all_ten_families_synthetic_before_freeze(self):
        for fam in range(136,146):
            c=next(c for c in F.registry() if c.family=='EN'+str(fam) and c.kind=='CELL')
            if fam==143:continue  # packet engine separately exercised above
            t=tape()
            if fam in (137,142):
                # Synthetic seconds are solely a mechanics fixture, never history.
                for j in range(len(t.strikes)):t.sec12[j]=np.repeat(t.q[:,j],60,axis=0)
                t.sec_future12=np.repeat(t.f[:,3],60);t.active_second12=True
            out=K.run_day(t,c) if fam==140 else E.run_day(t,c)
            self.assertGreaterEqual(out['net'],-2500.05,fam)

if __name__=='__main__':unittest.main()

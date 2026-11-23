"""Synthetic acceptance: cash/risk/causality/lot/restart invariants, not alpha."""
import unittest,math
from types import SimpleNamespace
from dataclasses import replace
from unittest.mock import patch
import numpy as np
from round18 import X,A,L4
import families17 as F,risk17 as R,engine18 as E,data18 as D,inventory17 as I,manage18 as M

def fixture(prices=None,volume=65000):
    n=90;minute=np.arange(750,750+n);p=np.full(n,10.) if prices is None else np.array(prices,dtype=float)
    index=1000+np.arange(n)*.2;f=np.column_stack([index,index+.1,index-.1,index,np.full(n,10000)])
    q=np.empty((n,3,5))
    for j,k in enumerate((1.,1.8,.6)):
        q[:,j,0]=p*k;q[:,j,1]=p*k*1.01;q[:,j,2]=p*k*.99;q[:,j,3]=p*k;q[:,j,4]=volume
    t=SimpleNamespace(day='SYNTHETIC',und='NIFTY',n=n,minute=minute,close=index,f=f,q=q,
        strikes=np.array([1050.,1000.,1100.]),kinds=np.ones(3,dtype=int),symbols=['C1050','C1000','C1100'],
        features={10:np.column_stack([np.ones((n,4)),np.ones(n)])},sigma15=np.full(n,.1),cache17={},null17={})
    r=X.E.rule11(hold=12,flat=830,end=820,start=780,stop=.35,underlying_stop=10000,arm=10000,lock_arm=0.,split=False,target=10000,look=10)
    plan=dict(i=32,d=1,r=r,meta=dict(sleeve15='LATE'),tag='SYNTHETIC',j=0,limit=11.,atr=1.,parent='LEASE')
    return t,plan

def initialize(t,i,p,c):
    p.update(mechanisms15=[],mechanisms14=[],mechanisms13=[],net_history15=[],peak_net15=-p['reserve'],parent15=A.F.parent(c,t),risk0_14=p['reserve'])

def config(f,control=''):
    return next(c for c in F.registry() if c.family==f and c.kind=='CELL') if not control else next(c for c in F.registry() if c.family==f and c.control==control)

def run(t,plan,c,**kwargs):
    with patch.object(D,'plans',return_value={32:plan}),patch.object(A.P,'open_parent',side_effect=initialize):
        return E.run_day(t,c,**kwargs)

class CashTests(unittest.TestCase):
    def test_full_premium_and_one_sell_order_per_lot_fit(self):
        sp=L4.SPECS['NIFTY'];b=R.create(3000000,1000000);n=R.fit(sp,7.7,1000000,3000000);self.assertEqual(n,19)
        R.buy(b,sp,7.7,n,dict(i=0,pid='a'))
        for z in range(n):R.sell(b,sp,0.,1,dict(i=z+1,pid='a'))
        self.assertGreaterEqual(b['cash']-b['opening'],-1000000);self.assertEqual(b['escrow'],0);self.assertLessEqual(R.committed(b),1000000)
    def test_large_variable_sale_fees_are_paid_from_proceeds(self):
        sp=L4.SPECS['NIFTY'];b=R.create(3000000,1000000);R.buy(b,sp,7.7,19,dict(i=0))
        R.sell(b,sp,149.1,19,dict(i=1));self.assertGreater(b['sell_variable'],0);self.assertGreater(b['cash'],b['opening']);R.check(b)
    def test_pending_orders_share_one_budget(self):
        b=R.create(3000000,1000000);R.pending(b,600000)
        with self.assertRaises(AssertionError):R.pending(b,500000)
    def test_stops_and_unrealized_gains_cannot_change_room(self):
        sp=L4.SPECS['NIFTY'];b=R.create(3000000,1000000);R.buy(b,sp,10.,5,dict(i=0));old=R.room(b)
        self.assertGreater(R.liquidation(b,sp,[dict(open=5,j=0)],{0:100.}),b['cash']);self.assertEqual(R.room(b),old)
    def test_actual_sale_does_not_recycle_purchase_premium(self):
        sp=L4.SPECS['NIFTY'];b=R.create(3000000,1000000);R.buy(b,sp,100.,1,dict(i=0));premium=b['premium'];R.sell(b,sp,200.,1,dict(i=1))
        self.assertEqual(b['premium'],premium);self.assertGreater(R.committed(b),premium);self.assertLess(R.room(b),1000000-premium)
    def test_cash_fraction_after_losses(self):
        s=dict(day_ceiling=10000)
        self.assertEqual([R.allowance(s,x,0)[0] for x in (3000000,2000000,1000000)],[1000000,666666,333333])
    def test_legacy_and_explicit_wider_brakes(self):
        self.assertEqual([R.scale(v) for v in (0,1500,3000,4000)],[1.,.5,.25,0.])
        self.assertEqual(R.scale(4000,'PROPORTIONAL_4X'),1.);self.assertEqual(R.scale(16000,'PROPORTIONAL_4X'),0.)
    def test_liquid_floor_uses_cash_not_a_stop(self):
        s=dict(controller='LIQUID_FLOOR20000',cash_ceiling='FIXED10000')
        self.assertEqual(R.allowance(s,2200000,0)[0],200000);self.assertEqual(R.allowance(s,1900000,0)[0],0)
    def test_above_initial_wallet_still_capped(self):self.assertEqual(R.allowance({},5000000,0)[0],1000000)
    def test_profit_sweep_rounds_down_to_paise(self):
        self.assertEqual(R.sweep(2001,0),1000);self.assertEqual(R.sweep(-100,1000),1000);self.assertEqual(R.sweep(4001,0,0),0)
    def test_variable_sell_charge_is_covered_by_positive_proceeds(self):
        for sp in L4.SPECS.values():
            self.assertGreaterEqual(sp.sell_rate,0);self.assertLess(sp.sell_rate,.5)
            for px in (0.,.05,.1,1.,7.7,149.1,1000.):
                for n in (1,3,19):
                    variable=R.fee(sp,px,n,False)-R.paise(sp.order);self.assertLessEqual(variable,R.paise(px*n*sp.lot));self.assertGreaterEqual(variable,0)

class LifecycleTests(unittest.TestCase):
    def test_next_open_and_actual_clock(self):
        t,p=fixture();a=run(t,p,config(186));buys=[e for e in a['bank']['events'] if e['side']=='BUY'];self.assertTrue(buys)
        self.assertEqual(buys[0]['i'],33);self.assertEqual(a['groups'][0]['entry_minute'],782.)
    def test_late_fill_rejected_at_cutoff(self):
        t,p=fixture();p['r']=replace(p['r'],end=783);a=run(t,p,config(186),entry_delay=1)
        self.assertEqual(a['trades'],0);self.assertEqual(a['bank']['events'],[])
    def test_limit_rejection_does_not_consume_or_charge(self):
        t,p=fixture();t.q[33,:,0]=100.;a=run(t,p,config(186));self.assertEqual(a['trades'],0);self.assertEqual(a['net'],0)
    def test_partial_buy_is_whole_lots(self):
        t,p=fixture();t.q[33,:,4]=325.;c=next(c for c in F.registry() if c.family==186 and c.kind=='CELL' and c.x['lot_cap']=='RESERVE_CAPACITY' and c.x['day_ceiling']==10000)
        a=run(t,p,c);self.assertEqual(a['groups'][0]['original_lots'],1)
    def test_zero_budget_no_trade(self):
        t,p=fixture();a=run(t,p,config(186),budget=0);self.assertEqual(a['net'],0);self.assertEqual(a['bank']['events'],[])
    def test_gap_can_exceed_stop_but_not_reserved_capital(self):
        t,p=fixture();t.q[35:,:,:4]=.05;a=run(t,p,config(186));self.assertGreaterEqual(a['net'],-10000);self.assertLess(a['net'],0)
    def test_exit_retry_with_missing_volume(self):
        t,p=fixture();p['r']=replace(p['r'],flat=790);t.q[41:45,:,4]=0;a=run(t,p,config(186));s=[e for e in a['bank']['events'] if e['side']=='SELL']
        self.assertTrue(s);self.assertGreaterEqual(s[0]['i'],45)
    def test_unresolved_uses_full_premium_writeoff(self):
        t,p=fixture();t.q[34:,:,4]=0;a=run(t,p,config(186));self.assertEqual(a['unresolved'],1);self.assertGreater(a['assumed_writeoff'],0);self.assertLess(a['net'],0)
    def test_json_restart_with_pending_buy(self):
        t,p=fixture();c=config(186);full=run(t,p,c);part=run(t,p,c,stop_at=33);state=E.decode(E.encode(part['state']));resumed=run(t,p,c,state=state)
        self.assertEqual(full['bank'],resumed['bank']);self.assertEqual(full['trace'],resumed['trace']);self.assertEqual(full['net'],resumed['net'])
    def test_json_restart_with_open_inventory(self):
        t,p=fixture();c=config(186);full=run(t,p,c);part=run(t,p,c,stop_at=38);state=E.decode(E.encode(part['state']));self.assertIs(state['groups'][0]['anchor'],state['groups'][0]['positions'][0]);a=run(t,p,c,state=state)
        self.assertEqual(full['bank'],a['bank']);self.assertEqual(full['marks'],a['marks'])
    def test_adds_are_paid_for_and_keep_original_R(self):
        prices=np.full(90,10.);prices[34:]=np.linspace(12,34,56);t,p=fixture(prices);a=run(t,p,config(187));buy=[e for e in a['bank']['events'] if e['side']=='BUY']
        self.assertGreater(len(buy),1);self.assertLessEqual(a['bank']['max_committed'],1000000);g=a['groups'][0]
        self.assertEqual(g['R'],R.rupees(R.reserve(L4.SPECS['NIFTY'],buy[0]['price'],buy[0]['lots'])));self.assertGreater(g['R'],0)
    def test_runaway_add_is_rejected_above_limit(self):
        prices=np.full(90,10.);prices[34:]=np.linspace(12,100,56);t,p=fixture(prices);a=run(t,p,config(187))
        self.assertTrue(any(e['event']=='BUY_REJECT' for e in a['trace']));self.assertEqual(sum(e['side']=='BUY' for e in a['bank']['events']),1)
    def test_restart_after_paid_additions(self):
        prices=np.full(90,10.);prices[34:]=np.linspace(12,34,56);t,p=fixture(prices);c=config(187);full=run(t,p,c);part=run(t,p,c,stop_at=57)
        self.assertGreater(sum(e['side']=='BUY' for e in part['state']['bank']['events']),1)
        resumed=run(t,p,c,state=E.decode(E.encode(part['state'])));self.assertEqual(full['bank'],resumed['bank']);self.assertEqual(full['trace'],resumed['trace'])
    def test_added_winner_can_gap_to_full_loss(self):
        prices=np.full(90,10.);prices[34:57]=np.linspace(12,25,23);prices[57:]=.05;t,p=fixture(prices);a=run(t,p,config(187))
        self.assertGreater(sum(e['side']=='BUY' for e in a['bank']['events']),1);self.assertGreaterEqual(a['net'],-10000);self.assertGreater(a['bank']['premium'],0)
    def test_core_and_wing_are_separate_paid_inventory(self):
        t,p=fixture();a=run(t,p,config(192));self.assertEqual(len(a['groups']),2);self.assertEqual({g['cid'] for g in a['groups']},{1})
        self.assertEqual(a['trades'],1);self.assertEqual(len({p['pid'] for g in a['groups'] for p in g['positions']}),2)
    def test_multiple_lots_bank_only_after_real_sale(self):
        prices=np.full(90,10.);prices[34:]=22.;t,p=fixture(prices);a=run(t,p,config(188));g=a['groups'][0]
        self.assertTrue(g.get('banked'));sales=[e for e in a['bank']['events'] if e['side']=='SELL'];self.assertGreater(len(sales),1)
        bank_events=[e for e in g['mechanisms'] if e['kind']=='BANK_FILLED'];self.assertEqual(bank_events[0]['i'],sales[0]['i'])
    def test_one_lot_cannot_sell_a_half(self):
        prices=np.full(90,10.);prices[34:]=22.;t,p=fixture(prices);a=run(t,p,config(188),budget=1000);g=a['groups'][0]
        self.assertEqual(g['original_lots'],1);self.assertFalse(g.get('banked',False));self.assertEqual(sum(e['side']=='SELL' for e in a['bank']['events']),1)
    def test_cash_translation_does_not_change_decisions(self):
        prices=np.full(90,10.);prices[34:]=np.linspace(12,34,56);t,p=fixture(prices);c=config(187);a=run(t,p,c,cash=30000);b=run(t,p,c,cash=10000)
        self.assertEqual(a['trace'],b['trace']);self.assertEqual(a['net'],b['net']);self.assertEqual(a['marked_worst'],b['marked_worst'])
    def test_liquidation_checks_confirmed_lots_only(self):
        t,p=fixture();part=run(t,p,config(186),stop_at=33);s=part['state'];self.assertTrue(s['pending']);self.assertEqual(s['bank']['events'],[]);self.assertEqual(I.positions(s),[])
    def test_missing_state_uses_base_size(self):
        t,p=fixture();t.f[22:33,3]=np.nan;a=run(t,p,config(194));self.assertTrue(a['groups']);self.assertLessEqual(a['bank']['max_committed'],250000)
    def test_no_stop_credit_in_growth_permission(self):
        prices=np.full(90,10.);prices[34:]=np.linspace(12,34,56);t,p=fixture(prices);a=run(t,p,config(196));self.assertLessEqual(a['bank']['max_committed'],1000000)
        for g in a['groups']:
            self.assertGreaterEqual(g['R'],0);self.assertLessEqual(g['adds'],2)
    def test_losing_core_never_adds(self):
        t,p=fixture(np.linspace(10,1,90));a=run(t,p,config(187));self.assertLessEqual(sum(e['side']=='BUY' for e in a['bank']['events']),1)
    def test_source_gap_breaks_confirmation(self):
        t,p=fixture();t.minute[40:]+=2;self.assertIsNone(D.at(t,40,1))
    def test_missing_contract_is_not_synthetic(self):
        t,p=fixture();t.strikes[1]=900.;self.assertIsNone(D.shifted(t,32,0,1,'ONE_NEARER'))
    def test_capacity_is_shared_per_event(self):
        t,p=fixture(volume=325);used={};n,px=I.execute(t,33,0,'BUY','ordinary',1,used);self.assertEqual(n,1);used[0]=1
        self.assertEqual(I.execute(t,33,0,'SELL','ordinary',1,used)[0],0)
    def test_all_family_positive_fixtures_have_cash_identity(self):
        prices=np.full(90,10.);prices[34:]=np.linspace(12,60,56)
        for f in range(186,201):
            with self.subTest(family=f):
                t,p=fixture(prices);a=run(t,p,config(f));cash=a['bank']['opening']
                for e in a['bank']['events']:cash+=e['premium']-e['fees'] if e['side']=='SELL' else -e['premium']-e['fees']
                self.assertEqual(cash,a['bank']['cash']);self.assertGreaterEqual(a['net'],-10000)
    def test_independent_lot_fee_and_mark_reconstruction(self):
        import run18,verify18
        prices=np.full(90,10.);prices[34:]=22.
        for f in range(186,201):
            cs=[c for c in F.registry() if c.kind=='CELL' and c.family==f]
            for c in (cs[0],cs[-1]):
                with self.subTest(family=f,cell=c.id):
                    t,p=fixture(prices);a=run(t,p,c);verify18.day(t,run18.trim(a))

class RegistryTests(unittest.TestCase):
    def test_finite_registration(self):self.assertEqual(sum(c.kind=='CELL' for c in F.registry()),188)
    def test_effective_brakes_remain_in_cache_identity(self):
        cs=[c for c in F.registry() if c.family==195 and c.kind=='CELL'];self.assertGreater(len({F.signature(c) for c in cs}),3)
    def test_bank_only_hysteresis_is_declared_alias(self):
        cs=[c for c in F.registry() if c.family==189 and c.kind=='CELL' and c.x['decision']=='BANK_ALL' and c.x['net_target_R']==1.]
        self.assertEqual(len({F.signature(c) for c in cs}),1)

class QuoteAvailabilityRegressionTests(unittest.TestCase):
    def test_thin_bar_cannot_supply_a_management_bid(self):
        import data17 as original
        t,p=fixture();t.q[40,0,4]=1
        self.assertIsNotNone(original.bid(t,40,0));self.assertIsNone(D.bid(t,40,0))
    def test_missing_bid_is_not_a_cash_progress_observation(self):
        t,p=fixture();p['r']=replace(p['r'],hold=1000);t.q[40,:,4]=0
        part=run(t,p,config(187),stop_at=42);g=part['state']['groups'][0]
        at=next(v for minute,v in g['history'] if minute==790.)
        self.assertIsNone(at)
    def test_thin_bar_cannot_create_a_profit_peak_for_admission(self):
        t,p=fixture();p['r']=replace(p['r'],hold=1000);t.q[40,:,:4]=1000.;t.q[40,:,4]=0
        before=run(t,p,config(197),stop_at=40);after=run(t,p,config(197),stop_at=41)
        self.assertEqual(before['state']['mark_peak'],after['state']['mark_peak'])
        self.assertFalse(after['state']['marks'][-1]['decision_fresh']);self.assertLess(after['state']['decision_mark'],0)
    def test_unknown_progress_anchor_does_not_authorize_a_lease(self):
        t,p=fixture();g=dict(d=1,history=[[float(t.minute[37]),None]])
        self.assertFalse(M.proof(t,40,g,100.))

if __name__=='__main__':unittest.main()

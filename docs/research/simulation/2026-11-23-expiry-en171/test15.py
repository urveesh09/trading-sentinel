from copy import deepcopy
from dataclasses import replace
from unittest.mock import patch
import json,unittest
import numpy as np
import round15 as V
import data15 as D,families15 as F,policies15 as P,engine15 as E,manage15 as M,signals15 as S,quote15 as Q
import test14 as OLD

def tape():return D.attach(OLD.tape())
def cfg(f='REF',parent='TAIL',**x):return F.Config('TEST',f,x,parent)
def cell(f):return next(c for c in F.registry() if c.family==f)
def ii(t,minute):return int(np.searchsorted(t.minute,minute))
def parent(t,c=None,d=1):
    c=c or cfg();r=P.rule(c,t);j=int(np.flatnonzero(t.kinds==d)[0]);i=ii(t,781)
    p=E.L4._open(E.L4.spec_of(t),t,i,r,j,1,5.,i-1,d,10.,1250,'TEST',{})
    p.update(clock15='strict',entry_minute15=780.,rule11=E.asdict(r),reserve0=p['reserve']);P.open_parent(t,i,p,c)
    return p,r,j
def financial(d):
    return [(p['j'],p['direction'],p['net'],[(e['i'],e['decision_i'],e['side'],e['lots'],e['price'],e['fees']) for e in p['events']]) for p in d['positions']]

class Registry(unittest.TestCase):
    def test_eighty_cells(self):self.assertEqual(sum(c.kind=='CELL' for c in F.registry()),80)
    def test_no_oi_substitute(self):self.assertEqual(F.gate(cell('EN176'),'SENSEX'),'OI_UNAVAILABLE')
    def test_quote_not_bar(self):
        with self.assertRaises(ValueError):E.run_day(tape(),cell('EN179'))
    def test_safe_aliases(self):
        a=next(c for c in F.registry() if c.id=='EN175:0001:NO_RETRY');self.assertEqual(F.signature(a),F.signature(cfg(parent='AUTO')))
    def test_late_only_permissions_not_an_alias_after_a_loss(self):
        cs=[c for c in F.registry() if c.family=='EN176' and c.settings.get('control')=='LATE_ONLY'];a=next(c for c in cs if c.settings['late_permission']=='ALWAYS');b=next(c for c in cs if c.settings['late_permission']=='DAY_NONNEGATIVE')
        self.assertNotEqual(F.signature(a),F.signature(b))
        t=tape();i=ii(t,885);t.base14['N'][i]=1;s=E.initial();s['closed']=[dict(net=-100.)]
        self.assertIsNotNone(P.decision(t,i,a,s,2500));self.assertIsNone(P.decision(t,i,b,s,2500))

class Clocks(unittest.TestCase):
    def test_age_from_fill_open_not_row_count(self):
        t=tape();p,r,j=parent(t);i=ii(t,788);self.assertEqual(M.age(t,i,p),8.)
        t.minute[i]+=4;self.assertEqual(M.age(t,i,p),12.)
    def test_native_timeout_actual_elapsed(self):
        t=tape();p,r,j=parent(t);r=replace(r,arm=99,lock_arm=0,target=99,underlying_stop=0)
        why,_=M.native(E.L4.spec_of(t),t,ii(t,788),p,r,5.,t.q[ii(t,788),j]);self.assertEqual(why,'TIME')
        self.assertEqual(p['entry_i'],ii(t,781))
    def test_missing_observations_do_not_extend_holding_age(self):
        t=tape();p,r,j=parent(t);drop=~np.isin(t.minute,[785,786,787]);t.minute=t.minute[drop];t.q=t.q[drop];t.f=t.f[drop];t.x=t.x[drop];t.close=t.close[drop];t.n=len(t.minute)
        i=ii(t,788);self.assertEqual(M.age(t,i,p),8.);self.assertLess(i-p['entry_i'],8)
    def test_legacy_parents_reproduce_original_cash(self):
        for b in ('TAIL','CROSS','SHARED','N','N_ONE','S','T'):
            t=tape();c=cfg(parent=b);a=E.run_day(t,c,clock='legacy');z=V.R14.day(t,P.template(b));self.assertEqual(financial(a),financial(z),b)
    def test_reference_and_000_exact(self):
        for und in ('NIFTY','SENSEX'):
            t=tape();t.und=und;c=cell('EN180');a=E.run_day(t,c);b=E.run_day(t,cfg(parent='COMBINED'));self.assertEqual(financial(a),financial(b))
    def test_future_mutation_no_prefix_change(self):
        for c in (cell('EN171'),cell('EN175'),cell('EN176'),cell('EN177'),cell('EN178')):
            t=tape();z=deepcopy(t);z.q[235:,:,:4]*=9;z.f[235:]*=.2;z.x[235:]*=3;z=D.attach(z)
            self.assertEqual(financial_prefix(E.run_day(t,c,stop_at=235)),financial_prefix(E.run_day(z,c,stop_at=235)),c.id)
    def test_new_sigma_excludes_current_and_future(self):
        t=tape();t.f[:,3]=np.arange(t.n);a=D.attach(t).sigma15.copy();t.f[230:,3]*=8;b=D.attach(t).sigma15
        self.assertTrue(np.array_equal(a[:231],b[:231],equal_nan=True))

def financial_prefix(d):
    s=d['state'];return json.dumps(dict(pos=s['pos'],closed=s['closed'],buy=s['buy'],sell=s['sell']),sort_keys=True,default=lambda a:a.item() if isinstance(a,np.generic) else a.tolist())

class Execution(unittest.TestCase):
    def test_restart_pending_exit(self):
        t=tape();c=cell('EN171');full=E.run_day(t,c,sell_delay=2);part=E.run_day(t,c,sell_delay=2,stop_at=230)
        state=json.loads(OLD.T.dump(part['state']));resumed=E.run_day(t,c,state=state,sell_delay=2);self.assertEqual(OLD.T.dump(full),OLD.T.dump(resumed))
    def test_existing_exits_work_when_new_budget_zero(self):
        t=tape();c=cell('EN171');part=E.run_day(t,c,stop_at=228);self.assertIsNotNone(part['state']['pos']);a=E.run_day(t,c,state=part['state'],budget=0);self.assertIsNone(a['state']['pos'])
    def test_no_bid_no_fill_and_full_loss_recorded(self):
        t=tape();c=cell('EN171');a=E.run_day(t,c,stop_at=228);j=a['state']['pos']['j'];t.q[228:,j,4]=0;z=E.run_day(t,c,state=a['state']);self.assertEqual(z['unresolved'],1);self.assertLess(z['assumed_writeoff'],2500)
    def test_gap_cannot_fill_floor_price(self):
        t=tape();c=cell('EN171');a=E.run_day(t,c,stop_at=228);s=a['state'];p=s['pos'];s['sell']=dict(qty=p['open'],reason='FLOOR',decided=227,due=228);t.q[228:,p['j'],:4]=1.
        z=E.run_day(t,c,state=s);e=z['positions'][0]['events'][1];self.assertLess(e['price'],2.)
    def test_all_bar_cells_whole_lot_pipeline(self):
        for c in F.registry():
            if c.kind!='CELL' or c.family=='EN179':continue
            z=E.run_day(tape(),c);self.assertGreaterEqual(z['net'],-2500.05,c.id);self.assertLessEqual(z['intents'],2)
            for p in z['positions']:self.assertTrue(all(isinstance(e['lots'],int) for e in p['events']))
    def test_actual_cash_hero_calls_and_puts(self):
        for d in (1,-1):
            t=tape();j=int(np.flatnonzero(t.kinds==d)[0]);t.q[:,j,:4]=5;t.q[:,j,4]=100000
            for k,value in enumerate((5,7,10,14,25,45,70)):t.q[226+k,j,:4]=value
            t.q[233:,j,:4]=70;a=np.zeros(t.n,np.int8);a[225]=d;c=cfg(parent='N_ONE')
            r=replace(P.rule(c,t),target=9,split=False,hold=60,underlying_stop=0,arm=99,lock_arm=0)
            with patch.object(P,'rule',return_value=r),patch.object(P,'pick',return_value=(j,1,10.)):
                z=E.run_day(t,c,direct=a)
            self.assertGreater(z['net'],3000)

class Management(unittest.TestCase):
    def test_modest_time_winner_can_earn_extension(self):
        t=tape();t.sigma15[:]=.1;t.f[:,3]=np.arange(t.n)*.2+25000;c=cell('EN171');p,r,j=parent(t,c);i=ii(t,788)
        p['net_history15']=[[785.,0.]];why,_=M.manage(E.L4.spec_of(t),t,i,p,r,7.5,t.q[i,j],c)
        self.assertIsNone(why);self.assertTrue(p['lease15']);self.assertLess(p['floor15'],.25*p['reserve'])
    def test_modest_stalled_winner_banks(self):
        t=tape();t.sigma15[:]=1;t.f[:,3]=25000;c=cell('EN171');p,r,j=parent(t,c);i=ii(t,788)
        self.assertEqual(M.manage(E.L4.spec_of(t),t,i,p,r,7.5,t.q[i,j],c)[0],'TIME')
    def test_lease_does_not_renew_without_progress(self):
        t=tape();t.sigma15[:]=1;t.f[:,3]=25000;c=cell('EN171');p,r,j=parent(t,c);i=ii(t,786);p.update(lease15=True,lease_due15=786.,floor15=0.)
        self.assertEqual(M.manage(E.L4.spec_of(t),t,i,p,r,7.5,t.q[i,j],c)[0],'LEASE_END15')
    def test_absolute_floor_works_without_future(self):
        t=tape();c=cell('EN171');p,r,j=parent(t,c);i=ii(t,785);t.f[i,:]=np.nan;p.update(lease15=True,lease_due15=799.,floor15=200.);p['stop']=1.
        self.assertEqual(M.manage(E.L4.spec_of(t),t,i,p,r,6.5,t.q[i,j],c)[0],'LEASE_FLOOR15')
    def test_protection_needs_underlying_damage(self):
        t=tape();t.sigma15[:]=1;t.f[:,3]=25000;c=cell('EN172');p,r,j=parent(t,c);i=ii(t,784);p.update(peak_net15=1000.,protect15=True,favourable15=25000.)
        self.assertIsNone(M.manage(E.L4.spec_of(t),t,i,p,r,9.2,t.q[i,j],c)[0]);p['favourable15']=25010.
        self.assertEqual(M.manage(E.L4.spec_of(t),t,i,p,r,9.2,t.q[i,j],c)[0],'DAMAGE_PROFIT15')
    def test_reversible_state_needs_two_bad_reads(self):
        t=tape();t.f[:,3]=25000;c=next(c for c in F.registry() if c.kind=='CELL' and c.family=='EN177' and c.settings['state_mode']=='REVERSIBLE');p,r,j=parent(t,c);p.update(state15='CONTINUE',floor15=0.)
        # Missing/zero path does not fabricate a reversal reading.
        for m in (784,785):self.assertIsNone(M.manage(E.L4.spec_of(t),t,ii(t,m),p,r,7.5,t.q[ii(t,m),j],c)[0])
        t.f[:,3]=26000-np.arange(t.n)
        self.assertIsNone(M.manage(E.L4.spec_of(t),t,ii(t,786),p,r,7.5,t.q[ii(t,786),j],c)[0])
        self.assertEqual(M.manage(E.L4.spec_of(t),t,ii(t,787),p,r,7.5,t.q[ii(t,787),j],c)[0],'STATE_CHANGED15')
    def test_probation_requires_option_loss_and_favourable_future(self):
        t=tape();t.sigma15[:]=1;c=cell('EN178');p,r,j=parent(t,c);i=ii(t,783);t.f[i,3]=t.f[p['entry_i'],0]+10.;p['stop']=1.
        self.assertEqual(M.manage(E.L4.spec_of(t),t,i,p,r,4.,t.q[i,j],c)[0],'PAYOFF_FAILURE15')
        p,r,j=parent(t,c);p['stop']=1.;t.f[i,3]=t.f[p['entry_i'],0]-10.
        self.assertIsNone(M.manage(E.L4.spec_of(t),t,i,p,r,4.,t.q[i,j],c)[0])

class Signals(unittest.TestCase):
    def crossing_tape(self):
        t=tape();t.close[:]=24990;t.f[:,3]=t.close+30;t.sigma15[:]=1;t.q[:,:,4]=100000
        for j in range(len(t.strikes)):t.q[:,j,:4]=(5+np.maximum(0,np.arange(t.n)-220)*.2)[:,None]
        a=ii(t,781);t.close[a:]=25002;t.f[a:,3]=t.close[a:]+30;return t,a
    def test_close_acceptance_uses_later_completed_bars(self):
        t,a=self.crossing_tape();c=cell('EN173');out,m=S.entries(t,c);self.assertFalse(out[a]);self.assertFalse(out[a+1]);self.assertTrue(out[a+2]);self.assertEqual(m[a+2]['event15']['inception'],a)
    def test_acceptance_cancels_failed_cross(self):
        t,a=self.crossing_tape();t.close[a+1:]=24990;t.f[a+1:,3]=25020;self.assertFalse((S.entries(t,cell('EN173'))[0]>0).any())
    def test_entries_completed_prefix_unchanged(self):
        t,a=self.crossing_tape();z=deepcopy(t);z.q[a+3:,:,:4]*=10;z.f[a+3:]*=.2
        self.assertTrue(np.array_equal(S.entries(t,cell('EN173'))[0][:a+3],S.entries(z,cell('EN173'))[0][:a+3]))
    def test_original_contract_control_preserves_picker(self):
        t=tape();c=next(c for c in F.registry() if c.id=='EN174:0001:ORIGINAL');sp=E.L4.spec_of(t);r=P.rule(c,t);m={}
        self.assertEqual(P.pick(sp,t,225,1,r,1250,30000,m,[],c),V.R14.P.pick(sp,t,225,1,r,1250,30000,{},[],P.template('CROSS')))
    def test_t_banker_does_not_require_s_signal(self):
        t=tape();i=ii(t,800);t.base14['S'][i]=0;t.base14['T'][i]=1;c=next(c for c in F.registry() if c.kind=='CELL' and c.family=='EN176' and c.settings['early_banker']=='T')
        self.assertIsNotNone(P.decision(t,i,c,E.initial(),2500))

class Retries(unittest.TestCase):
    def test_retry_is_second_submission_not_free_trade(self):
        t=tape();t.sigma15[:]=1;t.close[:]=25000;c=cell('EN175');r=P.rule(c,t);i=ii(t,781);j=int(np.flatnonzero(t.kinds==1)[0]);s=E.initial();s['intents']=1
        o=dict(meta={},j=j,d=1,rule=E.asdict(r),limit=17.,lots=1);P.on_intent(t,i,c,s,o);P.on_reject(t,i+1,c,s,o);z=P.retry_decision(t,i+1,c,s,2500)
        self.assertIsNotNone(z);self.assertTrue(z[2]['retry15']);self.assertIsNone(s['retry15'])
        s['intents']=2;P.on_reject(t,i+2,c,s,dict(o,meta=z[2]));self.assertIsNone(s['retry15'])
    def test_expired_retry_cannot_trade(self):
        t=tape();c=cell('EN175');s=E.initial();s['retry15']=dict(at=0,order=dict());s['intents']=1
        self.assertIsNone(P.retry_decision(t,225,c,s,2500));self.assertIsNone(s['retry15'])
    def test_missing_sigma_refuses_retry(self):
        t=tape();c=cell('EN175');i=225;j=0;s=E.initial();s['intents']=1;o=dict(meta={},j=j,d=1,rule=E.asdict(P.rule(c,t)),limit=17.,lots=1)
        P.on_intent(t,i,c,s,o);P.on_reject(t,i+1,c,s,o);self.assertIsNone(P.retry_decision(t,i+1,c,s,2500))

class Quotes(unittest.TestCase):
    def q(self,at=2,qty=65,price=10):return dict(received=at,exchange=at,bids=[(price,qty)])
    def sell(self):return Q.Sell(1,65,0,1,3,9.9,'OPT')
    def test_one_share_cannot_fill_one_lot(self):self.assertIsNone(self.sell().observe(self.q(qty=1)))
    def test_no_fill_before_arrival_or_with_stale_clock(self):
        s=self.sell();self.assertIsNone(s.observe(self.q(at=.5)));q=self.q(at=5);q['exchange']=1;self.assertIsNone(s.observe(q))
    def test_gap_below_limit_waits_then_uses_actual_bid(self):
        s=self.sell();self.assertIsNone(s.observe(self.q(at=2,price=5)));z=s.observe(self.q(at=4,price=4));self.assertEqual(z['price'],4.)
    def test_emergency_does_not_wait_for_profit_limit(self):self.assertEqual(self.sell().observe(self.q(price=5),emergency=True)['price'],5.)
    def test_same_depth_not_reused_across_restart_or_orders(self):
        b=Q.Book();b.own('OPT',2);b.submit('A',self.sell());self.assertIsNotNone(b.observe('A',self.q()));b=Q.Book(json.loads(json.dumps(b.snapshot())))
        b.submit('B',Q.Sell(1,65,2,2,5,None,'OPT'));self.assertIsNone(b.observe('B',self.q(at=3)));self.assertEqual(b.inventory['OPT'],1)
    def test_cannot_sell_unowned_lots(self):
        with self.assertRaises(AssertionError):Q.Book().submit('A',self.sell())
    def test_all_eight_quote_settings(self):
        for c in F.registry():
            if c.kind=='CELL' and c.family=='EN179':
                o=Q.order(c.settings,1,65,0,.25,10,.05,'TARGET',50,'OPT');self.assertIsNotNone(o.observe(self.q()))

if __name__=='__main__':unittest.main()

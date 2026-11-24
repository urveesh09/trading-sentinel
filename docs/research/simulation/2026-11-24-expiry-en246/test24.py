"""Synthetic and prefix/mechanics tests only. Never reads reserved-date outcomes."""
from copy import copy,deepcopy
from datetime import datetime,timedelta
from types import SimpleNamespace
from unittest.mock import patch
import json,sys,unittest
import numpy as np
import round24 as V
import run24 as Q
import families24 as F
import data24 as D
import signals24 as S
import clock24 as C
import hooks24 as H
import decisions24 as DC
import inventory24 as I
import engine24 as E
import risk17 as R
import verify21 as VF

BOOKS=Q.load();REG={c.id:c for c in F.registry()}

def synthetic(n=7200):
    start=12*3600+25*60;sec=np.arange(start,start+n);x=25000+np.arange(n)*.025+np.sin(np.arange(n)/20)*.2
    X=np.column_stack([x,x+.1,x-.1,x]);fu=X+20
    K=np.array([25000,25000,25050,25050,25100,25100,25150,25150],float);side=np.tile([1,-1],4)
    q=np.empty((n,len(K),5))
    for j in range(len(K)):
        p=10+.003*side[j]*(x-25000)
        q[:,j]=np.column_stack([p,p+.05,p-.05,p,np.full(n,65000.)])
    from data import Tape
    mm=sec[:n//60*60].reshape(-1,60)[:,-1]//60+1
    m=Tape('2026-11-17',D.aggregate(X),D.aggregate(fu),np.stack([D.aggregate(q[:,j]) for j in range(len(K))],axis=1),
           K,side,[str(j) for j in range(len(K))],[datetime(2026,11,17)+timedelta(minutes=int(z)) for z in mm],mm,0)
    m.und='NIFTY';m.sigma15=np.ones(m.n)
    t=SimpleNamespace(day='2026-11-17',und='NIFTY',n=n,native24=True,raw_seconds24=sec,seconds24=sec+2,
       minute=(sec+2)/60,x=X,f=fu,q=q,execution_q24=q.copy(),index_obs24=X.copy(),future_obs24=fu.copy(),option_obs24=q.copy(),
       close=X[:,3],strikes=K,kinds=side,symbols=m.symbols,minute_tape24=m,xage24=np.ones(n),fage24=np.ones(n),qage24=np.ones((n,len(K))),
       oi8=np.full((n,len(K)),1000.),features={k:np.full((n,8),5.) for k in (5,10,20,30)},sigma15=np.ones(n),
       now=[datetime(2026,11,17)+timedelta(seconds=int(z)) for z in sec+2],cache24={},cache17={},cache22={},null17={},parent_plans24={})
    return t

def truncate(t,k):
    z=copy(t);z.n=k+1;z.cache24={};z.cache22={};z.cache17={}
    for name in ('minute','seconds24','raw_seconds24','x','f','q','execution_q24','close','qage24','xage24','fage24','oi8','index_obs24','future_obs24','option_obs24','sigma15'):
        setattr(z,name,getattr(t,name)[:k+1].copy())
    z.features={w:a[:k+1].copy() for w,a in t.features.items()}
    return z

class Registry(unittest.TestCase):
    def test_cells(self):self.assertEqual(sum(c.kind=='CELL' for c in REG.values()),100)
    def test_families(self):self.assertEqual(sorted(F.AXES),list(range(246,261)))
    def test_central_exists(self):
        for n in F.AXES:self.assertIn(F.find(n,F.CENTRAL[n]),REG)
    def test_depth_not_invented(self):
        for c in REG.values():
            if c.family==259:self.assertEqual(Q.availability(c,True),'DEPTH_UNAVAILABLE')
    def test_reserved_guard(self):
        for u,d in D.RESERVED:
            with self.assertRaises(ValueError):D.load_native(u,d)
    def test_old_sources_not_changed(self):V.OLD.verify_freeze()

class Clock(unittest.TestCase):
    def test_noise_excludes_current(self):
        t=synthetic();i=2500;a=C.rms(t,i);t.close[i]+=1000;self.assertEqual(a,C.rms(t,i))
    def test_elapsed_lookup(self):
        t=synthetic();self.assertEqual(C.at(t,1000,3),820)
    def test_missing_is_not_flat(self):
        a=np.ones((10,4));a[2:8]=np.nan;b,age=D.asof(a,3)
        self.assertTrue(np.isnan(b[5]).all());self.assertEqual(age[5],5)
    def test_age_includes_receipt(self):
        a=np.ones((3,4));a[1]=np.nan;b,age=D.asof(a,2);self.assertEqual(list(age),[1,2,1])
    def test_efficiency_bounded(self):
        t=synthetic();t.close[2700:2704]=np.nan;e=C.efficiency(t,3000,10);self.assertIsNotNone(e);self.assertLessEqual(e,1)
    def test_long_gap_invalid(self):
        t=synthetic();t.close[2400:2440]=np.nan;self.assertIsNone(C.rms(t,2500))
    def test_fill_open_distinct_from_feature(self):
        t=synthetic();self.assertEqual(C.seconds(t,1)-round(C.open_minute(t,1)*60),2)
    def test_stale_bin_cannot_be_noise_observation(self):
        t=synthetic();ages=np.full(t.n,20.)
        self.assertIsNone(C.rms(t,3000,300,5,t.f[:,3],ages))

class Signals(unittest.TestCase):
    def test_trend_age(self):
        t=synthetic();short=S.trend(t,10,120)[0];long=S.trend(t,10,None)[0]
        self.assertTrue(len(long)>=len(short)>0)
    def test_opposite_not_same_context(self):
        t=synthetic();ev,ctx=S.trend(t)
        self.assertTrue(all(e['d']==ctx[i]['d'] for i,e in ev.items()))
    def test_cusum_refractory(self):
        t=synthetic();ix=sorted(S.impulse(t));self.assertTrue(all(C.seconds(t,b)-C.seconds(t,a)>=60 for a,b in zip(ix,ix[1:])))
    def test_prefix_trend(self):
        t=synthetic();k=3300;full=S.trend(t)[0];part=S.trend(truncate(t,k))[0]
        self.assertEqual({i:v for i,v in full.items() if i<=k},part)
    def test_prefix_other_events(self):
        for f in (248,249,250,251,252,256,257):
            t=synthetic();k=3300;c=REG[F.find(f,F.CENTRAL[f])];full=S.events(t,c);part=S.events(truncate(t,k),c)
            self.assertEqual({i:v for i,v in full.items() if i<=k},part,f)
    def test_mutating_future_does_not_change_past(self):
        t=synthetic();k=3300;want={i:e for i,e in S.trend(t)[0].items() if i<=k}
        t.cache24={};t.close[k+1:]+=10000;t.f[k+1:,3]-=10000
        self.assertEqual(want,{i:e for i,e in S.trend(t)[0].items() if i<=k})
    def test_option_pairs_need_both_sides(self):
        t=synthetic();t.q[:,:,3]=np.nan;self.assertFalse(S.option_response(t,3000,1)[0])
    def test_no_sensex_oi(self):
        t=synthetic();t.und='SENSEX';self.assertIsNone(S.oi_agree(t,3000,1,'CHANGE'))
    def test_direction_state_current_match(self):
        t=BOOKS['NIFTY'][0];old=S.state246(t,dict(policy='CURRENT_MATCH',ttl=180))
        for i,e in old.items():self.assertGreater(e['d']*(t.close[i]-t.close[i-10]),0)
    def test_cutoffs(self):
        t=synthetic(14000)
        for i in S.trend(t,age=None)[0]:self.assertTrue(780<=t.minute[i]<900)
    def test_real_native_prefix_all_setup_families(self):
        t=D.load_native('NIFTY','2026-11-17');k=int(np.searchsorted(t.minute,815));short=truncate(t,k)
        for family in (246,247,248,249,250,251,252,256,257):
            c=REG[F.find(family,F.CENTRAL[family])];a=S.events(t,c);b=S.events(short,c)
            self.assertEqual({i:z for i,z in a.items() if i<=k},b,family)
    def test_compression_acceptance_can_fire(self):
        t=synthetic();sec=t.seconds24;v=25000+2*np.sin(np.arange(t.n)/20)
        quiet=(sec>=46680)&(sec<46800);v[quiet]=25000+.03*np.sin(np.arange(quiet.sum()))
        run=sec>=46800;v[run]=25000+.08+.008*(sec[run]-46800)
        t.close[:]=v;t.f[:,3]=v+20;t.cache24={}
        self.assertTrue(S.compression(t,dict(ratio=.75,accept=15)))
    def test_pullback_reclaims_without_rearming_same_episode(self):
        t=synthetic();i0=2098;delta=t.seconds24-46800
        v=25000+np.interp(delta,[0,30,45,65],[0,3,2,4]);t.close[:]=v;t.f[:,3]=v+20
        contexts={int(i):dict(d=1,born=46800,episode=1) for i in S.grid(t,5)}
        start={i0:dict(d=1,born=46800,episode=1)}
        feat=dict(dx=1.,df=1.,er=.8,sx=1.,sf=1.,sn=1.)
        with patch.object(S,'trend',return_value=(start,contexts)),patch.object(S,'feature',return_value=feat):
            ev=S.pullback(t,dict(depth=.5,reclaim='LOCAL_PIVOT'))
        self.assertEqual(len(ev),1);self.assertGreater(min(ev),i0)
    def test_reversal_requires_opposite_acceptance(self):
        t=synthetic();i0=2098;delta=t.seconds24-46800
        v=25000+np.interp(delta,[0,50,130],[0,5,-3]);t.close[:]=v;t.f[:,3]=v+20
        start={i0:dict(d=1,born=46800,episode=1)};feat=dict(dx=1.,df=1.,er=.8,sx=1.,sf=1.,sn=1.)
        with patch.object(S,'trend',return_value=(start,{})),patch.object(S,'feature',return_value=feat):
            ev=S.reversal(t,dict(distance=1.,accept=15))
        self.assertEqual(len(ev),1);self.assertEqual(next(iter(ev.values()))['d'],-1)

class Money(unittest.TestCase):
    def setup_run(self,n=7200):
        t=synthetic(n);c=REG[F.find(247,F.CENTRAL[247])]
        p=S.make(t,2103,1,'TEST24');p.update(j=0,limit=12.,raw22=False)
        return t,c,{2103:p}
    def run_plan(self,t,c,pm,**kw):
        with Q.native_scope(t):return E.run(t,F.settings(c),F.signature(c),c.id,'adverse',30000,10000,entry_delay=2,sell_delay=2,planmap=pm,**kw)
    def test_order_arrives_after_information(self):
        t,c,pm=self.setup_run();z=self.run_plan(t,c,pm)
        self.assertTrue(z['bank']['events'])
        for e in z['bank']['events']:self.assertGreaterEqual(t.raw_seconds24[e['i']],C.seconds(t,e['decision_i'])+1)
    def test_no_observation_no_fill(self):
        t,c,pm=self.setup_run();t.execution_q24[:]=np.nan;z=self.run_plan(t,c,pm)
        self.assertEqual(z['bank']['events'],[]);self.assertEqual(z['bank']['pending'],0)
    def test_cash_cap_and_inventory(self):
        t,c,pm=self.setup_run();z=self.run_plan(t,c,pm);b=z['bank'];self.assertLessEqual(b['max_committed'],1000000)
        cash=b['opening'];inv={}
        for e in b['events']:
            n=e['lots'];self.assertIsInstance(n,int);self.assertGreater(n,0)
            inv[e['pid']]=inv.get(e['pid'],0)+(n if e['side']=='BUY' else -n);self.assertGreaterEqual(inv[e['pid']],0)
            cash+=(-e['premium']-e['fees']) if e['side']=='BUY' else e['premium']-e['fees'];self.assertEqual(cash,e['cash'])
        self.assertEqual(round((cash-b['opening'])/100,2),z['net'])
    def test_pending_reserve_is_not_credit(self):
        b=R.create(3000000,1000000);R.pending(b,500000);self.assertEqual(R.room(b),500000);self.assertEqual(R.free(b),2500000)
        R.release(b,500000);self.assertEqual(b['pending'],0)
    def test_whole_lots(self):
        t,c,pm=self.setup_run();t.execution_q24[:,:,4]=1;z=self.run_plan(t,c,pm);self.assertEqual(z['bank']['events'],[])
    def test_restart_identical(self):
        t,c,pm=self.setup_run();full=self.run_plan(t,c,pm)
        first=self.run_plan(t,c,pm,stop_at=2500);state=E.decode(E.encode(first['state']))
        resumed=self.run_plan(t,c,pm,state=state)
        # Internal states contain explicit NaN sentinels; persisted canonical bytes are the contract.
        self.assertEqual(E.encode(full),E.encode(resumed))
    def test_missing_future_does_not_block_hard_exit(self):
        t,c,pm=self.setup_run(14000);t.f[2200:]=np.nan;z=self.run_plan(t,c,pm)
        self.assertTrue(any(e['side']=='SELL' for e in z['bank']['events']))
    def test_partial_capacity_reused_once(self):
        t,c,pm=self.setup_run();i=2110;j=0;used={j:1};t.execution_q24[i,j,4]=325
        n,_=I.execute(t,i,j,'SELL','adverse',2,used);self.assertEqual(n,0)
    def test_native_scope_restores_globals(self):
        import data18
        old=data18.bid;t=synthetic()
        with Q.native_scope(t):self.assertIs(data18.bid,DC.bid)
        self.assertIs(data18.bid,old)
    def test_full_premium_sizing(self):
        sp=V.L4.NIFTY;n=R.fit(sp,18.8,250000,3000000)
        self.assertLessEqual(R.reserve(sp,18.8,n),250000)
    def test_original_controller_preserved(self):
        s=F.settings(REG['REF24:P21']);self.assertIsNone(s.get('risk21'))
    def test_alloff_financial_parity(self):
        t=next(t for t in BOOKS['NIFTY'] if t.day=='2024-03-28');off=REG[F.find(260,dict(stream=False,failure=False,stress_add=False))]
        a=Q.day(t,off);b=Q.day(t,REG['REF24:P21'])
        for k in ('bank','marks','net','trades','unresolved'):self.assertEqual(a[k],b[k])
    def test_late_arrival_cannot_enter_after_cutoff(self):
        t,c,_=self.setup_run(14000);i=9297;p=S.make(t,i,1,'CUTOFF24');p.update(j=0,limit=12.,raw22=False)
        z=self.run_plan(t,c,{i:p});self.assertEqual(z['bank']['events'],[])
    def test_partial_sales_each_pay_own_fee(self):
        t,c,pm=self.setup_run();t.execution_q24[2200:,:,4]=325;z=self.run_plan(t,c,pm)
        sells=[e for e in z['bank']['events'] if e['side']=='SELL'];buys=[e for e in z['bank']['events'] if e['side']=='BUY']
        self.assertEqual(len(buys),1);self.assertGreater(len(sells),1)
        self.assertEqual(sum(e['lots'] for e in sells),buys[0]['lots']);self.assertEqual(z['bank']['escrow'],0)
        self.assertTrue(all(e['lots']==1 for e in sells))
    def test_pending_add_cancel_releases_only_reserve(self):
        t=synthetic();b=R.create(3000000,1000000);R.pending(b,50000)
        st=dict(settings=dict(stress_add24=dict(allow=1000)),bank=b,pending=[dict(add=True,reservation=50000,plan=dict(d=-1),gid='C1')],trace=[])
        H.revalidate(t,3000,st);self.assertEqual(st['pending'],[]);self.assertEqual(b['pending'],0);self.assertEqual(b['cash'],3000000)
    def test_management_study_has_no_adds(self):
        c=REG[F.find(253,F.CENTRAL[253])];self.assertFalse(F.settings(c)['add']);self.assertEqual(F.comparator(c),'REF24:NO_ADD')
    def test_stress_sizing_has_matching_flat_comparator(self):
        c=REG[F.find(254,F.CENTRAL[254])];self.assertEqual(F.comparator(c),c.id+':FLAT')
    def test_floor_does_not_reset_after_loss(self):
        s=F.settings(REG['REF24:P21']);s=dict(s,risk21=dict(kind='PROTECTED',F0=22000,ratchet=.25));k=V.P22.K;state=k.new_state()
        k.allowance(s,3500000,0,state);floor=state['floor'];d,_=k.allowance(s,2100000,0,state)
        self.assertEqual(d,0);self.assertEqual(state['floor'],floor)
    def test_full_native_record_serializes(self):
        t=synthetic();c=REG[F.find(247,F.CENTRAL[247])];a=Q.clean(Q.score_one([t],c))
        p=Q.HERE/'_local/synthetic-record24.json';Q.atomic(p,a);b=Q.read(p)
        self.assertEqual(a,b)

if __name__=='__main__':
    res=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    Q.atomic(Q.HERE/'test24.json',dict(status='PASS' if res.wasSuccessful() else 'FAIL',tests=res.testsRun,
                                   failures=len(res.failures),errors=len(res.errors),reserved_outcomes_opened=False))
    raise SystemExit(0 if res.wasSuccessful() else 1)

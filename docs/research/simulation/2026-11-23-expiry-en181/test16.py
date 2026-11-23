from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace
import unittest
import numpy as np
import round16 as V
import run16 as R,families16 as F,policies16 as P,engine16 as E,signals16 as S,data16 as D
import test15 as T

def tape():
    t=T.tape();t.cache16={};t.null16={};return t
def cell(f,**filters):return next(c for c in F.registry() if c.kind=='CELL' and c.family=='EN'+str(f) and all(c.settings[k]==v for k,v in filters.items()))
def ref(b):return F.Config('REF:'+b,'REF',{},b,'REFERENCE')
def parent(t,c,qty=1):
    r=P.rule(c,t);j=int(np.flatnonzero(t.kinds==1)[0]);i=T.ii(t,781);p=E.L4._open(E.L4.spec_of(t),t,i,r,j,qty,5.,i-1,1,10.,1250.,'TEST',{})
    p.update(clock15='strict',entry_minute15=780.,rule11=E.asdict(r),reserve0=p['reserve']);P.open_parent(t,i,p,c);return p,r,j

class Registry(unittest.TestCase):
    def test45_cells_and_five_families(self):
        cs=[c for c in F.registry() if c.kind=='CELL'];self.assertEqual(len(cs),45);self.assertEqual(sorted({c.family for c in cs}),['EN'+str(i) for i in range(181,186)])
    def test_union_not_independent_book(self):self.assertEqual(F.gate(cell(185),'NIFTY'),'PORTFOLIO_ONLY');self.assertEqual(F.gate(cell(181),'BOTH'),'SINGLE_INDEX_ONLY')
    def test_bank_controls_ignore_unused_replacement_params(self):
        a=next(c for c in F.registry() if c.id=='EN184:0001:BANK');b=next(c for c in F.registry() if c.id=='EN184:0012:BANK');self.assertEqual(F.signature(a),F.signature(b))
    def test_different_funding_kept_in_cell_identity(self):self.assertNotEqual(F.signature(cell(184,funding='HALF_PROFIT')),F.signature(cell(184,funding='DAY_ROOM')))

class Mechanics(unittest.TestCase):
    def test_strict_references_match_prior_executor(self):
        for b in ('TAIL','CROSS','N_ONE','S','T'):
            t=tape();a=E.run_day(t,ref(b));z=V.R15.day(t,V.R15.F.Config('REF:'+b,'REF',{},b,'REFERENCE'));self.assertEqual(T.financial(a),T.financial(z))
    def test_all45_pipelines_respect_cash_slots(self):
        for c in F.registry():
            if c.kind!='CELL':continue
            z=E.run_day(tape(),c);self.assertGreaterEqual(z['net'],-2500.05,c.id);self.assertLessEqual(z['intents'],2)
    def test_restart_with_pending_exit(self):
        c=cell(181);t=tape();a=E.run_day(t,c,sell_delay=2);b=E.run_day(t,c,sell_delay=2,stop_at=230);z=E.run_day(t,c,sell_delay=2,state=b['state']);self.assertEqual(T.financial(a),T.financial(z))
    def test_no_future_mutation_changes_prefix(self):
        for c in (cell(181),cell(182),cell(184),cell(185)):
            t=tape();z=deepcopy(t);z.q[235:,:,:4]*=10;z.f[235:]*=.3
            self.assertEqual(T.financial_prefix(E.run_day(t,c,stop_at=235)),T.financial_prefix(E.run_day(z,c,stop_at=235)),c.id)
    def test_extra_time_does_not_require_futures_progress(self):
        t=tape();c=cell(181);p,r,j=parent(t,c);i=T.ii(t,788);why,_=P.manage(E.L4.spec_of(t),t,i,p,r,7.5,t.q[i,j],c)
        self.assertIsNone(why);self.assertTrue(p['extra16'])
        i=T.ii(t,792);self.assertEqual(P.manage(E.L4.spec_of(t),t,i,p,r,7.5,t.q[i,j],c)[0],'TIME')
    def test_negative_time_stop_does_not_earn_extra_time(self):
        t=tape();c=cell(181);p,r,j=parent(t,c);i=T.ii(t,788);p['stop']=1.
        self.assertEqual(P.manage(E.L4.spec_of(t),t,i,p,r,4.,t.q[i,j],c)[0],'TIME');self.assertFalse(p.get('extra16',False))
    def test_banker_tail_arms_and_honours_absolute_cap(self):
        t=tape();c=cell(182);p,r,j=parent(t,c);i=T.ii(t,784)
        self.assertIsNone(P.manage(E.L4.spec_of(t),t,i,p,r,9.2,t.q[i,j],c)[0]);self.assertTrue(p['arm16'])
        i=T.ii(t,804);self.assertEqual(P.manage(E.L4.spec_of(t),t,i,p,r,12.,t.q[i,j],c)[0],'BANKER_CAP16')
    def test_banker_candidate_one_lot_matched_comparator(self):
        c=cell(182);t=tape();self.assertEqual(P.rule(c,t).max_lots,1);self.assertEqual(P.rule(ref(c.settings['banker']+'_ONE'),t).max_lots,1)
    def test_native_runner_does_not_receive_core_time_stop(self):
        import manage15 as old
        t=tape();c=ref('N');p,r,j=parent(t,c,2);E.L4._sell(E.L4.spec_of(t),p,p['entry_i']+2,p['entry_i']+1,'TARGET_BASE',1,10.);p['runner']=True;p['stop']=5.;i=T.ii(t,800)
        self.assertEqual(old.native(E.L4.spec_of(t),t,i,deepcopy(p),r,12.,t.q[i,j])[0],'TIME')
        self.assertIsNone(P.M.native(E.L4.spec_of(t),t,i,p,r,12.,t.q[i,j])[0])

class Refresh(unittest.TestCase):
    def prepare(self):
        t=tape();t.close[:]=24990;t.f[:,3]=t.close+30;t.sigma15[:]=1;t.q[:,:,4]=100000
        for j in range(len(t.strikes)):t.q[:,j,:4]=(5+np.maximum(0,np.arange(t.n)-210)*.2)[:,None]
        return t
    def test_new_anchor_cannot_trade_before_next_observation(self):
        t=self.prepare();k=T.ii(t,795);t.close[k:]=25110;t.close[k+1:]=25098;t.f[:,3]=t.close+30;c=cell(183)
        a,m=S.entries(t,c);self.assertEqual(a[k],0);self.assertEqual(a[k+1],-1);self.assertEqual(t.strikes[m[k+1]['forced_j14']],25100)
    def test_confirmed_backcross_required_to_rearm(self):
        def counts(mode):
            t=self.prepare();k=T.ii(t,781);t.close[k:]=25002;t.close[k+1:k+3]=24998;t.f[:,3]=t.close+30;c=cell(183,rearm=mode);a,m=S.entries(t,c);j=int(np.flatnonzero((t.strikes==25000)&(t.kinds==1))[0]);return sum(z['forced_j14']==j for z in m.values())
        self.assertEqual(counts('NEVER'),1);self.assertEqual(counts('CONFIRMED'),2)
    def test_missing_new_contract_not_invented(self):
        t=self.prepare();k=T.ii(t,795);t.close[k:]=25110;t.close[k+1:]=25098;t.f[:,3]=t.close+30;j=int(np.flatnonzero((t.strikes==25100)&(t.kinds==-1))[0]);t.q[:,j,:]=np.nan
        self.assertEqual(S.entries(t,cell(183))[0][k+1],0)

class Replacements(unittest.TestCase):
    def setup_state(self,t,i):
        s=E.initial();s['intents']=1;s['closed']=[dict(net=100.,direction=1,j=0,exit_i=i-1)];return s
    def test_remaining_room_fits_when_profit_funding_does_not(self):
        t=tape();t.close[:]=25000+np.arange(t.n);t.f[:,3]=25030+np.arange(t.n);i=T.ii(t,820);sp=E.L4.spec_of(t)
        for funding,expected in [('HALF_PROFIT',False),('DAY_ROOM',True)]:
            c=cell(184,funding=funding,offset=0);s=self.setup_state(t,i);d,r,m,tag=P.decision(t,i,c,s,2500);room=P.entry_room(t,i,c,s,1250,2500,m)
            got=P.pick(sp,t,i,d,r,room,30000,m,[],c);self.assertEqual(got is not None,expected);self.assertLessEqual(room,1250)
    def test_loss_cannot_start_replacement(self):
        t=tape();i=T.ii(t,820);s=self.setup_state(t,i);s['closed'][0]['net']=-100;self.assertIsNone(P.decision(t,i,cell(184),s,2500))
    def test_keep_control_does_not_pretend_to_bank(self):
        t=tape();c=next(c for c in F.registry() if c.id=='EN184:0001:KEEP');p,r,j=parent(t,c);i=T.ii(t,784)
        self.assertIsNone(P.manage(E.L4.spec_of(t),t,i,p,r,10.,t.q[i,j],c)[0]);self.assertTrue(p['keep16']);self.assertEqual(len(p['events']),1)

class Portfolio(unittest.TestCase):
    def test_fixed_priority_and_one_choice_per_date(self):
        n=[SimpleNamespace(day='A',und='NIFTY'),SimpleNamespace(day='B',und='NIFTY')];s=[SimpleNamespace(day='A',und='SENSEX'),SimpleNamespace(day='C',und='SENSEX')];b={'NIFTY':n,'SENSEX':s}
        for priority,first in [('NIFTY','NIFTY'),('SENSEX','SENSEX')]:
            z=D.choose(b,cell(185,priority=priority));self.assertEqual([t.day for t in z],['A','B','C']);self.assertEqual(z[0].und,first)
    def test_nifty_only_cannot_enter_sensex(self):
        t=tape();t.und='SENSEX';c=next(c for c in F.registry() if c.id=='EN185:0001:NIFTY_ONLY');self.assertIsNone(P.decision(t,225,c,E.initial(),2500))

if __name__=='__main__':unittest.main()

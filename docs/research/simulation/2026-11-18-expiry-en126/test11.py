"""Mechanics independent of historical profit; no tuning to market outcomes."""
from copy import deepcopy
from dataclasses import replace,asdict
import json,unittest
import numpy as np
import round11  # noqa: F401
import test10_unit as T
import engine11 as E
import policies11 as P
import families11 as F
import learn11 as L
from packet11 import Admission


def tape():
    t=T.tape(); t.sig11={b:np.zeros(t.n,np.int8) for b in ('B0','B1','B2')}
    t._fit11={}; t.random_progress11={}; t.events132={}
    for b in t.sig11: t.sig11[b][226]=1
    t.e03=t.sig11['B1'].copy(); t.e032=t.e03.copy()
    t.S9={P.families9.skey(P.signals9.REF_REP):np.ones(t.n)}
    return t


def cfg(**kw):
    return F.Config('TEST','EN126',dict(contract='LEGACY',target=1.,hold=8,**kw),'B0')


def dumps(x):
    return json.dumps(x,sort_keys=True,default=lambda v:v.item() if isinstance(v,np.generic) else str(v))


class Execution(unittest.TestCase):
    def test_delayed_fill_uses_actual_later_clock(self):
        t=tape(); c=cfg(); c.settings['override']=dict(hold=1,target=100.,arm=100.,lock_arm=0.,underlying_stop=0.,stop=.99)
        a=E.run_day(t,c,sell_delay=1)
        p=a['positions'][0]; sell=next(e for e in p['events'] if e['side']=='SELL')
        self.assertEqual(sell['i'],sell['decision_i']+2)

    def test_future_bar_cannot_change_earlier_recorded_fill(self):
        t=tape(); c=cfg(); a=E.run_day(t,c,stop_at=236,sell_delay=1)
        t.q[236:,:,:4]*=2
        b=E.run_day(t,c,stop_at=236,sell_delay=1)
        self.assertEqual(dumps(a),dumps(b))

    def test_pending_exit_keeps_inventory_and_blocks_entry(self):
        t=tape(); c=cfg(); c.settings['override']=dict(hold=1,target=100.,arm=100.,lock_arm=0.)
        a=E.run_day(t,c,stop_at=230,sell_delay=5)['state']
        self.assertIsNotNone(a['sell']); self.assertIsNotNone(a['pos'])
        self.assertEqual(a['cash'],30000.); self.assertEqual(a['accepted'],1)

    def test_restart_pending_exit_identical(self):
        t=tape(); c=cfg(); full=E.run_day(t,c,sell_delay=3)
        part=E.run_day(t,c,sell_delay=3,stop_at=236)
        state=json.loads(dumps(part['state']))
        replay=E.run_day(t,c,sell_delay=3,state=state)
        self.assertEqual(dumps(full),dumps(replay))

    def test_restart_pending_buy_identical(self):
        t=tape(); c=cfg(); full=E.run_day(t,c,entry_delay=3)
        state=E.run_day(t,c,entry_delay=3,stop_at=228)['state']
        self.assertIsNotNone(state['buy'])
        replay=E.run_day(t,c,entry_delay=3,state=json.loads(dumps(state)))
        self.assertEqual(dumps(full),dumps(replay))

    def test_one_lot_is_one_even_for_put_preference(self):
        t=tape(); t.sig11['B2'][226]=-1
        c=F.Config('ONE','EN126',dict(contract='NEAREST_SAME_ROOM',target=1.,hold=8,override=dict(max_lots=1,reach=0.)),'B2')
        a=E.run_day(t,c)
        self.assertTrue(a['positions']); self.assertEqual(a['positions'][0]['lots'],1)

    def test_no_admission_when_halted(self):
        self.assertEqual(E.run_day(tape(),cfg(),budget=0.)['trades'],0)

    def test_open_position_exits_during_entry_halt(self):
        t=tape(); c=cfg(); a=E.run_day(t,c,stop_at=228)['state']
        self.assertIsNotNone(a['pos'])
        z=E.run_day(t,c,state=a,budget=0.)
        self.assertIsNone(z['state']['pos']); self.assertEqual(z['state']['accepted'],1)

    def test_missing_bid_is_not_a_fill(self):
        t=tape(); c=cfg(); state=E.run_day(t,c,stop_at=228)['state']; j=state['pos']['j']
        t.q[228:,j,4]=0.
        out=E.run_day(t,c,state=state)
        self.assertEqual(out['unresolved'],1)
        self.assertEqual(len([e for e in out['positions'][0]['events'] if e['side']=='SELL']),0)

    def test_worst_premium_loss_inside_daily_room(self):
        t=tape(); c=cfg(); state=E.run_day(t,c,stop_at=228)['state']; j=state['pos']['j']
        t.q[228:,j,4]=0
        out=E.run_day(t,c,state=state)
        self.assertGreaterEqual(out['net'],-2500.)
        self.assertGreater(out['assumed_writeoff'],0)

    def test_capacity_is_consumed_once(self):
        t=tape(); sp=T.L4.spec_of(t); used={}; j=10
        t.q[230,j,4]=sp.lot*5
        self.assertEqual(E.execute(sp,t,230,j,'BUY','ordinary',1,used)[0],1)
        self.assertEqual(E.execute(sp,t,230,j,'SELL','ordinary',1,used)[0],0)

    def test_brakes_are_nonresetting(self):
        self.assertEqual([E.lab9.scale_of(x) for x in (0,1500,3000,4000,10000)],[1.,.5,.25,0.,0.])


class Actions(unittest.TestCase):
    def test_net_runner_floor_and_hard_exit_priority(self):
        t=tape(); p=T.pos(runner=True,lots=1); p['runner_start11']=248; p['net_peak11']=800.
        r=E.rule11(T.L7.E03_ENV,mode11='NET_RUNNER',p11=(.85,8))
        reason,_=P.manage(T.L4.spec_of(t),t,249,p,r,20.,t.q[249,p['j']])
        self.assertIn(reason,('NET_FLOOR11','RUNNER_TRAIL'))
        self.assertEqual(P.manage(T.L4.spec_of(t),t,370,p,r,None,t.q[370,p['j']])[0],'FLAT_TIME')

    def test_runner_age_cap_even_without_bid(self):
        t=tape(); p=T.pos(runner=True); p['runner_start11']=240
        r=E.rule11(T.L7.E03_ENV,mode11='NET_RUNNER',p11=(.5,4))
        self.assertEqual(P.manage(T.L4.spec_of(t),t,244,p,r,None,t.q[244,p['j']])[0],'RUNNER_CAP11')

    def test_checkpoint_missing_progress_exits(self):
        t=tape(); p=T.pos(); r=E.rule11(T.L7.E03_ENV,hold=12,mode11='PROGRESS',p11=(8,'FUTURES',1,'NORMAL'))
        self.assertEqual(P.manage(T.L4.spec_of(t),t,248,p,r,None,t.q[248,p['j']])[0],'CHECKPOINT11')

    def test_checkpoint_extends_once(self):
        t=tape(); p=T.pos(); p.update(net=0.,underlying_stop=0.,tlevel=None)
        t.q[:,:,3]=20.; t.f[200:249,3]=np.arange(49)+100.
        r=E.rule11(T.L7.E03_ENV,hold=12,arm=100.,lock_arm=0.,target=100.,mode11='PROGRESS',p11=(8,'OWN_OPTION',0,'NORMAL'))
        t.q[245,p['j'],3]=16.
        self.assertIsNone(P.manage(T.L4.spec_of(t),t,248,p,r,20.,t.q[248,p['j']])[0])
        self.assertTrue(p['extended11'])
        self.assertEqual(P.manage(T.L4.spec_of(t),t,252,p,r,20.,t.q[252,p['j']])[0],'TIME')

    def test_controller_updates_only_on_fill(self):
        t=tape(); c=F.Config('C','EN135',dict(shrinkage=0.,history=60,instability_penalty=0.,controller_control='NEAR_B0'))
        a=E.run_day(t,c,stop_at=227)['state']
        self.assertNotIn('current',a['controller']); self.assertIsNotNone(a['buy'])
        b=E.run_day(t,c,state=a,stop_at=228)['state']
        self.assertEqual(b['controller']['current'],'NEAR_B0')
        t.sig11['B0'][228:235]=1
        z=E.run_day(t,c,state=b,stop_at=235)['state']
        self.assertEqual(z['controller']['accepted'],1)

    def test_controller_rejected_order_does_not_commit_memory(self):
        t=tape(); c=F.Config('C','EN135',dict(shrinkage=0.,history=60,instability_penalty=0.,controller_control='NEAR_B0'))
        a=E.run_day(t,c,stop_at=227)['state']; j=a['buy']['j']; t.q[227,j,4]=0
        z=E.run_day(t,c,state=a,stop_at=228)['state']
        self.assertNotIn('current',z['controller']); self.assertEqual(z['rejected'],1)

    def test_econ_ranking_does_not_filter_all_negative(self):
        t=tape(); sp=T.L4.spec_of(t); r=E.rule11(T.L7.E03_ENV,mode11='ECON',p11=('NET_PER_RESERVE',3),max_lots=1)
        from unittest.mock import patch
        with patch.object(P,'fit',return_value=(-.9,0.,.1,30)):
            self.assertIsNotNone(P.econ_pick(sp,t,230,1,r,2500.,30000.,{},[]))

    def test_source_dependencies_and_inventory(self):
        reg=F.registry(); self.assertEqual(sum(c.kind=='CELL' for c in reg),140)
        self.assertEqual(len({c.id for c in reg}),len(reg))
        self.assertEqual(sum(c.kind=='CELL' and c.family=='EN131' for c in reg),12)
        for c in reg:
            if c.base=='B0' and c.family!='EN132': self.assertIn('OI',c.needs)

    def test_extra_budget_does_not_reset_losses(self):
        s=E.initial(); s['closed']=[dict(net=-1000.),dict(net=5000.)]
        self.assertEqual(E.remaining(s,2500.),1500.)

    def test_unfunded_dates_do_not_support_a_stump_leaf(self):
        rows=[dict(date=k,action='B0',x=[0. if k<25 else 1.,.05],y=1. if k<25 else -1.,funded=k%2==0) for k in range(50)]
        stump,_=L.fit_one(rows)
        self.assertEqual(stump[0],'CONST')

    def test_reentry_armed_only_after_target_fill(self):
        t=tape(); c=F.Config('R','EN133',dict(tolerance_atr=0.,confirmation_bars=1,second_target=1.))
        s=E.initial(); p=dict(events=[dict(side='SELL',reason='STOP',decision_i=230)],direction=1,dec_atr=2.)
        P.on_close(t,232,p,s,c); self.assertIsNone(s['watch'])
        p['events'][0]['reason']='TARGET'; P.on_close(t,232,p,s,c)
        self.assertEqual(s['watch']['fill'],232)

    def test_early_pending_admission_cancelled_at_release(self):
        t=tape(); c=F.Config('R','EN134',dict(early_fraction=.75,release=784,early='B0'))
        a=E.run_day(t,c,entry_delay=3,stop_at=227)['state']
        self.assertIsNotNone(a['buy'])
        z=E.run_day(t,c,entry_delay=3,state=a,stop_at=231)['state']
        self.assertEqual(z['accepted'],0); self.assertIsNone(z['buy'])


class Packets(unittest.TestCase):
    def admission(self,**kw):
        args=dict(arrival=100.,deadline=5.,ask0=10.,bid0=9.9,fut0=100.,direction=1,cap=1.04,stronger=True,lot=75,lots=2,room=2500.,reserve=1700.)
        args.update(kw); return Admission(**args)
    def packet(self,**kw):
        p=dict(id='A',received=101.,source=101.,future=101.,bid=10.,asks=[(10.,150)])
        p.update(kw); return p
    def reserve(self,prices,orders): return sum(prices)*75+23.6*orders+23.6*len(prices)
    def test_stale_and_prearrival_do_not_fill(self):
        a=self.admission()
        self.assertEqual(a.observe(self.packet(source=98.),self.reserve),[])
        self.assertEqual(a.observe(self.packet(received=99.,source=99.),self.reserve),[])
    def test_one_share_is_not_a_lot(self):
        a=self.admission(); self.assertEqual(a.observe(self.packet(asks=[(10.,1)]),self.reserve),[])
    def test_walks_multiple_levels_for_whole_lot(self):
        a=self.admission(lots=1)
        p=a.observe(self.packet(asks=[(10.,30),(10.1,45)]),self.reserve)
        self.assertEqual(len(p),1); self.assertAlmostEqual(p[0],10.06)
    def test_no_double_consumption_same_source(self):
        a=self.admission(); p=self.packet(asks=[(10.,75)])
        self.assertEqual(len(a.observe(p,self.reserve)),1)
        p['id']='B'
        self.assertEqual(a.observe(p,self.reserve),[])
    def test_cancel_wait_keeps_reserve_and_restart(self):
        a=self.admission(); a.observe(self.packet(received=110.,source=110.),self.reserve)
        self.assertTrue(a.cancel_pending); self.assertEqual(a.reserve,1700.)
        b=Admission(**json.loads(json.dumps(a.snapshot())))
        self.assertEqual(b.observe(self.packet(),self.reserve),[])
        b.cancel_ack(); self.assertEqual(b.reserve,0.)
    def test_revalidation_and_price_cap(self):
        a=self.admission()
        self.assertEqual(a.observe(self.packet(future=99.),self.reserve),[])
        self.assertEqual(a.observe(self.packet(bid=9.),self.reserve),[])
        self.assertEqual(a.observe(self.packet(asks=[(11.,150)]),self.reserve),[])
    def test_cancel_race_retains_late_fill(self):
        a=self.admission(); a.observe(self.packet(received=110.,source=110.),self.reserve)
        a.late_fill([10.],self.reserve); a.cancel_ack()
        self.assertEqual(a.filled,1); self.assertEqual(a.reserve,1700.)


def main():
    result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(__import__(__name__)))
    return result


if __name__=='__main__':
    r=main(); raise SystemExit(0 if r.wasSuccessful() else 1)

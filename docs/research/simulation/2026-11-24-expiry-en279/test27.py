"""Mechanics, causal prefix, source parity and restart tests. No result-based parameter choice."""
from dataclasses import asdict
from copy import deepcopy
import json,sys,time,unittest
import numpy as np
import run27 as Q
import families27 as F
import execution27 as EX
import signals27 as S
import hooks27 as H
import engine27 as E
import test25 as T25

BOOKS=None
def books():
    global BOOKS
    if BOOKS is None:BOOKS=Q.load()
    return BOOKS
def cell(n,**x):return next(c for c in Q.REG.values() if c.family==n and c.kind=='CELL' and c.x==x)

class Orders(unittest.TestCase):
    def packet(self,id=1,recv=10,exch=10,qty=130,price=10):return dict(id=id,recv=recv,exch=exch,asks=[(price,qty)])
    def test_no_prearrival(self):
        o=EX.BoundedOrder(11,10,1,65,0);self.assertEqual(o.packet(self.packet(),{}),0)
    def test_no_stale(self):
        o=EX.BoundedOrder(10,10,1,65,0);self.assertEqual(o.packet(self.packet(exch=5),{}),0)
    def test_one_share_no_lot(self):
        self.assertEqual(EX.walk([(10,1)],1,65,10,0),(0,None))
    def test_walk_vwap(self):
        n,p=EX.walk([(10,30),(11,35),(12,65)],2,65,11,0);self.assertEqual(n,1);self.assertAlmostEqual(p,685/65)
    def test_no_overlimit(self):self.assertEqual(EX.walk([(10.05,65)],1,65,10,0),(0,None))
    def test_consumption(self):
        d={};o=EX.BoundedOrder(10,10,1,65,0);o.packet(self.packet(qty=65),d)
        p=EX.BoundedOrder(10,10,1,65,0);self.assertEqual(p.packet(self.packet(qty=65),d),0)
    def test_partial_then_late_fill(self):
        d={};o=EX.BoundedOrder(10,10,2,65,2);self.assertEqual(o.packet(self.packet(qty=65),d),1)
        self.assertEqual(o.packet(self.packet(id=2,recv=13,exch=13,qty=65),d),1);self.assertTrue(o.terminal)
    def test_cancel_ack_blocks(self):
        o=EX.BoundedOrder(10,10,2,65,2);o.cancel_at=12;o.cancel_ack(13)
        self.assertEqual(o.packet(self.packet(id=2,recv=14,exch=14),{}),0)
    def test_bad_cancel_ack(self):
        with self.assertRaises(ValueError):EX.BoundedOrder(10,10,1,65,2).cancel_ack(9)
    def test_ioc_no_retry(self):
        d={};o=EX.BoundedOrder(10,10,1,65,0);o.packet(self.packet(qty=1),d)
        self.assertTrue(o.terminal);self.assertEqual(o.packet(self.packet(id=2,recv=11,exch=11),d),0)
    def test_json_restart(self):
        o=EX.BoundedOrder(10,10,2,65,5);d={};o.packet(self.packet(qty=65),d)
        z=EX.BoundedOrder(**json.loads(json.dumps(asdict(o))));p=self.packet(id=2,recv=11,exch=11,qty=65)
        self.assertEqual(o.packet(p,dict(d)),z.packet(p,dict(d)));self.assertEqual(asdict(o),asdict(z))
    def test_sync(self):
        a=dict(exch=10,recv=10);b=dict(exch=9,recv=10)
        self.assertTrue(EX.synchronized(a,b,10,2,1));self.assertFalse(EX.synchronized(a,b,10,2,.5))
    def test_reference_not_reset(self):
        refs={1:dict(P0=10,lot=65)};q={1:self.packet(price=12)}
        self.assertIsNone(EX.alternative(refs,q,10,2,1))

class Mechanics(unittest.TestCase):
    def test_registry(self):self.assertEqual(sum(c.kind=='CELL' for c in Q.REG.values()),99)
    def test_references(self):
        for c in Q.REG.values():
            if c.family:self.assertIn(F.comparator(c),Q.REG)
    def test_no_quote_claim(self):
        for n in (280,285,286):self.assertFalse(F.feasible(F.central(n),'MINUTE')[0])
    def test_no_2sec_minutes(self):self.assertFalse(F.feasible(F.central(282),'MINUTE')[0])
    def test_prior_freeze(self):Q.V.Q26.verify_freeze()
    def test_cash_and_risk(self):
        for n in (281,283,284,287,288,289,290,291,292,293):
            c=F.central(n)
            for t in books()['NIFTY'][::22]:
                z=Q.day(t,c);b=z['bank'];v=b['opening']
                for e in b['events']:v+=(1 if e['side']=='SELL' else -1)*e['premium']-e['fees']
                self.assertEqual(v,b['cash']);self.assertLessEqual(b['max_committed'],b['budget']);self.assertGreaterEqual(b['cash'],0)
    def test_restart(self):
        c=F.central(292)
        for t in books()['NIFTY'][::45]:
            s=F.settings(c);pm=Q.planmap(t,c)
            a=E.run(t,s,F.signature(c),c.id,planmap=pm)
            cut=E.run(t,s,F.signature(c),c.id,planmap=pm,stop_at=300)
            b=E.run(t,s,F.signature(c),c.id,planmap=pm,state=E.decode(E.encode(cut['state'])))
            self.assertEqual(E.encode(a),E.encode(b))
    def test_future_perturbation(self):
        for n in (281,283,284,287,288,289,290,291,292,293):
            c=F.central(n);s=F.settings(c)
            for t in books()['NIFTY'][::65]:
                k=300;other=T25.perturbed(t,k-1)
                # New plan caches must not be shared with the perturbed tape.
                other.__dict__.pop('cache27',None)
                a=E.run(t,s,F.signature(c),c.id,planmap=Q.planmap(t,c),stop_at=k)
                b=E.run(other,s,F.signature(c),c.id,planmap=Q.planmap(other,c),stop_at=k)
                self.assertEqual(E.encode(a),E.encode(b),(n,t.day))
    def test_one_lot_sizing(self):
        c=next(c for c in Q.REG.values() if c.family==279 and c.control=='ONE_LOT')
        for t in books()['NIFTY'][::15]:self.assertTrue(all(e['lots']<=1 for e in Q.day(t,c)['bank']['events'] if e['side']=='BUY'))
    def test_native_events_not_backdated(self):
        t=Q.natives()[0];c=F.central(282)
        for i,p in Q.planmap(t,c).items():self.assertEqual(p['i'],i)
    def test_native_prefix(self):
        t=Q.natives()[0]
        for c in [F.central(282),next(c for c in Q.REG.values() if c.family==282 and c.control=='MINUTE_WAIT')]:
            for k in (14000,17000):
                other=T25.perturbed(t,k-1);other.__dict__.pop('cache27',None)
                a={i:p['d'] for i,p in Q.planmap(t,c).items() if i<k}
                b={i:p['d'] for i,p in Q.planmap(other,c).items() if i<k}
                self.assertEqual(a,b)
    def test_spread_stress_acts(self):
        import inventory24 as I
        t=books()['NIFTY'][0];i,j=next((i,j) for i in range(t.n) for j in range(len(t.strikes)) if np.isfinite(t.q[i,j]).all() and t.q[i,j,4]>1000)
        original=I.execute;a=EX.execute(original,t,i,j,'BUY','ordinary',1,{},.2,0,{'spread27':0})
        b=EX.execute(original,t,i,j,'BUY','ordinary',1,{},.2,0,{'spread27':2});self.assertGreater(b[1],a[1])

def receipt():
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    Q.atomic(Q.HERE/'test27.json',dict(status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),utc=time.time()))
    assert r.wasSuccessful()
if __name__=='__main__':receipt() if '--receipt' in sys.argv else unittest.main()

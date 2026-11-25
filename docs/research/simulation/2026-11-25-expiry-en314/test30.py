"""Counts/assertions only. A failure exits nonzero. Never writes old receipts."""
from copy import copy,deepcopy
from collections import Counter
import unittest,sys
import numpy as np
import run30 as Q
import families30 as F
import signals30 as S
import hooks30 as H
from evidence30 import QuoteOrder

def strip(t):
    q=copy(t)
    for k in list(q.__dict__):
        if 'cache' in k.lower() or k.startswith('_en'):
            if isinstance(q.__dict__[k],dict):q.__dict__[k]={}
            else:q.__dict__.pop(k,None)
    return q

def central(n):return next(c for c in Q.REG.values() if c.family==n and c.kind=='CELL')

class Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.books=Q.load()
    def test_registry(self):
        cs=[c for c in Q.REG.values() if c.kind=='CELL']
        self.assertEqual(len(cs),66);self.assertEqual(len({c.id for c in cs}),66)
        self.assertEqual(sorted({c.family for c in cs}),list(range(314,324)))
    def test_received_quote_order_limit_freshness_and_depth(self):
        q=dict(id='q1',recv=10.5,exch=10,asks=[(10.,1),(10.5,129)],bids=[(9.9,130)])
        o=QuoteOrder(10,10.25,10.2,2,65);self.assertEqual(o.packet(q,{}),0)
        o=QuoteOrder(10,10.25,10.5,2,65);used={};self.assertEqual(o.packet(q,used),2)
        self.assertTrue(all(f['recv']>=o.arrival and f['average']<=o.limit for f in o.fills))
        self.assertEqual(QuoteOrder(10,10.25,10.5,2,65).packet(q,used),0)
        self.assertEqual(QuoteOrder(10,11,11,1,65).packet(q,{}),0)
        self.assertEqual(QuoteOrder(10,10,11,1,65).packet(dict(q,recv=10,exch=6),{}),0)
    def test_received_quote_restart_partial(self):
        from dataclasses import asdict
        o=QuoteOrder(10,10.25,11,2,65);used={}
        q=dict(id='q2',recv=10.5,exch=10,asks=[(10.,65)],bids=[])
        self.assertEqual(o.packet(q,used),1)
        b=QuoteOrder(**__import__('json').loads(__import__('json').dumps(asdict(o))))
        nextq=dict(q,id='q3',recv=11.,exch=11)
        a_used=dict(used);self.assertEqual(o.packet(nextq,used),b.packet(nextq,a_used));self.assertEqual(asdict(o),asdict(b))
    def test_effective_settings_immutable(self):
        for c in Q.REG.values():
            a=F.settings(c);b=F.settings(c);a['initial_cap']=-1
            self.assertGreater(b['initial_cap'],0)
    def test_sigma_prior_bar(self):
        t=strip(self.books['NIFTY'][0]);i=100;a=S.sigma(t,i)
        t.close=t.close.copy();t.close[i:]+=100000
        self.assertEqual(a,S.sigma(t,i))
    def test_event_prefix_all_cells(self):
        for u in ('NIFTY','SENSEX'):
            for n in (314,315,316,317):
                for c in [c for c in Q.REG.values() if c.family==n and c.kind=='CELL']:
                    t=strip(self.books[u][5]);k=290;a=S.events(t,n,c.x)[0]
                    b=strip(t);b.close=t.close.copy();b.f=t.f.copy();b.q=t.q.copy()
                    b.close[k+1:]+=8000;b.f[k+1:,:4]-=10000;b.q[k+1:,:,:4]*=20
                    z=S.events(b,n,c.x)[0]
                    self.assertEqual({i:d for i,d in a.items() if i<=k},{i:d for i,d in z.items() if i<=k},(u,c.id))
    def test_dc_confirmation_not_extreme(self):
        c=central(315)
        for t in self.books['NIFTY'][::20]:
            ev,logs=S.events(t,315,c.x)
            for e in logs:
                if e['event']=='DC_ENTRY':self.assertGreaterEqual(e['i'],e['confirmation'])
    def test_no_event_without_future(self):
        t=strip(self.books['NIFTY'][0]);t.f=t.f.copy();t.f[:]=np.nan
        for n in range(314,318):self.assertEqual(S.events(t,n,central(n).x)[0],{})
    def test_every_scoring_arm_reduced_budget(self):
        for n in range(314,324):
            c=central(n)
            if not F.available(c)[0]:continue
            for u in ('NIFTY','SENSEX'):
                t=self.books[u][10]
                for sc in ('ordinary','adverse','catastrophe'):
                    for kw in ({},{'entry_delay':1},{'entry_delay':1,'add_delay':0},{'sell_delay':1},{'entry_delay':0,'add_delay':1}):
                        z=Q.day(t,c,sc,budget=1250,**kw)
                        self.assertLessEqual(z['bank']['max_committed'],125000)
                        self.assertGreaterEqual(z['bank']['cash'],0)
    def test_zero_budget_never_fills(self):
        for n in range(314,324):
            c=central(n)
            if F.available(c)[0]:self.assertEqual(Q.day(self.books['NIFTY'][5],c,budget=0)['groups'],[])
    def test_restart_new_state(self):
        cases=0
        for n in (314,315,316,317,319,320,322,323):
            c=central(n);s=F.settings(c)
            for t in self.books['NIFTY'][::25]:
                z=Q.engine_run(t,c,s,F.signature(c),c.id)
                if not z['groups']:continue
                cuts=sorted({e['i']+1 for e in z['trace']})[:8]
                for k in cuts:
                    a=Q.engine_run(t,c,s,F.signature(c),c.id,stop_at=k)
                    state=Q.E.decode(Q.E.encode(a['state']))
                    b=Q.engine_run(t,c,s,F.signature(c),c.id,state=state)
                    self.assertEqual(Q.E.encode(z),Q.E.encode(b),(c.id,t.day,k));cases+=1
                break
        self.assertGreater(cases,5)
    def test_concurrency_quota_depth(self):
        for cid in ('EN320:0008','EN322:0001','EN323:0005'):
            c=Q.REG[cid]
            for t in self.books['NIFTY'][::8]:
                z=Q.day(t,c);sp=Q.V.L4.spec_of(t);used=Counter();pj={p['pid']:p['j'] for g in z['groups'] for p in g['positions']}
                for e in z['bank']['events']:used[e['i'],pj[e['pid']]]+=e['lots']
                self.assertTrue(all(n<=int(t.q[i,j,4]*.2)//sp.lot for (i,j),n in used.items()))
                spans=[(g['positions'][0]['entry_i'],max(p.get('exit_i') or t.n for p in g['positions']),H.stream30(g)) for g in z['groups']]
                for i in range(t.n):
                    live=[a for a in spans if a[0]<=i<a[1]]
                    self.assertLessEqual(len(live),2);self.assertLessEqual(max(Counter(a[2] for a in live).values(),default=0),1)
                if c.family==320:
                    streams={g['id']:g.get('stream22','P') for g in z['groups']};spent=Counter()
                    for e in z['bank']['events']:
                        if e['side']=='BUY':spent[streams[e['gid']]]+=Q.V.R.reserve(sp,e['price'],e['lots'])
                    self.assertTrue(all(v<=500000 for v in spent.values()))
    def test_standalone_filled_campaign_limit(self):
        for n in range(314,318):
            c=central(n)
            for t in self.books['NIFTY'][::15]:self.assertLessEqual(len(Q.day(t,c)['groups']),2)
    def test_exit_single_rule_money_parity(self):
        for cid,oldcid in [('EN319:0001','EN304:0004'),('EN319:0002','EN305:0001')]:
            c=Q.REG[cid];old=Q.V.OLD.REG[oldcid]
            for u in ('NIFTY','SENSEX'):
                for t in self.books[u][::4]:
                    a=Q.day(t,c);b=Q.V.OLD.day(t,old,budget=Q.V.OLD.budget0(F.settings(c)))
                    self.assertEqual(a['bank']['events'],b['bank']['events'],(cid,u,t.day))
    def test_protected_controller_and_legacy_explicit(self):
        for c in Q.REG.values():
            if c.kind=='CELL' and c.family not in (318,320):
                s=F.settings(c);self.assertTrue(s.get('risk21') or (s.get('r29') or {}).get('risk29'))
        c=Q.REG['EN313:0008'] if 'EN313:0008' in Q.REG else Q.V.OLD.REG['EN313:0008']
        s=Q.V.OLD.F.settings(c)
        self.assertEqual(Q.V.OLD.budget0(s),8000)
    def test_fixed_component_bindings(self):
        self.assertEqual(S.FIXED['DC15_050'],(315,dict(reversal_sigma=1.5,extension_sigma=.5)))
        for t in self.books['NIFTY'][::30]:
            a=S.composite(t)
            l=S.fixed(t,'LEVEL10_060')[0];r=S.fixed(t,'REVERSAL2_K2')[0]
            for i in l.keys()&r.keys():
                if l[i]!=r[i]:self.assertNotIn(i,a)
    def test_unavailable_never_invents_contracts(self):
        for c in Q.REG.values():
            if c.family==321 and c.x['contract_basis']=='DATED_VERIFIED':self.assertFalse(F.available(c)[0])
    def test_gap_missing_bid_and_exit_precedence(self):
        c=Q.REG['EN319:0008']
        for t in self.books['NIFTY']:
            z=Q.day(t,c)
            if not z['groups']:continue
            a=z['groups'][0]['positions'][0];k=a['entry_i']+2;t2=strip(t);t2.q=t.q.copy()
            t2.q[k:k+3,:,:]=np.nan
            b=Q.day(t2,c)
            self.assertFalse(any(k<=e['i']<k+3 and e['side']=='SELL' for e in b['bank']['events']))
            break

def main():
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics))
    if '--receipt' in sys.argv:Q.atomic(Q.HERE/'test30.json',dict(status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun,errors=len(r.errors),failures=len(r.failures)))
    if not r.wasSuccessful():raise SystemExit(1)

if __name__=='__main__':main()

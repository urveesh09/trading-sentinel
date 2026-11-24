"""Acceptance for the round-23 streams: registry, LATE template, trend gate, fade, stream merge, lease exit,
no-lookahead and cash identity. Mechanics only; parity with archived round-22 records is parity23.json.
    python -B test23.py [--receipt]
"""
from copy import copy
from unittest.mock import patch
import json, sys, unittest
import numpy as np
import round23 as V
import run23 as Q
import families23 as F, plans23 as PL, signals22 as G, plans22 as PL22, engine22 as E
import verify21 as VF
from test18 import initialize
L4 = V.L4; D = V.P18.D; A = V.A
BOOKS, _, _, LATE = Q.load()
REG = {c.id: c for c in F.registry()}


def truncated(t, k):
    z = copy(t); z.n = k + 1
    for a in ('minute', 'close', 'x', 'f', 'q', 'oi8'): setattr(z, a, getattr(t, a)[:k + 1])
    z.features = {w: v[:k + 1] for w, v in t.features.items()}; z.cache22 = {}; z.sess22 = t.sess22
    return z


class RegistryTests(unittest.TestCase):
    def test_grid_and_comparators(self):
        n = {}
        for c in F.registry():
            if c.kind == 'CELL': n[c.family] = n.get(c.family, 0) + 1; self.assertIn(c.comparator, REG)
        self.assertEqual(n, {241: 6, 242: 6, 243: 6, 244: 6, 245: 6})
    def test_declared_alias_and_contract(self):
        self.assertEqual(F.signature(REG[F.find(245, dict(size='2500_LEGACY', stream='NONE'))]), F.signature(REG['REF23:P21']))
        for c in F.registry():
            s = F.settings(c)
            if c.id == 'REF23:NATIVE': continue
            self.assertEqual((s['parent'], s['day_ceiling'], s['sweep']), ('LEASE', 10000, .5), c.id)
            if c.family in (241, 244): self.assertFalse(s['add'])
            if c.family in (242, 243, 245) and c.control != 'NO_ADD': self.assertTrue(s['add'])
        self.assertEqual(F.settings(REG[F.find(242, dict(cap=5000, controller='PROTECTED22'))])['risk21'], dict(kind='PROTECTED', F0=22000, ratchet=.25))
    def test_late_template(self):
        r, e = PL.LATE['NIFTY']['rule'], G.TEMPLATE['NIFTY']['rule']
        self.assertEqual((r.start, r.end, r.slots, PL.LATE['NIFTY']['meta']), (780, 900, 1, dict(sleeve15='LATE')))
        self.assertEqual((r.premium_low, r.premium_high, r.reach, r.chase, r.flat), (e.premium_low, e.premium_high, e.reach, e.chase, e.flat))
        self.assertEqual(PL.LATE['SENSEX']['rule'], G.TEMPLATE['SENSEX']['rule'])


class StreamTests(unittest.TestCase):
    def test_trend_and_fade_events(self):
        for t in BOOKS['NIFTY'][-20:]:
            st = G.router_states(t, .55, .10); cu = G.cusum(t, 3, .25)
            self.assertEqual(PL.trend_events(t, .55), {i: d for i, d in cu.items() if st.get(i) == 'TREND'})
            fe = PL.fade_events(t, .35)
            for i in fe: self.assertLessEqual(G.er(t, i, 10), .35)
            s = F.settings(REG[F.find(244, dict(cmax=.35, exit='EARLY'))]); pm = PL.planmap(t, s)
            for i, p in pm.items(): self.assertEqual(p['d'], -fe[i])
            pc = PL.planmap(t, F.settings(REG[F.find(244, dict(cmax=.35, exit='EARLY')) + ':CONTINUATION']))
            for i, p in pc.items(): self.assertEqual(p['d'], fe[i])
    def test_round22_kinds_pass_through(self):
        s = F.settings(REG['CTRL23:EN239_0008'])
        for t in BOOKS['NIFTY'][-5:]: self.assertIs(PL.planmap(t, s), PL22.planmap(t, s))
    def test_streams_merge_parent_priority(self):
        s = F.settings(REG[F.find(243, dict(b=.55, reserve='SLOT1430'))])
        for t in BOOKS['NIFTY']:
            pm = PL.planmap(t, s); parent = D.plans(t, 'LEASE')
            for i in parent: self.assertEqual(pm[i]['stream22'], 'P')
            for i, p in pm.items():
                if i not in parent: self.assertEqual(p['stream22'], 'N'); self.assertIn(i, PL.trend_events(t, .55))
    def test_lease_exit_uses_parent_lease(self):
        hits = 0
        for t in BOOKS['NIFTY'][-60:]:
            s = F.settings(REG[F.find(241, dict(b=.50, exit='LEASE'))]); pm = PL.planmap(t, s)
            for p in pm.values(): self.assertEqual(p['meta']['sleeve15'], 'LATE'); self.assertEqual(p['r'].hold, PL.LATE['NIFTY']['rule'].hold)
            d = E.run(t, s, F.signature(REG[F.find(241, dict(b=.50, exit='LEASE'))]), 'T', 'adverse', planmap=pm)
            for g in d['groups']: hits += any(m['kind'] in ('LEASE_START', 'LEASE_END', 'LEASE_FLOOR', 'LEASE_RENEW', 'LEASE_CAP') for m in g['positions'][0]['mechanisms15'])
        self.assertGreater(hits, 0)
    def test_no_lookahead(self):
        for t in BOOKS['NIFTY'][-6:] + BOOKS['SENSEX'][-2:]:
            full = [PL.trend_events(t, .55), PL.fade_events(t, .35)]
            for k in (int(np.searchsorted(t.minute, m)) for m in (810, 850, 899)):
                z = truncated(t, k); part = [PL.trend_events(z, .55), PL.fade_events(z, .35)]
                for a, b in zip(full, part): self.assertEqual({i: v for i, v in a.items() if i < k - 1}, {i: v for i, v in b.items() if i < k - 1})


class CashTests(unittest.TestCase):
    def test_cells_reconstruct(self):
        for cid in (F.find(241, dict(b=.55, exit='LEASE')), F.find(243, dict(b=.55, reserve='SLOT1430')), F.find(244, dict(cmax=.35, exit='H6')),
                    F.find(245, dict(size='3750_PROTECTED', stream='LEASE')), F.find(242, dict(cap=5000, controller='PROTECTED24'))):
            c = REG[cid]; s = F.settings(c)
            for t in BOOKS['NIFTY'][-10:] + BOOKS['SENSEX'][-3:]:
                d = Q.clean(V.P18.trim(E.run(t, s, F.signature(c), cid, 'adverse', planmap=PL.planmap(t, s))))
                VF.day(t, d, s); b = d['bank']; cash = b['opening']
                for e in b['events']: cash += (-1 if e['side'] == 'BUY' else 1) * e['premium'] - e['fees']; self.assertEqual(cash, e['cash'])
                self.assertEqual(cash - b['opening'], round(d['net'] * 100))
    def test_wallet_rebuild_protected(self):
        c = REG[F.find(242, dict(cap=5000, controller='PROTECTED24'))]; book = BOOKS['NIFTY'][-25:]
        a = Q.clean(Q.score_one(book, c)); ts = {t.und + t.day: t for t in book}
        for w in a['wallet'].values(): VF.wallet(ts, w, F.settings(c))


def main():
    result = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    if '--receipt' in sys.argv:
        Q.atomic(Q.HERE / 'test23.json', dict(status='PASS' if result.wasSuccessful() else 'FAIL', tests=result.testsRun, failures=len(result.failures), errors=len(result.errors)))
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == '__main__':
    main()

"""Round-25 mechanics, causality and accounting tests (no outcome is selected from these)."""
from copy import copy, deepcopy
from dataclasses import replace
from types import SimpleNamespace
import json, sys, unittest
import numpy as np
import round25 as V
import run25 as R
import families25 as F
import exit25 as E
import entry25 as N
import hooks25 as H
import risk17 as RK

BOOKS = R.load(); NAT = R.natives(); REG = {c.id: c for c in F.registry()}
L4 = V.L4; C = V.C24


def cfg(n, base='B', ctl='', **x):
    cid = F.find(n, x) + (':' + ctl if ctl else '') + '@' + base
    return REG[cid]


def native_like(n=900, start=48000):
    sec = np.arange(start, start + n)
    return SimpleNamespace(native24=True, minute=(sec + 2) / 60, n=n, seconds24=sec + 2, raw_seconds24=sec,
                           q=np.full((n, 2, 5), 50.), qage24=np.ones((n, 2)), x=np.full((n, 4), 25000.), close=np.full(n, 25000.),
                           xage24=np.ones(n), f=np.full((n, 4), 25020.), fage24=np.ones(n), strikes=np.array([25000., 25000.]),
                           kinds=np.array([1, -1]), cache24={}, und='NIFTY', day='2026-11-17')


def position(entry=50., stop=32.5):
    return dict(entry=entry, stop=stop, stop0_25=stop, peak=entry, open=2, j=0, direction=1, first=entry,
                underlying_stop=24000., tlevel=None, entry_i=0, dec_close=25000., dec_atr=10.)


def run_day(t, c, **kw):
    return R.V.P18.trim(R.engine_run(t, c, F.settings(c), F.signature(c), c.id, 'adverse', 30000, 10000, **kw))


def run_state(t, c, stop_at=None, state=None):
    import engine25 as E25
    pm = dict(N.planmap(t, c)); kw = R.run_kw(t, c, {})
    with R.R24.native_scope(t):
        return E25.run(t, F.settings(c), F.signature(c), c.id, 'adverse', 30000, 10000, planmap=pm, stop_at=stop_at, state=state, **kw)


def perturbed(t, K):
    """Copy of a real tape whose every float array is altered strictly after index K (and after the last
    completed minute at K for the native minute bridge). Caches are reset."""
    z = copy(t)
    for k, v in list(vars(t).items()):
        if k.startswith('cache') or k in ('null17',): setattr(z, k, {}); continue
        if isinstance(v, np.ndarray) and v.dtype.kind == 'f' and v.shape and v.shape[0] == t.n:
            a = v.copy(); a[K + 1:] = a[K + 1:] * 1.13 + 7; setattr(z, k, a)
        elif isinstance(v, dict) and v and all(isinstance(a, np.ndarray) for a in v.values()):
            d = {}
            for w, a in v.items():
                a = a.copy()
                if a.dtype.kind == 'f' and a.shape[0] == t.n: a[K + 1:] = a[K + 1:] * 1.13 + 7
                d[w] = a
            setattr(z, k, d)
    for k in ('minute', 'seconds24', 'raw_seconds24'):
        if hasattr(t, k): setattr(z, k, getattr(t, k))
    if C.native(t):
        m = copy(t.minute_tape24); kk = int(np.searchsorted(m.minute * 60 + 1, t.seconds24[K], side='right') - 1)
        for k, v in list(vars(t.minute_tape24).items()):
            if k.startswith('cache'): setattr(m, k, {}); continue
            if isinstance(v, np.ndarray) and v.dtype.kind == 'f' and v.shape and v.shape[0] == m.n and k not in ('minute',):
                a = v.copy(); a[kk + 1:] = a[kk + 1:] * 1.13 + 7; setattr(m, k, a)
            elif isinstance(v, dict) and v and all(isinstance(a, np.ndarray) for a in v.values()):
                setattr(m, k, {w: (lambda a: (a.__setitem__(slice(kk + 1, None), a[kk + 1:] * 1.13 + 7) or a) if a.dtype.kind == 'f' and a.shape[0] == m.n else a)(a.copy()) for w, a in v.items()})
        z.minute_tape24 = m
    return z


class Registry(unittest.TestCase):
    def test_cells(self):
        self.assertEqual(sum(len(F.cells(n)) for n in F.PRIMARY), 77)
        self.assertEqual(sum(len(F.cells(n)) for n in F.CONDITIONAL), 16)
    def test_unique(self): self.assertEqual(len(REG), len(F.registry()))
    def test_sub_minute_never_minute(self):
        for n in (261, 263, 267, 268):
            for c in F.registry():
                if c.family == n: self.assertFalse(F.runnable(c, 'MINUTE_NIFTY'))
    def test_central270_registered(self):
        for k, n in (('A', 262), ('B', 263), ('C', 267)): F.find(n, F.CENTRAL270[k])
    def test_old_sources_unchanged(self): V.R24.verify_freeze()


class Ladder(unittest.TestCase):
    def setUp(self):
        E.install(); self.t = native_like()
        self.r = replace(__import__('plans23').LATE['NIFTY']['rule'], target=1e9, hold=100000, no_clock=True, stall_minutes=0)
    def call(self, pos, bid, i=100):
        sp = L4.spec_of(SimpleNamespace(und='NIFTY'))
        return L4._decide(sp, self.t, i, pos, self.r, bid, self.t.q[i, 0])
    def test_pass_through_without_x25(self):
        a = position(); b = position()
        sp = L4.spec_of(SimpleNamespace(und='NIFTY'))
        self.assertEqual(E.ORIG['decide'](sp, self.t, 100, a, self.r, 60., self.t.q[100, 0]), L4._decide(sp, self.t, 100, b, self.r, 60., self.t.q[100, 0]))
        self.assertEqual(a, b)
    def test_lock_producer_and_label(self):
        p = position(); p['x25'] = dict(ladder=True, lock=dict(anchor='DECISION', uplift=.10, ref=48.))
        self.assertEqual(self.call(p, 80.)[0], None)          # peak 80 -> gain 60% arms lock at 52.8
        self.assertAlmostEqual(p['lock25'], 52.8)
        why, _ = self.call(p, 52.)
        self.assertEqual(why, 'TRAIL'); self.assertEqual(p['exit_producer25'], 'ENTRY_LOCK')
    def test_fill_anchor_reproduces_inherited_level(self):
        p = position(); p['x25'] = dict(ladder=True, lock=dict(anchor='FILL', uplift=.10, ref=0.))
        q = position(); self.call(p, 80.); sp = L4.spec_of(SimpleNamespace(und='NIFTY'))
        E.ORIG['decide'](sp, self.t, 100, q, self.r, 80., self.t.q[100, 0])
        self.assertEqual(max(p['stop'], p['lock25']), q['stop'])
    def test_lock_off(self):
        p = position(); p['x25'] = dict(ladder=True, lock=dict(anchor='FILL', uplift=0., ref=None, off=True))
        self.call(p, 80.); self.assertNotIn('lock25', p)
    def test_hard_stop_never_delayed(self):
        p = position(); p['x25'] = dict(ladder=True, warn=dict(kind='PERSIST', persist=5, buffer=1.))
        self.call(p, 80.); why, _ = self.call(p, 30., 101)
        self.assertIn(why, ('STOP', 'TRAIL')); self.assertEqual(p['exit_producer25'], 'INITIAL_PREMIUM')
    def test_warning_waits_then_confirms(self):
        t = self.t; t.q[:, 0, 3] = 50 + np.sin(np.arange(t.n)) * .5
        p = position(); p['x25'] = dict(ladder=True, warn=dict(kind='PERSIST', persist=2, buffer=0.))
        self.call(p, 80., 400); self.assertEqual(self.call(p, 54., 401)[0], None)
        self.assertIsNotNone(p.get('warn25'))
        self.assertEqual(self.call(p, 54., 402)[0], None)
        self.assertEqual(self.call(p, 54., 403)[0], 'TRAIL')
    def test_recovery_clears(self):
        p = position(); p['x25'] = dict(ladder=True, warn=dict(kind='PERSIST', persist=5, buffer=0.))
        self.call(p, 80., 400); self.call(p, 54., 401); self.call(p, 56., 402)
        self.assertIsNone(p.get('warn25'))
    def test_stale_quote_cannot_confirm(self):
        t = self.t; t.q[:, 0, 3] = 50 + np.sin(np.arange(t.n)) * .5
        p = position(); p['x25'] = dict(ladder=True, warn=dict(kind='PERSIST', persist=2, buffer=0.))
        self.call(p, 80., 400); self.call(p, 54., 401); t.qage24[404, 0] = 3
        self.assertEqual(self.call(p, 54., 404)[0], None); t.qage24[404, 0] = 1
    def test_emergency_guard(self):
        t = self.t; t.q[:, 0, 3] = 50 + np.sin(np.arange(t.n)) * .5
        p = position(); p['x25'] = dict(ladder=True, warn=dict(kind='PERSIST', persist=5, buffer=1.))
        self.call(p, 80., 400); self.call(p, 54., 401); sig = p['warn25']['sigma']
        self.assertEqual(self.call(p, 55. - 2 * sig - .01, 402)[0], 'TRAIL')
    def test_missing_sigma_exits_immediately(self):
        t = self.t; t.qage24[:, 0] = 9
        p = position(); p['x25'] = dict(ladder=True, warn=dict(kind='PERSIST', persist=5, buffer=1.))
        self.call(p, 80., 400); self.assertEqual(self.call(p, 54., 401)[0], 'TRAIL'); t.qage24[:, 0] = 1
    def test_fixed_delay_ignores_recovery_window(self):
        p = position(); p['x25'] = dict(ladder=True, warn=dict(kind='FIXED_DELAY', persist=2, buffer=0.))
        self.call(p, 80., 400); self.call(p, 54., 401)
        self.assertEqual(self.call(p, 54.5, 403)[0], 'TRAIL')


class Damage(unittest.TestCase):
    def test_boundary_ratchet_and_confirm(self):
        t = native_like(); x = 25000 + np.r_[np.zeros(100), np.linspace(0, 30, 100), np.full(700, 30.)]
        t.close = x.copy(); t.x = np.column_stack([x, x + .5, x - .5, x])
        p = dict(direction=1)
        orig = V.S24.feature
        V.S24.feature = lambda tt, i, W=10: dict(sn=2.)
        try:
            E.damage_open(t, 99, p, 1, 1., 5)
            self.assertAlmostEqual(p['dmg25']['boundary'], 24999.5)
            for i in range(100, 300, 5): E.damage_step(t, i, p)
            self.assertGreater(p['dmg25']['boundary'], 25000)
            b = p['dmg25']['boundary']; t.close[300:] = b - 2.5
            E.damage_step(t, 300, p); self.assertFalse(p['dmg25']['confirmed'])
            E.damage_step(t, 305, p); self.assertTrue(p['dmg25']['confirmed'])
        finally: V.S24.feature = orig


class Evidence(unittest.TestCase):
    def setUp(self):
        self.t = native_like(600); self.orig = V.S24.feature; V.S24.feature = lambda tt, i, W=10: dict(sf=1.)
    def tearDown(self): V.S24.feature = self.orig
    def test_classes(self):
        t = self.t; t.f[:, 3] = 25000.; t.f[500, 3] = 25003.
        self.assertEqual(N.evidence(t, 500, 1, 5, .25)[0], 'AGREES')
        self.assertEqual(N.evidence(t, 500, -1, 5, .25)[0], 'OPPOSES')
        t.f[500, 3] = 25000.1; self.assertEqual(N.evidence(t, 500, 1, 5, .25)[0], 'NEUTRAL')
        self.assertEqual(N.evidence(t, 500, 1, 5, 0.)[0], 'AGREES')
    def test_unavailable(self):
        t = self.t; t.fage24[495] = 9; self.assertEqual(N.evidence(t, 500, 1, 5, 0.)[1], 'STALE_ENDPOINT'); t.fage24[495] = 1
        t.fage24[450:500] = 3; self.assertEqual(N.evidence(t, 500, 1, 5, 0.)[1], 'COVERAGE')


class RealTapes(unittest.TestCase):
    def test_identity_lock(self):
        for t in NAT:
            a = run_day(t, cfg(262, anchor='FILL', uplift=.10)); b = run_day(t, REG['REF25:B'])
            self.assertEqual(a['bank']['events'], b['bank']['events'])
    def test_identity_warning_zero(self):
        for t in NAT:
            a = run_day(t, cfg(263, persist=0, buffer=0.)); b = run_day(t, REG['REF25:B'])
            self.assertEqual(a['bank']['events'], b['bank']['events'])
    def test_limit_never_widens(self):
        seen = 0
        for t in NAT:
            z = run_state(t, cfg(266, k=1., cap=.08))
            for g in z['groups']:
                m = g['positions'][0]['meta14'].get('limit25')
                if m: seen += 1; self.assertLessEqual(m['limit'], m['original'])
        self.assertGreater(seen, 0)
    def test_retry_consumes_submissions(self):
        c = cfg(268, life=30, reprice='ORIGINAL_PRICE')
        for t in NAT:
            z = R.V.P18.trim(R.engine_run(t, c, F.settings(c), F.signature(c), c.id, 'adverse', 30000, 10000, participation_override=0.))
            buys = [e for e in z['trace'] if e['event'] == 'BUY_INTENT']
            self.assertLessEqual(len(buys), 6); self.assertEqual(z['net'], 0.)
            self.assertTrue(any(d['kind'] == 'RETRY25' for d in z.get('diag25', [])) or not buys)
    def test_add_is_one_lot_and_closes_with_parent(self):
        c = cfg(273, arm=.25, confirm='GAIN_ONLY'); t = NAT[1]; z = run_day(t, c)
        g = z['groups'][0]
        self.assertLessEqual(len(g['positions']), 2)
        if len(g['positions']) == 2: self.assertEqual(g['positions'][1]['lots'], 1)
        self.assertTrue(all(p['open'] == 0 for p in g['positions']) or z['unresolved'])
    def test_cash_identity(self):
        for c in (cfg(262, anchor='DECISION', uplift=0.), cfg(271, retain=.5, when='ALWAYS_AFTER_ARM'), cfg(272, W=30, thr=1.), cfg(273, arm=.25, confirm='GAIN_ONLY')):
            for t in NAT:
                z = run_day(t, c); b = z['bank']; cash = b['opening']
                for e in b['events']: cash += (-1 if e['side'] == 'BUY' else 1) * e['premium'] - e['fees']
                self.assertEqual(cash, b['cash'])
    def test_restart_identical(self):
        for c in (cfg(263, persist=5, buffer=.5), cfg(264, k=1., persist=5), cfg(265, renew=4, hurdle=.5)):
            t = NAT[1]; full = run_state(t, c); first = run_state(t, c, stop_at=18300)
            import engine25 as E25
            resumed = run_state(t, c, state=E25.decode(E25.encode(first['state'])))
            self.assertEqual(E25.encode(full), E25.encode(resumed))
    def test_no_lookahead_native(self):
        import engine25 as E25
        for c in (cfg(262, anchor='DECISION', uplift=.05), cfg(263, persist=5, buffer=1.), cfg(264, k=.5, persist=5),
                  cfg(265, renew=2, hurdle=.5), cfg(266, k=.25, cap=.02), cfg(267, W=15, band=.25, fallback='INDEX_OPTIONS'),
                  cfg(271, retain=.75, when='ONLY_AFTER_DAMAGE'), cfg(272, W=60, thr=1.), cfg(273, arm=.25, confirm='INDEX_PROGRESS')):
            for t in NAT:
                for K in (16000, 17900, 18400, 19200):
                    a = run_state(t, c, stop_at=K); b = run_state(perturbed(t, K - 1), c, stop_at=K)
                    self.assertEqual(E25.encode(a['state']), E25.encode(b['state']), (c.id, t.day, K))
    def test_no_lookahead_minute(self):
        import engine25 as E25
        days = BOOKS['NIFTY'][::40] + BOOKS['SENSEX'][::20]
        for c in (cfg(262, 'NO_ADD', anchor='DECISION', uplift=.05), cfg(265, 'TL60', renew=2, hurdle=.5), cfg(266, 'B', k=.25, cap=.02),
                  cfg(271, 'NO_ADD', retain=.5, when='ALWAYS_AFTER_ARM'), cfg(272, 'TL60', W=60, thr=1.), cfg(273, 'B', arm=.25, confirm='GAIN_ONLY'),
                  REG[F.find(264, dict(k=1., persist=0)) + ':LOSS_ONLY@NO_ADD']):
            for t in days:
                for K in (300, 330, 350):
                    a = run_state(t, c, stop_at=K); b = run_state(perturbed(t, K - 1), c, stop_at=K)
                    self.assertEqual(E25.encode(a['state']), E25.encode(b['state']), (c.id, t.day, K))
    def test_state_filter_subset(self):
        c = REG[F.find(269, dict(policy='CURRENT_MATCH', ttl=60)) + '@S60']; old = REG['EN269:C:OLD_STATE:policySTORED_MATCH_ttl180@S60']
        for t in BOOKS['NIFTY'][::10]:
            a = N.planmap(t, c); b = N.planmap(t, old)
            self.assertTrue(set(a) <= set(b))
            self.assertEqual({i for i, p in a.items() if p.get('stream22') == 'P'}, {i for i, p in b.items() if p.get('stream22') == 'P'})


def receipt():
    import time
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    r = unittest.TextTestRunner(verbosity=2).run(suite)
    V.atomic(V.HERE / 'test25.json', dict(status='PASS' if r.wasSuccessful() else 'FAIL', tests=r.testsRun,
             failures=len(r.failures), errors=len(r.errors), utc=time.time()))
    assert r.wasSuccessful()


if __name__ == '__main__':
    if '--receipt' in sys.argv: receipt()
    else: unittest.main()

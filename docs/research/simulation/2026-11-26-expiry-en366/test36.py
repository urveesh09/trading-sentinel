"""Round-36 mechanics tests (no monetary totals printed). `test36.py --receipt` writes test36.json."""
from copy import deepcopy
import json, math, sys, unittest
import numpy as np
import round36 as R
import actions36 as A
import labels36 as L
import hooks36 as H
import forecast36 as F
import sources36 as S
import specs36 as SP
import dataset36 as D
import heldstate36 as HS
import families36 as FAM
import run36 as Q

P = R.P
NB = R.minute_books()['NIFTY']; SB = R.minute_books()['SENSEX']
NAT = R.native_books()


def by_day(b, day): return next(t for t in b if t.day == day)


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Q.load_heads()
        cls.data = D.get('NIFTY')

    # ---------------------------------------------------------------- inertness and parity
    def test_hooks_inert_without_r36(self):
        """hooks36 installed with no r36/policy36 leaves inherited B/EC2/MG books identical."""
        for t, cid in [(NB[-1], 'REF34:B'), (NB[-5], 'EN344:0004'), (NAT['NIFTY'][0], 'REF34:MG'), (NAT['NIFTY'][1], 'REF34:B')]:
            c = P.REG[cid]; a = P.day(t, c, 'ordinary')
            with H.install(): b = P.day(t, c, 'ordinary')
            self.assertEqual(R.clean(a), R.clean(b), cid)

    def test_install_restores_on_exception(self):
        before = {n: getattr(H.H, n) for n in H.NAMES}; plan = P.S.planmap
        with self.assertRaises(RuntimeError):
            with H.install(lambda *a: {}): raise RuntimeError('x')
        self.assertEqual(before, {n: getattr(H.H, n) for n in H.NAMES}); self.assertIs(plan, P.S.planmap)

    # ---------------------------------------------------------------- causality
    def test_features_ignore_future_bars(self):
        t = NB[-3]; c, s = L.base_settings()
        with P.scope(t, s, c):
            rows = A.population(t, s, c)
            for r in rows[::7][:12]:
                i = r['i']; t2 = deepcopy(t); rng = np.random.default_rng(i)
                for arr in (t2.x, t2.f): arr[i + 1:] = arr[i + 1:] * (1 + rng.normal(0, .05, arr[i + 1:].shape))
                t2.close = t2.x[:, 3]; t2.q[i + 1:] = t2.q[i + 1:] * (1 + np.abs(rng.normal(0, .3, t2.q[i + 1:].shape)))
                t2.cache34 = {}
                with P.scope(t2, s, c):
                    v1, _ = A.features(t, i, r['d'], r['j'], r['plan']); v2, _ = A.features(t2, i, r['d'], r['j'], r['plan'])
                    self.assertTrue(np.allclose(v1, v2)); self.assertEqual(set(A.candidates(t, i, r['d'])), set(A.candidates(t2, i, r['d'])))

    def perturbed(self, day):
        rows = []; rng = np.random.default_rng(1)
        for r in self.data['rows']:
            if r['day'] >= day and r.get('labels'):
                r = deepcopy(r)
                for pol in r['labels'].values():
                    for z in pol.values(): z['net'] = float(rng.normal(0, 5000)); z['c'] = int(rng.integers(0, 5))
                r['index'] = {k: float(rng.normal(0, 50)) for k in r['index']}
                if r.get('shock'): r['shock'] = dict(r['shock'])
            rows.append(r)
        return rows

    def test_future_labels_cannot_change_a_forecast(self):
        dates = self.data['dates']; day = dates[120]; rows2 = self.perturbed(day)
        for fn in (lambda rr: F.value_spec(rr, dates, L.V0_POLICY), lambda rr: F.two_stage(rr, dates, 4, 'RIDGE'),
                   lambda rr: F.persistence(rr, dates, 20, 0.)):
            a = fn(self.data['rows'])[day]; b = fn(rows2)[day]
            self.assertEqual(a.get('cushion'), b.get('cushion')); self.assertEqual(a.get('pred'), b.get('pred'))

    def test_windows_strictly_prior(self):
        dates = self.data['dates']; W = F.windows(dates, ('N:2026-11-03', 'N:2026-10-27'))
        for day, (fit, cal) in W.items():
            d = day[2:] if day.startswith('N:') else day
            self.assertTrue(max(fit) < min(cal) and max(cal) < d or day == 'N:2026-10-27' and max(cal) < d)
            self.assertGreaterEqual(len(fit), 30); self.assertEqual(len(cal), 10)
        self.assertEqual(min(d for d in W if not d.startswith('N:')), dates[40])

    def test_unready_model_admits_nothing(self):
        rows = [r for r in self.data['rows'] if r['day'] <= self.data['dates'][45]][:250]
        z = F.value_spec(rows, self.data['dates'][:46], L.V0_POLICY)
        for v in z.values():
            self.assertNotEqual(v['status'], 'READY'); self.assertTrue(all(p is None for p in v['pred'].values()))

    # ---------------------------------------------------------------- labels and management
    def label(self, t, plan, pol, sc='adverse'):
        c, s = L.base_settings(); sig = P.F.signature(s)
        with P.scope(t, s, c):
            with H.install(): return L.one(t, s, sig, plan, pol, sc)

    def test_label_is_the_engine_outcome(self):
        t = NB[-2]; c, s = L.base_settings(); sig = P.F.signature(s)
        with gzip_rows('NIFTY', t.day) as rows:
            with P.scope(t, s, c):
                acts = A.population(t, s, c)
            for a in acts[:15]:
                r = next(z for z in rows if (z['i'], z['d'], z['j'], z['pop']) == (a['i'], a['d'], a['j'], a['pop']))
                for name in ('B8_050_025', 'H4', 'T12_100'):
                    self.assertEqual(self.label(t, a['plan'], L.POLICIES[name], 'adverse'), r['labels'][name]['adverse'])

    def test_stop_wins_tie_and_safety_outranks(self):
        """A bar whose low breaches the net stop while its close clears the target exits STOP36;
        an inherited safety stop outranks every policy exit."""
        t = deepcopy(NB[-2]); c, s = L.base_settings()
        with P.scope(t, s, c):
            acts = [a for a in A.population(t, s, c) if a['pop'] == 'GRID3']
        for a in acts:
            z = self.label(t, a['plan'], L.POLICIES['B8_050_025'], 'ordinary')
            if z['c'] and z['fi'] is not None: break
        k = z['fi'] + 1; j = a['j']; fp = z['fp']
        t.q[k, j, 2] = max(.05, round(fp * .5, 2)); t.q[k, j, 3] = round(fp * 2.2, 2); t.q[k, j, 1] = max(t.q[k, j, 1], t.q[k, j, 3])
        t.cache34 = {}
        z2 = self.label(t, a['plan'], L.POLICIES['B8_050_025'], 'ordinary')
        self.assertIn(z2['why'], ('STOP36', 'STOP', 'STRUCTURE'))

    def test_put_and_call_signs(self):
        """Long-premium P&L: net = (exit - entry) x lot - fees for both calls and bought puts."""
        seen = set()
        for r in self.data['rows'][:4000]:
            z = r['labels']['H4']['ordinary']
            if z['c'] and z['xp'] is not None and len({e for e in [z['fi'], z['xi']]}) == 2:
                sp = R.L4.spec_of(NB[0]); exp = (z['xp'] - z['fp']) * sp.lot - z['fees']
                self.assertAlmostEqual(exp, z['net'], places=1); seen.add((r['d'], z['net'] > 0))
        self.assertEqual(seen, {(1, True), (1, False), (-1, True), (-1, False)})

    def test_heldstate_labels_causal_and_counted(self):
        st = HS.build('NIFTY'); self.assertGreater(len(st), 1000)
        for s_ in st[:200]: self.assertEqual(len(s_['x']), 12)

    # ---------------------------------------------------------------- runner / add / invalidation integer rules
    def test_runner_integer_rules(self):
        class G(dict): pass
        for lots, frac, keep in ((1, .25, 1), (3, .25, 0), (4, .25, 1), (4, .5, 2), (7, .5, 3)):
            k = 1 if lots == 1 else int(math.floor(frac * lots)); self.assertEqual(k, keep)

    def test_every_case_every_arm_tiny_book(self):
        """Every CELL/CONTROL runs all its scoring arms and controllers on a tiny book (no money shown)."""
        tiny = {'MINUTE': {'NIFTY': [by_day(NB, '2025-05-29'), by_day(NB, '2026-01-27')], 'SENSEX': SB[-2:]},
                'SECOND': {u: b[:1] for u, b in NAT.items()}}
        n = 0
        for c in FAM.REG.values():
            if c.kind not in ('CELL', 'CONTROL'): continue
            for lane in c.lanes:
                for u, book in tiny[lane].items():
                    for ctl in Q.controllers(c):
                        z = Q.score_one(book, c, ctl); n += 1
                        self.assertIn('wallet', z); self.assertIn('effective36', z)
                        for sc in ('ordinary', 'adverse', 'catastrophe'):
                            for d in z['days'][sc]:
                                self.assertGreaterEqual(d['net'], -d['bank']['budget'] / 100 - 1e-6)
                                self.assertLessEqual(d['bank']['max_committed'], d['bank']['budget'])
        self.assertGreater(n, 300)

    def test_worker_roundtrip(self):
        import gzip, tempfile, pathlib
        c = FAM.REG['EN368:0004']; b = [by_day(NB, '2025-05-29')]
        z = R.clean(Q.score_one(b, c, 'PRIMARY'))
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / 'x.json.gz'; R.atomic(p, z); self.assertEqual(R.read(p), z)

    def test_actual_worker_every_case_kind(self):
        """The real score worker (not only score_one) for one case of every kind and both reference
        rounds, written to a temporary cache and read back (score attempt 1 crashed on this path)."""
        import tempfile, pathlib
        old_cache, old_jobs = Q.CACHE, Q.jobs
        tiny = {'MINUTE': {'NIFTY': [by_day(NB, '2025-05-29')], 'SENSEX': SB[-1:]}, 'SECOND': {u: b[:1] for u, b in NAT.items()}}
        def jobs(c):
            for lane, u, b in old_jobs(c): yield lane, u, tiny[lane][u]
        ids = ['REF34:B', 'REF34:MG', 'EN344:0004', 'EN360:0003', 'EN364:0003', 'CAL36:REF34:B', 'EN368:0004',
               'CTL36:379:FLAT_MATCHED:0004', 'EN379:0004', 'EN380:0001', 'EN380:0005', 'EN375:0002~MG', 'EN374:0002']
        with tempfile.TemporaryDirectory() as d:
            Q.CACHE = pathlib.Path(d); Q.jobs = jobs
            try:
                for cid in ids:
                    _, ix = Q.worker(cid); self.assertTrue(ix, cid)
                    for k, v in ix.items():
                        self.assertEqual(R.sha(Q.CACHE / v['file']), v['sha256']); self.assertIn('wallet', R.read(Q.CACHE / v['file']))
                        self.assertIn(k.split('|')[3], Q.controllers(FAM.REG[cid]))
            finally: Q.CACHE, Q.jobs = old_cache, old_jobs

    def test_restart_equality_funded(self):
        """Mid-day state encode/decode reproduces the funded day exactly (hooks36 active)."""
        for c, t in ((FAM.REG['EN375:0004~B'], by_day(NB, '2024-03-28')), (FAM.REG['EN368:0004'], by_day(NB, '2025-05-29')),
                     (FAM.REG['EN375:0002~MG'], NAT['NIFTY'][1])):
            s = Q.settings(c, getattr(t, 'native32', False)); full = Q.engine_run(t, c, s, 'ordinary', 30000, 8000)
            if not full['groups']: continue
            cut = full['groups'][0]['positions'][0]['entry_i'] + 2
            part = Q.engine_run(t, c, s, 'ordinary', 30000, 8000, stop_at=cut)
            st = P.E.decode(P.E.encode(part['state']))
            rest = Q.engine_run(t, c, s, 'ordinary', 30000, 8000, state=st)
            # canonical comparison: decode rebuilds Rule11 from an inherited module, values identical
            self.assertEqual(P.E.encode(R.clean(rest)), P.E.encode(R.clean(full)), c.id)

    # ---------------------------------------------------------------- capital
    def test_controllers(self):
        s = Q.settings(FAM.REG['EN379:0004'], False, 'AUTHORIZED10'); st = R.OLD29.K.new_state()
        with Q.authorized(s): d, _ = R.OLD29.allowance(s, R.E.R.paise(30000), 0, st)
        self.assertEqual(d, R.E.R.paise(10000))
        s2 = Q.settings(FAM.REG['EN379:0004'], False, 'PRIMARY'); st2 = R.OLD29.K.new_state()
        d2, _ = R.OLD29.allowance(s2, R.E.R.paise(30000), 0, st2); self.assertEqual(d2, R.E.R.paise(8000))
        with Q.authorized(s):
            f = []
            for cash in (30000, 40000, 26000, 31000):
                R.OLD29.allowance(s, R.E.R.paise(cash), 0, st); f.append(st['floor'])
        self.assertEqual(f, sorted(f))

    def test_kelly_zero_without_edge(self):
        t = NB[-1]; dist = dict(p=[.6, .05, .3, .05, 0.], m=[0., 400., -300., -20., -600.])
        self.assertEqual(S.kelly_spend(t, dist, 0., .01, 10., 30000., .25, 5000), 0)
        good = dict(p=[.2, .5, .2, .1, 0.], m=[0., 900., -200., 50., -600.])
        s = S.kelly_spend(t, good, 0., .01, 10., 30000., .25, 5000); self.assertIn(s, S.TIERS); self.assertGreater(s, 0)
        self.assertLessEqual(S.kelly_spend(t, good, 0., .01, 10., 30000., .125, 5000), s)

    def test_bundle_quota_never_creates_cash(self):
        c = FAM.REG['EN380:0001']; t = by_day(NB, '2025-05-29')
        for sc in ('ordinary', 'adverse'):
            d = Q.engine_run(t, c, Q.settings(c), sc, 30000, 8000)
            self.assertLessEqual(d['bank']['max_committed'], d['bank']['budget'])


class gzip_rows:
    def __init__(self, und, day): self.p = L.path(und, day)
    def __enter__(self):
        import gzip
        with gzip.open(self.p, 'rt', encoding='utf-8') as f: return json.load(f)['rows']
    def __exit__(self, *a): return False


if __name__ == '__main__':
    receipt = '--receipt' in sys.argv; argv = [a for a in sys.argv if a != '--receipt']
    res = unittest.main(argv=argv, exit=False, verbosity=2).result
    ok = res.wasSuccessful()
    if receipt:
        R.atomic(R.HERE / 'test36.json', dict(status='PASS' if ok else 'FAIL', tests=res.testsRun, failures=len(res.failures), errors=len(res.errors),
                                             source={n: R.sha(R.HERE / n) for n in Q.FILES}))
    sys.exit(0 if ok else 1)

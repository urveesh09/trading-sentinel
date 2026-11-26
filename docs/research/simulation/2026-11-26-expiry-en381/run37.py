"""Inventory, freeze, score, and verify the first staged round-37 source study."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import sys

import numpy as np
import replay37 as L
from replay37 import HERE, R, P

ROOT = HERE.parents[3]
LOCAL = HERE / '_local'
LEDGERS = LOCAL / 'ledgers'
GIB = 1024 ** 3
FILES = ('PLAN.md', 'sources37.py', 'replay37.py', 'run37.py', 'verify37.py', 'test37.py', 'repair37.py')
BY_ID = {c.id: c for c in L.cases()}
BOOKS = None

PENDING = {
    386: ('EVIDENCE_REQUIRED', 'Verify expiry-minute futures volume units and dated continuous front-contract identity.'),
    389: ('EVIDENCE_REQUIRED', 'Verify same-time expiry-minute futures volume units and dated rollover.'),
    391: ('BLOCKED_DATA', 'No sealed point-in-time weighted component bundle identified.'),
    392: ('BLOCKED_DATA', 'No sealed point-in-time weighted component and sector bundle identified.'),
    393: ('BLOCKED_DATA', 'No sealed official statement payload/first receipt/revision history identified.'),
    394: ('BLOCKED_DATA', 'Second trade bars do not contain sequenced received futures depth.'),
    395: ('BLOCKED_DATA', 'No core panel of repeated received bid prices and displayed sizes.'),
    396: ('BLOCKED_DATA', 'No synchronized point-in-time basket and received futures/option depth.'),
    397: ('BLOCKED_DATA', 'Minute OI vintages do not establish publication age.'),
    398: ('PENDING_IMPLEMENTATION', 'Needs earlier-date same-strike and own-contract residual estimation.'),
    399: ('PENDING_IMPLEMENTATION', 'Needs prior-date long-horizon action labels and calibration.'),
    400: ('EVIDENCE_REQUIRED', 'Morning availability must be checked per date along with futures volume and expiry identity.'),
    401: ('PENDING_IMPLEMENTATION', 'Needs registered action features and action-specific outcome population.'),
    402: ('PENDING_IMPLEMENTATION', 'Needs action path labels and date-grouped analogue calibration.'),
    403: ('PENDING_IMPLEMENTATION', 'Needs time-to-exit labels on the exact competing-risk action policies.'),
    404: ('PENDING_IMPLEMENTATION', 'Needs a B-domain held-state branch with exact remaining quantity/fees.'),
    405: ('PENDING_IMPLEMENTATION', 'Needs an actual B-policy management replay with stall and giveback controls.'),
    406: ('PENDING_IMPLEMENTATION', 'Needs actual quantity-specific marginal labels and support.'),
    407: ('PENDING_IMPLEMENTATION', 'Needs fixed B/L quantity and same-contract controls while keeping actual fees.'),
    408: ('PENDING_IMPLEMENTATION', 'Needs earlier-date action estimates and attainable tiers.'),
    409: ('PENDING_IMPLEMENTATION', 'Needs causal auxiliary eligibility and a shared account replay.'),
    410: ('PENDING_IMPLEMENTATION', 'Needs fixed and earlier-date source selection in the account engine.'),
}


def books():
    global BOOKS
    if BOOKS is None:
        BOOKS = R.minute_books()
    return BOOKS


def digest(value):
    return hashlib.sha256(json.dumps(R.clean(value), sort_keys=True, default=str).encode()).hexdigest()


def tape_receipt(t):
    h = hashlib.sha256()
    for a in (t.minute, t.x, t.f, t.q, t.strikes, t.kinds, t.sigma15,
              *(t.features[k] for k in sorted(t.features))):
        h.update(str((a.dtype, a.shape)).encode())
        h.update(np.ascontiguousarray(a).tobytes())
    h.update(json.dumps(t.symbols).encode())
    afternoon = (t.minute >= 780) & (t.minute <= 885)
    morning = (t.minute >= 585) & (t.minute <= 765)
    return dict(sha256=h.hexdigest(), start=int(t.minute[0]), end=int(t.minute[-1]),
                index_afternoon=int(np.isfinite(t.x[afternoon, 3]).sum()),
                futures_afternoon=int(np.isfinite(t.f[afternoon, 3]).sum()),
                minute_option_afternoon=int(np.isfinite(t.q[afternoon, :, 3]).any(axis=1).sum()),
                index_morning=int(np.isfinite(t.x[morning, 3]).sum()),
                futures_morning=int(np.isfinite(t.f[morning, 3]).sum()),
                option_morning=int(np.isfinite(t.q[morning, :, 3]).any(axis=1).sum()),
                contracts=len(t.symbols), futures_volume_column=t.f.shape[1] > 4)


def evidence():
    return {u: {t.day: tape_receipt(t) for t in book} for u, book in books().items()}


def ancestor_sources():
    modules = set()
    for m in list(sys.modules.values()):
        path = getattr(m, '__file__', None)
        if not path:
            continue
        p = Path(path).resolve()
        if ROOT in p.parents and HERE not in p.parents and p.suffix == '.py':
            modules.add(p)
    return {p.relative_to(ROOT).as_posix(): R.sha(p) for p in sorted(modules)}


def activity(case, u):
    shapes, counts = [], Counter()
    for t in books()[u]:
        d = L.replay(t, case, 'adverse')
        counts.update(L.counts(t, case, d))
        shapes.append([(r['i'], r['side'], r.get('j'), r.get('limit')) for r in d['opportunities37']])
    return dict(counts=counts, source_shape=digest(shapes))


def preflight_job(cid):
    return cid, {u: activity(BY_ID[cid], u) for u in books()}


def preflight(workers):
    if (HERE / 'phase0.json').exists():
        raise FileExistsError('phase0.json')
    coverage = evidence()
    free = shutil.disk_usage(HERE).free
    assert free >= 12 * GIB
    with ProcessPoolExecutor(max_workers=workers) as pool:
        raw = dict(pool.map(preflight_job, BY_ID, chunksize=3))
    aliases = {}
    for u in coverage:
        seen = {}
        for cid, row in raw.items():
            c = BY_ID[cid]
            key = (row[u]['source_shape'], c.management, c.horizon, c.quantity)
            prior = seen.setdefault(key, cid)
            if prior != cid:
                aliases[f'{u}|{cid}'] = prior
    families = {}
    for f in L.proposal():
        n = int(f['id'][2:])
        status, reason = PENDING.get(n, ('READY_FOR_STAGED_SCORE', 'Normalized minute research.'))
        if n in (386, 389) and all(not r['futures_volume_column'] for d in coverage.values() for r in d.values()):
            status, reason = 'BLOCKED_DATA', 'Sealed scorer futures arrays have OHLC only. Volume and dated rollover need a separate sealed input.'
        families[f['id']] = dict(status=status, reason=reason, registered_cells=[c['id'] for c in f['cells']])
    R.atomic(HERE / 'phase0.json', R.clean(dict(status='PASS', coverage=coverage, activities=raw, aliases=aliases,
             families=families, free_bytes=free, run_limit_bytes=2 * GIB,
             recorded_native_dates=R.DATA.META['sessions'], financial_results_inspected=False)))


def prepare():
    assert not (HERE / 'freeze.json').exists()
    tests = R.read(HERE / 'tests.json')
    assert tests['status'] == 'PASS' and tests['source'] == {n: R.sha(HERE / n) for n in FILES}
    phase = R.read(HERE / 'phase0.json')
    assert phase['coverage'] == evidence()
    proposal_dir = HERE.with_name(HERE.name + '-plan')
    ancestor = ancestor_sources()
    round36 = HERE.parent / '2026-11-26-expiry-en366'
    inputs = {p.relative_to(ROOT).as_posix(): R.sha(p) for p in (
        *(proposal_dir / n for n in ('grid37.json', 'CONTRACT37.md', 'FAMILIES37.md', 'PROTOCOL37.md')),
        *(round36 / n for n in ('freeze36.json', 'ledger-index36.json', 'parity36.json')),
        P.HERE / 'ledger-index34.json',
    )}
    R.atomic(HERE / 'freeze.json', R.clean(dict(source={n: R.sha(HERE / n) for n in FILES},
             receipts={n: R.sha(HERE / n) for n in ('phase0.json', 'tests.json')},
             inputs=inputs, ancestor=ancestor, registry=L.registry(), head=R.git('rev-parse', 'HEAD'),
             packages={n: importlib.metadata.version(n) for n in ('numpy', 'pandas', 'scipy', 'scikit-learn')},
             python=sys.version, exposure='All dates previously exposed. New source money inspected only after Git freeze.')))


def verify_freeze():
    z = R.read(HERE / 'freeze.json')
    for n, h in (z['source'] | z['receipts']).items():
        assert R.sha(HERE / n) == h, n
    for n, h in (z['inputs'] | z['ancestor']).items():
        assert R.sha(ROOT / n) == h, n
    assert z['registry'] == R.clean(L.registry())
    assert z['python'] == sys.version
    assert all(importlib.metadata.version(k) == v for k, v in z['packages'].items())
    assert not R.git('status', '--porcelain', '--', *(str(HERE / n) for n in (*z['source'], *z['receipts'], 'freeze.json')))
    return z


def wallet(book, case, arm, controller, independent):
    setting = L.settings(case, controller)
    risk = R.OLD29
    s = risk.K.new_state()
    total = swept = peak = worst = 0.
    carry = False
    rows = []
    for t, day in zip(book, independent, strict=True):
        cash = round(30000 + total - swept, 2)
        budget, _ = risk.allowance(setting, L.E.R.paise(cash), peak - total, s)
        budget = 0 if carry else budget
        if budget == day['budget'] and L.E.R.paise(cash) >= budget:
            offset = L.E.R.paise(cash) - day['opening']
            orders = [dict(e, cash=e['cash'] + offset, action=dict(e['action'], controller_id=controller)) for e in day['orders']]
            d = dict(day, opening=L.E.R.paise(cash), cash=day['cash'] + offset, orders=orders)
        else:
            d = L.ledger(t, case, L.replay(t, case, arm, controller, cash, budget / 100))
        worst = max(worst, peak - total - min(0, d['marked_worst']))
        total = round(total + d['net'], 2)
        peak = max(peak, total)
        swept = L.E.R.sweep(L.E.R.paise(total), L.E.R.paise(swept), setting['sweep']) / 100
        rows.append(dict(day=t.day, net=d['net'], marked_worst=d['marked_worst'], budget=budget / 100,
                         spent=d['commitment'] / 100, unresolved=d['unresolved'], carry_block=carry,
                         events=d['orders']))
        carry = carry or d['unresolved'] > 0
    return dict(P=total, swept=swept, cash=round(30000 + total - swept, 2), marked_drawdown=round(worst, 2), rows=rows)


def write_job(job):
    cid, u = job
    c = BY_ID[cid]
    b = books()[u]
    arms = {}
    for arm in L.SCENARIOS:
        days = [L.ledger(t, c, L.replay(t, c, arm)) for t in b]
        arms[arm] = dict(days=days)
        if arm in ('ordinary', 'adverse', 'catastrophe'):
            arms[arm]['wallets'] = {ctl: wallet(b, c, arm, ctl, days) for ctl in ('PRIMARY', 'LEGACY')}
    key = f'{u}|{cid}'
    dest = LEDGERS / (hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz')
    R.atomic(dest, R.clean(dict(case=cid, underlying=u, arms=arms)))
    return key, dict(file=dest.name, sha256=R.sha(dest), bytes=dest.stat().st_size)


def score(workers):
    verify_freeze()
    phase = R.read(HERE / 'phase0.json')
    assert phase['coverage'] == evidence()
    assert shutil.disk_usage(HERE).free >= 12 * GIB
    LEDGERS.mkdir(parents=True, exist_ok=False)
    R.atomic(LOCAL / 'started.json', dict(head=R.git('rev-parse', 'HEAD'), freeze=R.sha(HERE / 'freeze.json')))
    jobs = [(cid, u) for cid in BY_ID for u in books() if f'{u}|{cid}' not in phase['aliases']]
    index, written = {}, 0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for key, value in pool.map(write_job, jobs, chunksize=1):
            index[key] = value
            written += value['bytes']
            assert written < 2 * GIB
            if len(index) % 12 == 0 or len(index) == len(jobs):
                R.atomic(LOCAL / 'checkpoint.json', index)
                print(f'Scored {len(index)}/{len(jobs)} unique books', flush=True)
    verify_freeze()
    for key, other in phase['aliases'].items():
        index[key] = dict(reuse=f'{key.split("|")[0]}|{other}')
    R.atomic(HERE / 'ledger-index.json', index)


if __name__ == '__main__':
    cmd = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    if cmd == 'prepare':
        prepare()
    else:
        {'preflight': preflight, 'score': score}[cmd](workers)

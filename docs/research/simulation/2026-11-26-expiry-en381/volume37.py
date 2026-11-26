"""Dated minute futures-volume joins and the EN386/389 source state machines."""
from collections import Counter, defaultdict
from dataclasses import asdict
from functools import lru_cache
import hashlib
import sqlite3
import sys
import numpy as np

import replay37 as L
import run37 as Run
import verify37 as Verify
from replay37 import HERE, R, P
from sources37 import Event, Path, coin


@lru_cache(maxsize=1)
def archived_futures():
    older = HERE.parent / '2026-11-02-expiry-e02'
    later = HERE.parent / '2026-11-17-expiry-en'
    data = (
        (older / '_local/data.sqlite', R.read(older / 'data-binding.json')['files_sha256']['data.sqlite'], "'NIFTY'"),
        (later / '_local/exam2026.sqlite', R.read(later / 'data-binding4.json')['export_sha256'], 'underlying'),
    )
    out = defaultdict(dict)
    for path, sha, symbol in data:
        assert R.sha(path) == sha, path
        with sqlite3.connect(path.resolve().as_uri() + '?mode=ro&immutable=1', uri=True) as con:
            rows = con.execute(f"SELECT {symbol},expiry,datetime,open,high,low,close,volume FROM candles WHERE kind='future' ORDER BY datetime")
            for u, exp, stamp, *values in rows:
                day = stamp[:10]
                minute = int(stamp[11:13]) * 60 + int(stamp[14:16]) + 1
                out[u, day].setdefault(exp, {})[minute] = values
    return out, {str(p.relative_to(Run.ROOT)): h for p, h, _ in data}


def join(t, records):
    available = [(exp, rows) for exp, rows in records.get((t.und, t.day), {}).items() if exp and exp >= t.day]
    if len(available) != 1:
        return np.full(t.n, np.nan), dict(status='MISSING_OR_AMBIGUOUS_DATED_FUTURE')
    exp, rows = available[0]
    v = np.full(t.n, np.nan)
    compared = 0
    for i, m in enumerate(t.minute):
        raw = rows.get(int(m))
        if raw is None or not np.isfinite(t.f[i]).all():
            continue
        if not np.allclose(t.f[i], raw[:4], rtol=0, atol=.0001):
            return np.full(t.n, np.nan), dict(status='OHLC_MISMATCH', expiry=exp, first_clock=int(m))
        compared += 1
        if raw[4] is not None and raw[4] >= 0:
            v[i] = raw[4]
    v[(v == 0) & ~np.isfinite(t.f[:, 3])] = np.nan
    positive = int(np.count_nonzero(v > 0))
    decreases = int(np.count_nonzero(np.diff(v) < 0))
    usable = compared >= 100 and positive >= 50 and decreases >= 10
    if not usable:
        v[:] = np.nan
    return v, dict(status='USABLE' if usable else 'INSUFFICIENT_INTERVAL_VOLUME', expiry=exp, ohlc_overlap=compared,
                   positive_bars=positive, decreases=decreases)


def three(v):
    result = np.full(len(v), np.nan)
    result[2:] = v[2:] + v[1:-1] + v[:-2]
    return result


def median_by_clock(samples, size):
    out = np.full(size, np.nan)
    if len(samples) < 20:
        return out
    a = np.stack(samples[-30:])
    for i in range(size):
        v = a[:, max(0, i - 5):i + 6]
        known = np.isfinite(v)
        if np.count_nonzero(known.any(axis=1)) >= 20:
            out[i] = np.median(v[known])
    return out


@lru_cache(maxsize=1)
def volume_books():
    inputs, hashes = archived_futures()
    coverage, actual = {}, {}
    for u, book in Run.books().items():
        coverage[u] = {}
        history = []
        for t in book:
            v, receipt = join(t, inputs)
            coverage[u][t.day] = dict(receipt, earlier_usable_days=len(history))
            actual[u, t.day] = (v, median_by_clock(history, t.n),
                                median_by_clock([three(p) for p in history], t.n),
                                history[-7] if len(history) >= 7 else np.full(t.n, np.nan))
            if receipt['status'] == 'USABLE':
                history.append(v)
    return actual, coverage, hashes


def event_rows(t, family, x, control, evidence):
    current, one_base, three_base, lagged = evidence
    futures = Path(t.f[:, 3])
    index = Path(t.close)
    current3, lagged3 = three(current), three(lagged)
    armed, quiet, ep = True, 0, None
    out = []
    for i, m in enumerate(t.minute):
        if not 780 <= m <= 885:
            continue
        px, dx = t.close[i], index.delta[i]
        path = index if family == 386 else futures
        scale = path.scale(i)
        if scale is None or not np.isfinite(dx) or not np.isfinite(futures.delta[i]):
            quiet, ep = 0, None
            continue
        if family == 389:
            progress = futures.progress(i, 3, scale)
            impulse = current3[i] if control != 'LAGGED_DATE_VOLUME' else lagged3[i]
            if progress is None or not np.isfinite(index.delta[i - 2:i + 1]).all():
                quiet = 0
                continue
            vol_defined = np.isfinite(impulse) and np.isfinite(three_base[i]) and three_base[i] > 0
            if not vol_defined and control != 'PRICE_ONLY':
                quiet = 0
                continue
            z, er = progress
            d = int(np.sign(z))
            volume_pass = vol_defined and impulse >= x['volume_multiple'] * three_base[i]
            price_pass = abs(z) * np.sqrt(3) >= x['displacement_sigma'] and er >= .50 and d * index.delta[i - 2:i + 1].sum() > 0
            hit = (control == 'PRICE_ONLY' or volume_pass) and (control == 'VOLUME_ONLY' or price_pass) and d != 0
            if hit and armed:
                out.append(Event(i, d, i))
                armed = False
            quiet = quiet + 1 if not hit else 0
            if quiet >= 5:
                armed = True
            continue
        if quiet:
            quiet -= 1
            continue
        if ep is None:
            vol_defined = np.isfinite(current[i]) and np.isfinite(one_base[i]) and one_base[i] > 0
            if (control == 'NO_VOLUME' or (vol_defined and current[i] >= 2 * one_base[i])) and abs(dx) >= x['shock_sigma'] * scale:
                ep = (i, float(px), float(dx))
            continue
        origin, shock_top, shock = ep
        direction = int(np.sign(shock))
        if i - origin > 5 or (control != 'NO_FAILED_EXTREME' and direction * (px - shock_top) > 0):
            ep, quiet = None, 5
            continue
        if control != 'NO_FAILED_EXTREME' and i - origin < x['failed_extreme_minutes']:
            continue
        if direction * (shock_top - px) < abs(shock) / 2 or direction * futures.delta[i] >= 0:
            continue
        d = direction if control == 'CONTINUATION' else -direction
        if control == 'RANDOM_SIDE':
            d = coin(t.und, t.day, i, family)
        out.append(Event(i, d, origin))
        ep, quiet = None, 5
    return out


CONTROL = {386: ('CONTINUATION', 'NO_VOLUME', 'NO_FAILED_EXTREME', 'RANDOM_SIDE'),
           389: ('PRICE_ONLY', 'VOLUME_ONLY', 'LAGGED_DATE_VOLUME')}
SCORE = HERE / '_local/volume'


def cases():
    for f in L.proposal():
        n = int(f['id'][2:])
        if n not in CONTROL:
            continue
        for cell in f['cells']:
            cid, x = cell['id'], cell['parameters']
            for q in ('ONE', 'FIT'):
                yield L.Case(f'{cid}|H_SAFE37|{q}', n, x, 'MAIN', 'H_SAFE37', 20, q)
                yield L.Case(f'{cid}|BASE_LEASE37|{q}', n, x, 'MAIN', 'BASE_LEASE37', None, q)
            for control in CONTROL[n]:
                yield L.Case(f'{cid}|{control}|ONE', n, x, control, 'H_SAFE37', 20, 'ONE')


def bound_events(t, case):
    key = (case.family, tuple(case.parameters.items()), case.control)
    cache = vars(t).setdefault('volume37_cache', {})
    if key not in cache:
        cache[key] = event_rows(t, case.family, case.parameters, case.control, volume_books()[0][t.und, t.day])
    return cache[key]


def preflight():
    target = HERE / 'volume-freeze.json'
    assert not target.exists()
    inputs, coverage, hashes = volume_books()
    counts = {}
    for c in cases():
        counts[c.id] = {}
        for u, b in Run.books().items():
            totals = Counter()
            for t in b:
                d = L.replay(t, c, 'adverse')
                totals.update(L.counts(t, c, d))
                if len(d['opportunities37']):
                    cut = t.n // 2 + 75
                    from copy import copy
                    v = copy(t)
                    v.close, v.f = t.close.copy(), t.f.copy()
                    v.close[cut:] = np.nan
                    v.f[cut:] = np.nan
                    a = event_rows(t, c.family, c.parameters, c.control, inputs[u, t.day])
                    b_cut = event_rows(v, c.family, c.parameters, c.control, inputs[u, t.day])
                    assert [e for e in a if e.bar < cut] == [e for e in b_cut if e.bar < cut]
            counts[c.id][u] = totals
    R.atomic(target, R.clean(dict(status='PRE_SCORE', hashes=hashes, coverage=coverage, counts=counts,
             parent=R.sha(HERE / 'freeze.json'), source=R.sha(HERE / 'volume37.py'),
             plan=R.sha(HERE / 'VOLUME_PLAN.md'), registry=[asdict(c) for c in cases()])))


def score():
    z = R.read(HERE / 'volume-freeze.json')
    assert z['source'] == R.sha(HERE / 'volume37.py') and z['parent'] == R.sha(HERE / 'freeze.json')
    assert z['plan'] == R.sha(HERE / 'VOLUME_PLAN.md')
    assert z['registry'] == R.clean([asdict(c) for c in cases()])
    assert not R.git('status', '--porcelain', '--', *(str(HERE / n) for n in ('volume-freeze.json', 'volume37.py', 'VOLUME_PLAN.md')))
    _, coverage, inputs = volume_books()
    assert inputs == z['hashes'] and coverage == z['coverage']
    assert Run.evidence() == R.read(HERE / 'phase0.json')['coverage']
    SCORE.mkdir(exist_ok=False)
    results = {}
    for c in cases():
        for u, book in Run.books().items():
            key = f'{u}|{c.id}'
            file = SCORE / (hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz')
            arms, summary = {}, {}
            for arm in L.SCENARIOS:
                days = [L.ledger(t, c, L.replay(t, c, arm)) for t in book]
                checks = sum(Verify.verify_day(t, d, arm) for t, d in zip(book, days, strict=True))
                arms[arm] = days
                summary[arm] = dict(**Verify.series(days), independently_reconciled_orders=checks)
            R.atomic(file, R.clean(arms))
            results[key] = dict(file=file.name, sha256=R.sha(file), summary=summary,
                                same_fills=Verify.paired_fills(arms['ordinary'], arms['adverse']))
        print('Volume research', c.id, flush=True)
    R.atomic(HERE / 'volume-results.json', R.clean(results))


if __name__ == '__main__':
    from unittest.mock import patch
    with patch.object(L, 'source_events', bound_events):
        {'preflight': preflight, 'score': score}[sys.argv[1]]()

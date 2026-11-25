"""Independent reconstruction of every round-29 ledger. Separate code from the engine and from run29's controller:
integer cash/fee/inventory replay per event, round-24's mark rebuild, per-bar depth and concurrency, a separate integer
wallet controller (incl. the EN312 headroom fraction), and family rule rechecks coded from the tapes. Fresh-process
reruns sample every family. Passing verifies mechanics, not profitability."""
from collections import Counter, defaultdict
import math, subprocess, sys
import numpy as np
import run29 as Q
import families29 as F
V = Q.V; L4 = V.L4
sys.path.insert(0, str(V.R27))
import verify27 as V27      # noqa: E402  (frozen round-27 verifier: its finance() and round 24's mark rebuild)
VF = V27.VF
CHECKS = Counter()


def p(x): return round(x * 100)


# ------------------------------------------------------------------ money, marks, depth
def finance(t, d):
    sp = L4.spec_of(t); b = d['bank']; cash = b['opening']; inv = defaultdict(int)
    for e in b['events']:
        n = e['lots']; assert isinstance(n, int) and n > 0
        q = n * sp.lot; premium = round(e['price'] * q * 100)
        fee = round(round(sp.order + e['price'] * q * (sp.buy_rate if e['side'] == 'BUY' else sp.sell_rate), 2) * 100)
        assert e['premium'] == premium and e['fees'] == fee, (t.day, e)
        if e['side'] == 'BUY': cash -= premium + fee; inv[e['pid']] += n
        else: assert inv[e['pid']] >= n; cash += premium - fee; inv[e['pid']] -= n
        assert cash == e['cash'] and cash >= 0 and e['i'] > e['decision_i']
    assert cash == b['cash'] and round((cash - b['opening']) / 100, 2) == d['net']
    assert b['max_committed'] <= b['budget'] and cash - b['opening'] >= -b['budget']
    for g in d['groups']:
        for z in g['positions']: assert inv[z['pid']] == z['open']
    return len(b['events'])


def depth(t, d):
    sp = L4.spec_of(t); pj = {z['pid']: z['j'] for g in d['groups'] for z in g['positions']}; used = Counter()
    for e in d['bank']['events']: used[(e['i'], pj[e['pid']])] += e['lots']
    for (i, j), n in used.items(): assert n <= int(t.q[i, j, 4] * .2) // sp.lot, (t.day, i, j, n)
    return len(used)


def spans(t, d):
    return [(g['positions'][0]['entry_i'], max([z.get('exit_i') or t.n for z in g['positions']]),
             g.get('stream29') or g.get('stream22') or 'P') for g in d['groups']]


# ------------------------------------------------------------------ wallet (integer, no allowance/sweep library)
def allowance(s, cash, dd, state):
    k = (s.get('r29') or {}).get('risk29'); r = s.get('risk21'); ceiling = p(s.get('day_ceiling', 10000))
    if k or r:
        state['peak'] = max(state.get('peak', cash), cash)
        target = 2200000 + int(.25 * max(0, state['peak'] - 3000000))
        state['floor'] = max(state.get('floor', target), target)
        out = min(ceiling, cash // 3, int((k['alpha'] if k else 1) * max(0, cash - state['floor'])))
        return max(0, int(out)), round(max(0, int(out)) / ceiling, 6)
    assert not s.get('risk20') and s.get('controller', 'LEGACY_ABSOLUTE') == 'LEGACY_ABSOLUTE'
    scale = 0 if dd >= 400000 else .25 if dd >= 300000 else .5 if dd >= 150000 else 1.
    out = min(p(10000 * scale), ceiling, cash, cash // 3)
    return max(0, int(out)), scale


def wallet(w, s):
    total = peak = vault = dd = 0; carry = False; state = {}; halted = 0; first = None
    for row in w['days']:
        cash = 3000000 + total - vault; budget, scale = allowance(s, cash, peak - total, state)
        if carry: budget = 0
        assert p(row['budget']) == budget and row['scale'] == scale, (row['day'], row['budget'], budget)
        d = row['result']; assert d['bank']['opening'] == cash and row['carry_block'] == carry
        if 'floor29' in row: assert p(row['floor29']) == state['floor']
        dd = max(dd, peak - total - min(0, p(d['marked_worst']))); total += p(d['net']); peak = max(peak, total)
        vault = max(vault, math.floor(max(0, total) * s['sweep']))
        assert p(row['P']) == total and p(row['W']) == vault
        carry = carry or d['unresolved'] > 0
        if budget == 0: halted += 1; first = first or row['day']
    assert (total, vault, 3000000 + total - vault, dd, halted, first) == (p(w['P']), p(w['swept']), p(w['wallet']), p(w['liq_dd']), w['halted'], w['first_halt'])
    return len(w['days'])


# ------------------------------------------------------------------ separately coded rule rechecks
def noise(series, t, i):
    """RMS of the 20 one-minute changes over the 21 contiguous bars ending at i-1 (the archived definition)."""
    if i < 21: return None
    v = np.asarray(series[i - 21:i], dtype=float)
    if not np.isfinite(v).all() or (np.diff(t.minute[i - 21:i]) != 1).any(): return None
    r = float(np.sqrt(np.mean(np.diff(v) ** 2))); return r if r > 0 else None


def sigma(t, i): return noise(t.close, t, i)


def direction(t, i):
    if i < 10: return None
    a = t.close[i] - t.close[i - 10]; b = t.f[i, 3] - t.f[i - 10, 3]
    return int(np.sign(a)) if np.isfinite([a, b]).all() and a * b > 0 else None


def cusum(t, h):
    """Independent joint index/futures CUSUM (k = 0.25, start 13:00, 5-minute refractory), as verify27 codes it."""
    X = t.close; Fu = t.f[:, 3]; out = {}; xp = xm = fp = fm = 0.; block = -1e9
    sx = np.array([noise(X, t, i) or np.nan for i in range(t.n)]); sf = np.array([noise(Fu, t, i) or np.nan for i in range(t.n)])
    for k in range(1, t.n):
        m = t.minute[k]
        if m < 780: continue
        if m >= 900: break
        a = [X[k], X[k - 1], Fu[k], Fu[k - 1], sx[k], sf[k]]
        if not np.isfinite(a).all() or t.minute[k] - t.minute[k - 1] != 1: xp = xm = fp = fm = 0.; continue
        zx = (a[0] - a[1]) / a[4]; zf = (a[2] - a[3]) / a[5]
        xp = max(0, xp + zx - .25); xm = max(0, xm - zx - .25); fp = max(0, fp + zf - .25); fm = max(0, fm - zf - .25)
        if m < block: continue
        up = min(xp, fp) >= h; dn = min(xm, fm) >= h
        if up and dn: continue
        if up or dn:
            if k < t.n - 1: out[k] = 1 if up else -1
            xp = xm = fp = fm = 0.; block = m + 5
    return out


def ols(t, i, j):
    if i < 11: return None
    dp = np.diff(t.q[i - 10:i + 1, j, 3]); dx = np.diff(t.close[i - 10:i + 1]); ok = np.isfinite(dp) & np.isfinite(dx)
    if ok.sum() < 8 or float(dx[ok] @ dx[ok]) <= 0: return None
    beta = float(dx[ok] @ dp[ok] / (dx[ok] @ dx[ok])); return beta, dp[ok] - beta * dx[ok], dp[ok]


def bid(t, i, j):
    v = t.q[i, j, 3]; return L4.bid_of(float(v)) if np.isfinite(v) and v > 0 else None


def rules(t, d, c, s, cache):
    sp = L4.spec_of(t); r = s.get('r29') or {}; n = 0; ev = d['bank']['events']
    sells = defaultdict(list); buys = defaultdict(list)
    for e in ev: (sells if e['side'] == 'SELL' else buys)[e['pid']].append(e)
    trace = d['trace']; intent = {}
    for e in trace:
        if e['event'] == 'BUY_INTENT' and not e.get('add'): intent.setdefault(e['gid'], e)
    for g in d['groups']:
        a = g['positions'][0]; j = a['j']; i0 = a['decision_i']
        limited = s.get('limit26') and (s['limit26']['scope'] == 'ALL' or g.get('stream22') == 'N')
        if limited:
            assert a['entry'] <= L4.E.down(L4.ask_of(float(t.q[i0, j, 3])) * 1.01) + 1e-8, (c.id, t.day, 'limit'); n += 1
        if g.get('retained29'):
            y = r['retain29']; z = g['retained29']; assert 0 < z['at'] - z['sig'] <= y['ttl']
            if y['drift']:
                sg = sigma(t, z['sig']); assert sg is not None and g['d'] * (t.close[z['at']] - t.close[z['sig']]) >= -y['k'] * sg - 1e-9
                assert direction(t, z['at']) == g['d']
            n += 1
        if g.get('role29') == 'SCOUT':
            y = r['scout29']; h2 = cache.setdefault(('h2', t.day), cusum(t, 2)); h3 = cache.setdefault(('h3', t.day), cusum(t, 3))
            assert h2.get(i0) == g['d'] and i0 not in h3, (c.id, t.day, 'scout is not an h2-only event')
            assert a['reserve'] <= y['cap'] + 1e-6 and (not y['one_lot'] or a['lots'] == 1)
            pr = g['scout29']['promoted']
            if pr is not None: assert y['promotion'] != 'NONE' and h3.get(pr) == g['d'], (c.id, t.day, 'promotion')
            out = [e for z in g['positions'] for e in sells[z['pid']]]
            if out and out[0]['reason'] == 'SCOUT_LEASE29':
                assert pr is None and t.minute[out[0]['decision_i']] - g['entry_minute'] >= y['lease']
            if y.get('oi') and y['oi'].get('reading'):
                import oi29
                v = oi29.reading(t, intent[g['id']]['i'], j, y['oi']['reading']); side = g['d'] * v['S']
                assert side > v['q'] if y['oi']['action'] == 'REQUIRE_AGREEMENT' else side >= -v['q']
            n += 1
        if g.get('role29') == 'STRICT' and r.get('scout29'):
            h3 = cache.setdefault(('h3', t.day), cusum(t, 3)); assert h3.get(i0) == g['d'], (c.id, t.day, 'strict is not h3'); n += 1
        extra = g['positions'][1:]
        if r.get('add29'):
            y = r['add29']; adds = [z for z in extra if z.get('origin') == 'ADD25']; assert len(adds) <= 1
            for z in adds:
                dK = (float(t.strikes[z['j']]) - float(t.strikes[j])) * g['d']
                assert dK == {'SAME': 0, 'ONE_NEARER_ATM': -sp.step, 'ONE_FURTHER_OTM': sp.step}[y['strike']] and z['lots'] == 1
                assert z['reserve'] <= y['cap'] + 1e-6
                k = z['decision_i']
                if y['cushion'] is not None and not any(e['i'] <= k for e in sells[a['pid']]):
                    b0 = bid(t, k, j); bz = bid(t, k, z['j']); ask = L4.ask_of(float(t.q[k, z['j'], 3]))
                    pre = (b0 - a['entry']) * a['lots'] * sp.lot - L4.fee(sp, a['entry'], a['lots'] * sp.lot, True) - L4.fee(sp, b0, a['lots'] * sp.lot, False)
                    post = pre + (bz - ask) * sp.lot - L4.fee(sp, ask, sp.lot, True) - L4.fee(sp, bz, sp.lot, False)
                    assert post >= y['cushion'] * pre - .02, (c.id, t.day, 'cushion')
                n += 1
        if r.get('bank29'):
            x = r['bank29']
            for e in sells[a['pid']]:
                if e['reason'] not in ('BANK29', 'BANK_ALL29'): continue
                k = e['decision_i']; bs = [bid(t, i, j) for i in range(a['entry_i'], k + 1)]
                arm = next(i for i, b in zip(range(a['entry_i'], k + 1), bs) if b is not None and b >= 2 * a['entry'])
                if x['mode'] == 'TIME': assert k - arm >= x['W'] + 1
                else:
                    for kk in (k, k - 1): assert g['d'] * (t.close[kk] - t.close[kk - x['W']]) <= 0 and kk > arm, (c.id, t.day, 'bank reading')
                n += 1
        if r.get('hold29'):
            x = r['hold29']
            for e in sells[a['pid']]:
                if e['reason'] == 'HOLD_VALUE29':
                    for kk in (e['decision_i'], e['decision_i'] - 1):
                        z = ols(t, kk, j); assert z is not None
                        beta, res, _ = z; b0 = bid(t, kk, j); pred = x['H'] * (beta * (t.close[kk] - t.close[kk - 3]) / 3 + min(0., float(np.median(res))))
                        qq = a['lots'] * sp.lot; lb = (pred - x['u'] * float(np.std(res, ddof=1)) * math.sqrt(x['H'])) * qq - (L4.fee(sp, max(0., b0 + pred), qq, False) - L4.fee(sp, b0, qq, False))
                        if x['mode'] == 'DOUBLE':
                            ask = L4.ask_of(float(t.q[kk, j, 3])); lb -= (ask - b0) * qq + L4.fee(sp, ask, qq, True) + L4.fee(sp, b0, qq, False)
                        assert lb < 1e-6, (c.id, t.day, 'hold bound')
                    n += 1
                if e['reason'] == 'HOLD_FIXED29': n += 1
        if r.get('sat29'):
            y = r['sat29']
            for z in extra:
                if z.get('origin') != 'SAT29': continue
                hs = [e for e in sells[a['pid']] if e['reason'] == 'DOUBLE_HALF27']; assert hs and hs[0]['i'] < z['entry_i']
                bb = buys[a['pid']]; lots = sum(e['lots'] for e in bb); sold = sum(e['lots'] for e in hs)
                banked = sum(e['premium'] - e['fees'] for e in hs) - sum(e['premium'] + e['fees'] for e in bb) * sold // lots
                assert banked > 0 and p(z['reserve']) <= min(banked // 4, p(y['cap'])) + 1 and z['lots'] == 1
                steps = (float(t.strikes[z['j']]) - float(t.strikes[j])) * g['d'] / sp.step
                assert (steps == 0) if y['contract'] == 'CORE' else (1 <= steps <= 4)
                n += 1
        if (r.get('gate29') or {}).get('kind') == 'PLANNED_SIZE' and g['id'] in intent:
            k = intent[g['id']]['i']; lots = intent[g['id']]['lots']; z = ols(t, k, j)
            assert z is not None; beta, res, _ = z; assert g['d'] * beta > 0
            u = 2 * max(0, beta * (t.close[k] - t.close[k - 3]) / 3 + min(0, float(np.median(res))))
            ask = L4.ask_of(float(t.q[k, j, 3])); b0 = bid(t, k, j); qq = lots * sp.lot
            assert u * qq >= r['gate29']['h'] * ((ask - b0) * qq + L4.fee(sp, ask, qq, True) + L4.fee(sp, b0, qq, False)) - 1e-6, (c.id, t.day, 'planned gate')
            n += 1
    if r.get('presend29') and r['presend29'].get('random') is None:
        y = r['presend29']; dec = {e['gid']: e['i'] for e in trace if e['event'] == 'BUY_INTENT' and not e.get('add')}
        for e in trace:
            if e['event'] == 'BUY_CANCEL_THESIS29':
                k0 = dec[e['gid']]; k = e['i'] - 1; sg = sigma(t, k0)
                # the cancelled order's direction, recovered independently: L's decision bar is an h3 trend event
                h3 = cache.setdefault(('h3', t.day), cusum(t, 3)); dd = h3.get(k0)
                if dd is None or sg is None: continue
                assert dd * (t.close[k] - t.close[k0]) < -y['k'] * sg + 1e-9 or dd * (t.f[k, 3] - t.f[k0, 3]) < 0, (c.id, t.day, 'cancel without violation')
                n += 1
    if r.get('conc29'):
        sp_ = spans(t, d)
        for i in range(t.n):
            live = [z for z in sp_ if z[0] <= i < z[1]]
            assert len(live) <= r['conc29']['total'] and max(Counter(z[2] for z in live).values(), default=0) <= r['conc29']['per_stream']
        n += 1
    return n


def records(r):
    for sc, ds in r['days'].items():
        for d in ds: yield 'days|' + sc, d
    for k in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1'):
        for d in r[k]: yield k, d
    for k, ds in r.get('delay29', {}).items():
        for d in ds: yield 'delay29|' + k, d
    for sc, w in list(r['wallet'].items()) + list(r.get('wallet29', {}).items()):
        for row in w['days']: yield 'wallet|' + sc, row['result']


def verify():
    Q.verify_freeze(); ix = Q.read(Q.HERE / 'ledger-index29.json'); books = Q.load()
    ts = {(t.und, t.day): t for u in ('NIFTY', 'SENSEX') for t in books[u]}; tot = Counter(); cache = {}
    for key, item in ix.items():
        f = Q.CACHE / item['file']; assert Q.sha(f) == item['sha256'], key
        rec = Q.read(f); c = Q.REG[key.split('|')[0]]; s = F.settings(c)
        for arm, d in records(rec):
            t = ts[d['und'], d['day']]
            tot['fee_events'] += finance(t, d); _, m = VF.finance(t, d); tot['marks'] += m
            tot['depth_cells'] += depth(t, d); tot['days'] += 1
            tot['rule_checks'] += rules(t, d, c, s, cache)
        for w in list(rec['wallet'].values()) + list(rec.get('wallet29', {}).values()): tot['wallet_days'] += wallet(w, s); tot['wallet_paths'] += 1
        tot['files'] += 1
        if tot['files'] % 25 == 0: print('verified', tot['files'], flush=True)
    fresh = []
    sample = [c for c in Q.REG.values() if c.kind == 'CELL']
    sample = [next(c for c in sample if c.family == n) for n in range(299, 314)] + [[c for c in sample if c.family == n][-1] for n in range(299, 314)] + \
             [Q.REG[k] for k in ('REF29:L', 'REF29:V2', 'EN300:0001:TWO_ACTIVE', 'EN305:0001:DOUBLE_CHARGE', 'EN307:0001:RANDOM_VETO')]
    for c in sample:
        k = Q.keyname(c.id, 'NIFTY'); r = Q.read(Q.CACHE / ix[k]['file'])
        d = next((d for d in r['days']['adverse'] if d['groups']), r['days']['adverse'][0])
        subprocess.run([sys.executable, '-B', __file__, 'one', c.id, d['day']], check=True, capture_output=True, text=True)
        fresh.append(dict(config=c.id, day=d['day'], exact=True))
    Q.atomic(Q.HERE / 'verification29.json', dict(status='PASS', **tot, fresh_process=fresh,
             scope='Integer money/inventory per event, round-24 mark rebuild, per-bar depth, separate wallet controller, separately coded '
                   'family rules (independent CUSUM, sigma, direction, OLS) and fresh-process reruns. EN307 reuses the frozen EN87 reading.'))
    print('VERIFY29 PASS', dict(tot))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'one':
        cid, date = sys.argv[2:]; t = next(t for t in Q.load()['NIFTY'] if t.day == date)
        r = Q.read(Q.CACHE / Q.read(Q.HERE / 'ledger-index29.json')[Q.keyname(cid, 'NIFTY')]['file'])
        old = next(d for d in r['days']['adverse'] if d['day'] == date)
        c = Q.REG[cid]; assert Q.clean(Q.day(t, c, budget=Q.budget0(F.settings(c)))) == Q.clean(old); print('fresh PASS')
    else: verify()

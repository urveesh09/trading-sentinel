"""EN261 executable-quote replay on 2026-11-17 (the only native expiry with recorded depth).

Clock: native index i is raw second c = 33300 + i; its decision time is c + 2 (round 24's ready time); an order
due at index i' arrives at c' = 33300 + i'.
  decision book  latest packet received <= decision time, received within 2 s of it, exchange age <= 2 s
  fill book      first packet received in [arrival, arrival + 2 s] with exchange age <= 2 s
Walks take five levels in whole lots, only levels inside the order's limit for buys. Liquidity taken from a
packet is debited (per packet / side) so the same displayed quantity is never consumed twice.
Price model: ordinary = walk VWAP; adverse = +/- 0.05 per share; catastrophe = +/- max(0.05, 1%).
This is a bounded marketable-order model: no queue position, no passive fills, no impact replenishment claim."""
import numpy as np
import round25 as V
import hooks25 as H
L4 = V.L4
DAY = '2026-11-17'
_CACHE = {}


def load(t):
    """Token arrays for the day's selected option series, keyed by native column j."""
    if 'cols' in _CACHE: return _CACHE
    import depth24b as DB
    T = DB.T; ins = T.instruments(DAY)
    mapping = {(float(r['strike']), 1 if r['type'] == 'CE' else -1): r for r in ins
               if r['underlying'] == 'NIFTY' and r['expiry'] == DAY and r['type'] in ('CE', 'PE')}
    cols = {}
    with np.load(DB.cache_path(), allow_pickle=False) as z:
        for j, (K, k) in enumerate(zip(t.strikes, t.kinds)):
            r = mapping.get((float(K), int(k)))
            if r is None: continue
            tok = str(r['token'])
            if tok + '_recv' not in z: continue
            recv = T.ist_seconds(z[tok + '_recv']); exch = ((z[tok + '_exch'].astype(np.int64) + 19800) % 86400).astype(float)
            cols[j] = dict(token=int(r['token']), recv=recv, exch=exch, bp=z[tok + '_bp'], bq=z[tok + '_bq'],
                           ap=z[tok + '_ap'], aq=z[tok + '_aq'], lot=int(r['lot_size']))
    _CACHE.update(cols=cols, debit={}, limits={}, cache_sha=V.sha(DB.cache_path()))
    return _CACHE


def walk(px, qty, lots, lot, limit=float('inf'), taken=0):
    """Whole-lot walk of five levels; `taken` shares of this packet/side were already consumed."""
    levels = []
    for p, q in zip(px, qty):
        if not (np.isfinite(p) and p > 0 and q > 0 and p <= limit + 1e-9): continue
        z = int(q)
        if taken: d = min(taken, z); z -= d; taken -= d
        if z: levels.append((float(p), z))
    n = min(int(lots), sum(q for _, q in levels) // lot); left = n * lot; cost = 0.
    for p, q in levels:
        z = min(left, q); cost += z * p; left -= z
        if not left: break
    return n, (cost / (n * lot) if n else None)


def decision_book(i, j, side):
    c = _CACHE['cols'].get(j)
    if c is None: return None
    W = 33300 + i + 2; k = int(np.searchsorted(c['recv'], W, side='right')) - 1
    while k >= 0 and W - c['recv'][k] <= 2:
        if 0 <= c['recv'][k] - c['exch'][k] <= 2:
            book = (c['ap'][k], c['aq'][k]) if side == 'BUY' else (c['bp'][k], c['bq'][k])
            return dict(k=k, px=book[0], q=book[1], lot=c['lot'], j=j, side=side)
        k -= 1
    return None


def fill_book(i, j, side):
    c = _CACHE['cols'].get(j)
    if c is None: return None
    A = 33300 + i; k = int(np.searchsorted(c['recv'], A, side='left'))
    while k < len(c['recv']) and c['recv'][k] <= A + 2:
        if 0 <= c['recv'][k] - c['exch'][k] <= 2:
            book = (c['ap'][k], c['aq'][k]) if side == 'BUY' else (c['bp'][k], c['bq'][k])
            return dict(k=k, px=book[0], q=book[1], lot=c['lot'], j=j, side=side)
        k += 1
    return None


def book_walk(book, lots, limit=float('inf')):
    return walk(book['px'], book['q'], lots, book['lot'], limit, _CACHE['debit'].get((book['j'], book['k'], book['side']), 0))


def owned(st, j):
    return sum(p['open'] for g in st['groups'] if g['closed_i'] is None for p in g['positions'] if p['j'] == j and p['open'])


def make_bid(st_ref):
    """Decision bid = VWAP of the bid walk for the currently owned whole lots (one lot when nothing is owned)."""
    def bid(t, i, j):
        b = decision_book(i, j, 'SELL')
        if b is None: return None
        n = max(1, owned(st_ref['st'], j)) if st_ref.get('st') else 1
        m, px = book_walk(b, n)
        if not m:
            m, px = book_walk(b, 1)
        return float(px) if m and px > 0 else None
    return bid


def make_execute(original):
    def execute(t, i, j, side, scenario, want, used, participation=.2, ticks=0):
        b = fill_book(i, j, side)
        if b is None: return 0, None
        limit = _CACHE['limits'].get(j, float('inf')) if side == 'BUY' else float('inf')
        n, px = book_walk(b, want, limit)
        if not n: return 0, None
        key = (j, b['k'], side); _CACHE['debit'][key] = _CACHE['debit'].get(key, 0) + n * b['lot']
        slip = 0. if scenario == 'ordinary' else .05 if scenario == 'adverse' else max(.05, .01 * px)
        px = L4.E.up(px + slip) if side == 'BUY' else L4.E.down(px - slip)
        return (n, px) if px > 0 else (0, None)
    return execute


def coverage(t, rec_day, threshold=.90):
    """Held-window quote coverage of one day's record: share of held seconds with a decision book."""
    out = []
    for g in rec_day['groups']:
        for p in g['positions']:
            j = p['j']; a = p['entry_i']; b = g['closed_i'] if g['closed_i'] is not None else t.n - 1
            n = max(1, b - a + 1); ok = sum(decision_book(i, j, 'SELL') is not None for i in range(a, b + 1))
            out.append(dict(gid=g['id'], j=int(j), seconds=n, covered=ok, share=round(ok / n, 4), full=ok / n >= threshold))
    return out

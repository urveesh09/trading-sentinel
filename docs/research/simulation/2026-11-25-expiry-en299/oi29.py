"""EN307 option-OI readings. The basket, aggregation and per-day causal threshold are EN87's own (round 8,
signals8/data8), computed once on EN87's own books (the same 197 NIFTY tapes) and frozen in _local/en87-29.json.
OWN_STRIKE_EXCLUDED drops the ATM+-2 pair whose strike equals the scout's contract. SENSEX has no OI: NOT_APPLICABLE.
UNKNOWN (no threshold yet, fewer than three valid pairs, missing OI) admits no scout."""
import hashlib, json, sys
import numpy as np
import round29 as V
R86 = V.HERE.parent / '2026-11-18-expiry-en86'
FROZEN = V.HERE / '_local/en87-29.json'
_T = {}


def modules():
    if str(R86) not in sys.path: sys.path.insert(0, str(R86))
    import data8, signals8, prep7
    return data8, signals8, prep7


def build():
    """Run EN87's unchanged prepare() on its own books; keep each day's threshold and a hash of its S series."""
    data8, signals8, _ = modules()
    B, bindings = data8.historical_books(); out = {}
    signals8.prepare(B['NIFTY'])
    for t in B['NIFTY']:
        S = np.asarray(t.frame8['components'][:, 0], dtype=float)
        out[t.day] = dict(threshold=None if not np.isfinite(t.threshold8) else float(t.threshold8),
                          S_sha256=hashlib.sha256(np.nan_to_num(S, nan=-9e9).round(12).tobytes()).hexdigest())
    V.atomic(FROZEN, dict(source='signals8.prepare on data8.historical_books NIFTY', bindings=bindings, days=out))
    return out


def frozen():
    if not _T: _T.update(V.read(FROZEN)['days'])
    return _T


def attach(t):
    if getattr(t, 'oi8', None) is None:
        data8, _, prep7 = modules()
        p = prep7.SEALED[t.day[:4]]
        data8.attach(t, data8.Source(p, True, 'SEALED_' + t.day[:4]))
    return t


def series(t):
    data8, _, _ = modules(); attach(t)
    return np.asarray([data8.components(t, i)[0] for i in range(t.n)], dtype=float)


def reading(t, i, j, mode):
    if t.und != 'NIFTY': return None
    z = frozen().get(t.day)
    if not z or z['threshold'] is None: return None
    data8, _, _ = modules(); attach(t)
    pairs = data8.basket(t, i)
    if mode == 'OWN_STRIKE_EXCLUDED':
        K = float(t.strikes[j]); pairs = [(c, p) for c, p in pairs if float(t.strikes[c]) != K]
    S = data8.components(t, i, pairs)[0]
    if not np.isfinite(S): return None
    return dict(S=float(S), q=z['threshold'])

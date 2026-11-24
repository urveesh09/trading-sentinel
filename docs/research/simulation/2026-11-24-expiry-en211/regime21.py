"""EN225 2026 regime census (descriptive market statistics; definitions frozen with the source, run after scoring).

Question: are 2026 expiry afternoons trendier or bigger than 2023-2025, as the owner expects?
Per index and calendar year, on the same minute book the strategies use (index closes, 13:00-15:14):
  move_pct        |close 15:14 - close 13:00| / close 13:00, median
  range_pct       (max - min of closes 13:00-15:14) / close 13:00, median
  efficiency      |net move| / sum of absolute one-minute changes, median (1 = straight line, 0 = chop)
  big_move_share  share of sessions with move_pct >= 0.5%
  signals         parent (LEASE) decision bars per session
  hit12           share of parent signals whose index moved in the signal direction over the next 12 minutes
  move12_noise    mean signed 12-minute move after a signal, in units of the 20-change RMS noise at the signal
These are market facts, not strategy results; strategy money by year comes from the frozen score (report21).
"""
import numpy as np
import round21 as V

START, END = 780, 914


def session(t):
    m = t.minute; k0 = int(np.searchsorted(m, START)); k1 = int(np.searchsorted(m, END))
    if k0 >= t.n or k1 >= t.n or m[k0] != START or m[k1] != END: return None
    c = np.asarray(t.close[k0:k1 + 1], float); c = c[np.isfinite(c)]
    if len(c) < 60: return None
    path = float(np.abs(np.diff(c)).sum()); net = float(c[-1] - c[0])
    return dict(move=abs(net) / c[0], range=(c.max() - c.min()) / c[0], eff=abs(net) / path if path else 0.)


def signals(t):
    out = []
    for i, p in V.P18.D.plans(t, 'LEASE').items():
        k = int(np.searchsorted(t.minute, float(t.minute[i]) + 12))
        if k >= t.n or t.minute[k] != t.minute[i] + 12 or not np.isfinite([t.close[i], t.close[k]]).all(): continue
        a = V.P18.D.at(t, i, 20); nz = float(np.sqrt(np.mean(np.diff(t.close[a:i + 1]) ** 2))) if a is not None and np.isfinite(t.close[a:i + 1]).all() else None
        mv = p['d'] * (t.close[k] - t.close[i]); out.append(dict(hit=mv > 0, noise=mv / nz if nz else None))
    return out


def census(books):
    out = {}
    for u in ('NIFTY', 'SENSEX'):
        years = sorted({t.day[:4] for t in books[u]})
        for y in years:
            ts = [t for t in books[u] if t.day[:4] == y]; ss = [s for s in map(session, ts) if s]; sg = [z for t in ts for z in signals(t)]
            med = lambda k: round(float(np.median([s[k] for s in ss])), 5) if ss else None
            nz = [z['noise'] for z in sg if z['noise'] is not None]
            out[u + '|' + y] = dict(sessions=len(ts), measured=len(ss), move_pct=med('move'), range_pct=med('range'), efficiency=med('eff'),
                                    big_move_share=round(sum(s['move'] >= .005 for s in ss) / len(ss), 4) if ss else None,
                                    signals=len(sg), signals_per_session=round(len(sg) / len(ts), 4),
                                    hit12=round(sum(z['hit'] for z in sg) / len(sg), 4) if sg else None,
                                    move12_noise=round(float(np.mean(nz)), 4) if nz else None)
    return out


def main():
    import run21 as Q
    books, _ = Q.load(); res = census(books)
    V.atomic(V.HERE / 'regime21.json', dict(status='DESCRIPTIVE', census=res, note=__doc__.strip().splitlines()[0]))
    for k, v in res.items(): print(k, v, flush=True)


if __name__ == '__main__':
    main()

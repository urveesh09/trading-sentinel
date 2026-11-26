"""Assemble one dated action dataset per index: labels + causal enrichment (no outcome-derived
field is added here). Enrichment: the empirical response beta used by EN367 stage 2 and the
original EC2 recent-velocity net forecast (forecast move x lot - one-lot round-trip cost)."""
import gzip, json, pickle
import round36 as R
import actions36 as A
import labels36 as L

P = R.P
CACHE = R.HERE / '_local/dataset36'


def enrich(und):
    c, s = L.base_settings(); out = {}
    for t in R.minute_books()[und]:
        with P.scope(t, s, c):
            with gzip.open(L.path(und, t.day), 'rt', encoding='utf-8') as f: rows = json.load(f)['rows']
            for r in rows:
                i, j = r['i'], r['j']; q = R.EC.prices(t, i, j)
                ec = {}
                for H in (2, 4, 8):
                    p = R.EC.forecast(t, i, j, 10, 'MIN_NEGATIVE', H)
                    ec[str(H)] = None if p is None or q is None else float(p * q['lot'] - q['cost'])
                out[f"{t.day}|{i}|{r['d']}|{j}"] = dict(beta=A.beta(t, i, j), ecpred=ec)
    return out


def get(und):
    p = CACHE / f'{und}.pkl'
    if p.exists():
        with open(p, 'rb') as f: return pickle.load(f)
    rows = L.load(und); ex = enrich(und)
    for r in rows: r.update(ex[f"{r['day']}|{r['i']}|{r['d']}|{r['j']}"])
    dates = sorted({t.day for t in R.minute_books()[und]})
    z = dict(rows=rows, dates=dates, label_files={d: R.sha(L.path(und, d)) for d in dates})
    CACHE.mkdir(parents=True, exist_ok=True)
    with open(p, 'wb') as f: pickle.dump(z, f)
    return z

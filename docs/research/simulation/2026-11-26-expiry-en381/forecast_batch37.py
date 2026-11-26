"""Parallel runner of the frozen estimators, retaining any complete serial predictions."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import math
import sys

import numpy as np

import forecast37 as F
import label37 as Label
from replay37 import HERE, R

DEST = HERE / '_local/action-forecasts-batch'
PRIOR = HERE / '_local/action-forecasts'
CASES = {c.id: c for c in F.cases()}


@lru_cache(maxsize=2)
def data(u):
    ix = R.read(HERE / 'action-label-index.json')
    out = {}
    for key, item in sorted(ix.items()):
        other, day = key.split('|')
        if u == other:
            p = Label.CACHE / item['file']
            assert R.sha(p) == item['sha256']
            out[day] = R.read(p)['actions']
    return out


def from_predictions(out):
    stats = {}
    for arm, results in out.items():
        rows = [r for d in results.values() for r in d['rows']]
        ranked = [r for d in results.values() for r in sorted(d['rows'], key=lambda r: (-r['expected'], r['i'], r['side'], r['j']))[:math.ceil(.2 * len(d['rows']))]]
        stats[arm] = dict(fit_days=len(results), actions=len(rows),
                          top_actions=len(ranked), top_net=round(sum(r['net'] for r in ranked), 2) if ranked else None,
                          conditional_rmse=float(np.sqrt(np.mean([(r['net'] - r['expected']) ** 2 for r in rows]))) if rows else None,
                          fit_status=dict(Counter(d['status'] for d in results.values())))
    first, second = out['ordinary'], out['adverse']
    accepted = []
    for d in sorted(first.keys() & second.keys()):
        later = {(a['i'], a['side'], a['j']): a for a in second[d]['rows']}
        for row in first[d]['rows']:
            key = row['i'], row['side'], row['j']
            if key in later and min(row['conservative'], later[key]['conservative']) > 0:
                accepted.append(dict(day=d, key=key, ordinary_net=row['net'], adverse_net=later[key]['net']))
    return dict(stats=stats, proposals=dict(days=len({r['day'] for r in accepted}), actions=len(accepted), rows=accepted),
                scope='Selected rows are standalone action labels without funded-book slot interactions.')


def task(job):
    u, cid = job
    file = f'{u}-{cid.replace(":", "-")}.json.gz'
    path = DEST / file
    prior = PRIOR / file
    if prior.is_file():
        # The serial writer is atomic. The entry is complete if present, and
        # its feature/label inputs are the same already committed v2 freeze.
        predictions = R.read(prior)
        for arm, days in predictions.items():
            for day, z in days.items():
                assert max(z['fit'] + z['calibration']) < day
        summary = from_predictions(predictions)
        path.write_bytes(prior.read_bytes())
    else:
        summary, predictions = F.score_case(CASES[cid], data(u))
        R.atomic(path, R.clean(predictions))
    return f'{u}|{cid}', dict(summary, file=file, sha256=R.sha(path), reused_serial=prior.is_file())


def score(workers):
    Label.verify_freeze()
    z = R.read(F.FREEZE)
    assert z['model_source'] == R.sha(HERE / 'forecast37.py')
    assert z['label_freeze'] == R.sha(Label.FREEZE)
    assert not R.git('status', '--porcelain', '--', str(HERE / 'forecast_batch37.py'))
    assert not (HERE / 'forecast-results.json').exists()
    DEST.mkdir(exist_ok=False)
    jobs = [(u, cid) for u in ('NIFTY', 'SENSEX') for cid in CASES]
    result = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for key, row in ex.map(task, jobs, chunksize=1):
            result[key] = row
            print('Forecast', key, flush=True)
    R.atomic(HERE / 'forecast-results.json', R.clean(dict(index=result, labels=R.sha(HERE / 'action-label-index.json'),
             local='action-forecasts-batch', frozen_model_sha=z['model_source'])))


if __name__ == '__main__':
    score(int(sys.argv[1]))

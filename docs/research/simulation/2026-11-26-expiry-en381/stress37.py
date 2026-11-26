"""Separately registered double-spread arm for the committed first source slice."""
from concurrent.futures import ProcessPoolExecutor
import hashlib
import sys
from unittest.mock import patch

import replay37 as L
import run37 as Run
import verify37 as Verify
from replay37 import HERE, R

DEST = HERE / '_local/double-spread'
ARM = 'doubled_synthetic_spread'


def worker(key):
    u, cid = key.split('|', 1)
    c = Run.BY_ID[cid]
    with patch.dict(L.SCENARIOS, {ARM: ('adverse', {'spread': 2})}):
        days = [L.ledger(t, c, L.replay(t, c, ARM)) for t in Run.books()[u]]
    counts = 0
    for t, day in zip(Run.books()[u], days, strict=True):
        for order in day['orders']:
            raw = t.q[order['i'], order['j'], 0]
            sp = R.L4.spec_of(t)
            buy = order['side'] == 'BUY'
            base_slip = 2 * R.L4.E.half(raw) + max(.05, raw * .01)
            extra = 2 * R.L4.E.half(raw)
            price = R.L4.E.up(R.L4.E.up(raw + base_slip) + extra) if buy else R.L4.E.down(R.L4.E.down(raw - base_slip) - extra)
            assert order['price'] == price and order['fees'] == Verify.fee(sp, price, order['lots'], buy)
            counts += 1
        assert sum((1 if e['side'] == 'SELL' else -1) * e['premium'] - e['fees'] for e in day['orders']) == day['cash'] - day['opening']
    path = DEST / (hashlib.sha256(key.encode()).hexdigest()[:24] + '.json.gz')
    R.atomic(path, R.clean(days))
    return key, dict(file=path.name, sha256=R.sha(path), summary=Verify.series(days), reconciled_orders=counts)


def score(workers):
    Run.verify_freeze()
    assert not R.git('status', '--porcelain', '--', str(HERE / 'stress37.py'))
    assert Run.evidence() == R.read(HERE / 'phase0.json')['coverage']
    frozen = R.read(HERE / 'ledger-index.json')
    DEST.mkdir(exist_ok=False)
    keys = [k for k, v in frozen.items() if 'reuse' not in v]
    out = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for k, v in ex.map(worker, keys, chunksize=2):
            out[k] = v
    out.update({k: v for k, v in frozen.items() if 'reuse' in v})
    R.atomic(HERE / 'double-spread-results.json', R.clean(out))


if __name__ == '__main__':
    score(int(sys.argv[1]))

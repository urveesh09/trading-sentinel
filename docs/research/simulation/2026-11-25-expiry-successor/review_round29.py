"""Read-only targeted review; never scores a new family or rewrites old receipts."""
from pathlib import Path
from collections import defaultdict
import gzip
import hashlib
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
R29 = HERE.parent / '2026-11-25-expiry-en299'
sys.dont_write_bytecode = True
sys.path.insert(0, str(R29))
import run29 as Q


def read(p):
    if str(p).endswith('.gz'):
        with gzip.open(p, 'rt', encoding='utf-8') as f:
            return json.load(f)
    return json.loads(Path(p).read_text(encoding='utf-8'))


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    Q.verify_freeze()
    ix = read(R29 / 'ledger-index29.json')
    for key, item in ix.items():
        assert digest(Q.CACHE / item['file']) == item['sha256'], key
    evaluation = read(R29 / 'evaluation29.json')
    er = {(r['config'], r['cohort']): r for r in evaluation['rows']}
    samples = [('REF29:L', 'NIFTY'), ('EN313:0008', 'NIFTY'), ('EN302:0006', 'NIFTY'),
               ('EN304:0004', 'NIFTY'), ('EN305:0001', 'NIFTY'), ('EN299:0005', 'NIFTY'),
               ('REF29:LV2_5000', 'NIFTY'), ('REF29:L', 'SENSEX'), ('REF29:G1250', 'SENSEX')]
    stats = defaultdict(int)
    rows = []
    for cid, und in samples:
        rec = read(Q.CACHE / ix[Q.keyname(cid, und)]['file'])
        ref = er[cid, und]
        result = dict(config=cid, cohort=und, independent={}, continuous={})
        for sc, ds in rec['days'].items():
            net = round(sum(d['net'] for d in ds), 2)
            y26 = round(sum(d['net'] for d in ds if d['day'].startswith('2026-')), 2)
            assert net == ref['independent'][sc]['net']
            assert y26 == ref['independent'][sc]['y2026']
            result['independent'][sc] = dict(net=net, y2026=y26, funded_days=sum(bool(d['groups']) for d in ds))
        wallets = dict(rec['wallet'], **rec.get('wallet29', {}))
        for sc, w in wallets.items():
            total = 0
            vault = 0
            for d in w['days']:
                assert d['result']['bank']['opening'] == 3000000 + total - vault
                total += round(d['result']['net'] * 100)
                vault = max(vault, int(max(0, total) * .5))
                assert round(d['P'] * 100) == total and round(d['W'] * 100) == vault
            assert total == round(w['P'] * 100)
            assert round(w['wallet'] * 100) == 3000000 + total - vault
            last25 = next((d['P'] for d in reversed(w['days']) if d['day'] < '2026'), 0)
            y26 = round(w['P'] - last25, 2)
            assert y26 == ref['continuous'][sc]['y2026']
            result['continuous'][sc] = dict(net=w['P'], y2026=y26, first_halt=w['first_halt'],
                                           zero_budget_2026=sum(d['budget'] == 0 and d['day'].startswith('2026-') for d in w['days']))
        # Rebuild event cash/inventory independently of the engine and report helpers.
        daily = [d for ds in rec['days'].values() for d in ds]
        daily += [d['result'] for w in wallets.values() for d in w['days']]
        for d in daily:
            b = d['bank']; cash = b['opening']; inv = defaultdict(int)
            for e in b['events']:
                assert e['lots'] > 0 and isinstance(e['lots'], int)
                premium = round(e['price'] * e['lots'] * {'NIFTY': 65, 'SENSEX': 20}[und] * 100)
                assert premium == e['premium']
                if e['side'] == 'BUY':
                    cash -= premium + e['fees']; inv[e['pid']] += e['lots']
                else:
                    inv[e['pid']] -= e['lots']; cash += premium - e['fees']
                assert inv[e['pid']] >= 0 and cash >= 0 and cash == e['cash']
                assert e['i'] > e['decision_i']
                stats['cash_events'] += 1
            assert cash == b['cash'] and round((cash - b['opening']) / 100, 2) == d['net']
            assert b['max_committed'] <= b['budget']
            stats['daily_records'] += 1
        rows.append(result)
    receipts = {}
    for name in ('parity29.json', 'test29.json', 'verification29.json', 'stress29.json', 'archive29.json'):
        data = read(R29 / name)
        receipts[name] = dict(sha256=digest(R29 / name), status=data.get('status', 'SEE_CONTENT'))
    out = dict(status='PASS', source_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip(),
               frozen_sources='PASS', ledger_hashes=len(ix), selected_ledgers=len(samples), counts=dict(stats), rows=rows, prior_receipts=receipts,
               limits='Targeted independent cash/inventory and wallet-sweep re-summation; fees taken from frozen events, not independently repriced. '
                      'Does not rerun all family predicates, all 345 financial engines, the statistical null or the full application suite. '
                      'The separate fresh mechanics log must be checked for its PASS count; test29 has no failing process exit guarantee.')
    (HERE / 'review29.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('REVIEW PASS', len(ix), 'hashes;', len(rows), 'selected ledgers;', dict(stats))


if __name__ == '__main__':
    main()

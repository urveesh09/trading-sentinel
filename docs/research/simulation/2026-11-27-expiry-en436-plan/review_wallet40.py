"""Independent arithmetic recheck of accepted round-39 book receipts, no engine imports."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name('2026-11-26-expiry-en421')


def read(p):
    data = p.read_bytes()
    return json.loads(gzip.decompress(data) if p.suffix == '.gz' else data)


def effective(parent):
    index = read(OLD / (parent + '-index.json'))
    if parent == 'structural':
        index.update({k: dict(v, archive_set='structural-clock') for k, v in
                      read(OLD / 'structural-clock-index.json').items()})
    index.update({k: dict(v, archive_set='explicit-exits') for k, v in
                  read(OLD / 'explicit-exit-index.json').items() if k in index})
    return index


def main():
    counts = Counter()
    selected = {}
    for parent in ('first', 'structural', 'wallet'):
        index = (read(OLD / 'explicit-exit-wallet-index.json') if parent == 'wallet' else effective(parent))
        for key, receipt in index.items():
            if 'file' not in receipt:
                continue
            folder = receipt.get('archive_set', 'explicit-wallet' if parent == 'wallet' else 'ledgers-v2')
            path = OLD / '_local' / folder / receipt['file']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt['sha256']
            book = read(path)
            for arm, data in book.items():
                net = 0
                for row in data['rows']:
                    cash = row['opening']
                    costs = 0
                    for order in row['orders']:
                        costs += order['fees']
                        cash += (-1 if order['side'] == 'BUY' else 1) * order['premium'] - order['fees']
                        assert cash == order['cash']
                        counts['order_cash_checks'] += 1
                    assert cash == row['cash']
                    assert cash - row['opening'] == row['net']
                    assert costs == row['expenses']
                    net += row['net']
                    counts['day_cash_checks'] += 1
                assert net == data['metrics']['net']
                counts['paths'] += 1
            counts['accepted_books'] += 1
            if key in ('NIFTY|CONTROL_422_EQUAL_CAP|B', 'SENSEX|EN422:0005|ACTIVE') or parent == 'wallet':
                selected[key] = {arm: data['metrics'] for arm, data in book.items()
                                 if arm.startswith('PRIMARY|') or arm == 'INDEPENDENT|initial_delay'}
    expected = read(OLD / 'verification.json')['observations']
    assert counts['accepted_books'] == expected['accepted_books']
    assert counts['paths'] == expected['paths']
    assert counts['day_cash_checks'] == expected['daily_wallet_records']
    assert counts['order_cash_checks'] == expected['execution_prices_and_sizes']
    claims = selected['NIFTY|CONTROL_422_EQUAL_CAP|B']['PRIMARY|ordinary']
    assert (claims['net'], claims['marked_dd'], claims['without_top']['2']) == (9189060, 1975031, 32615)
    claims = selected['SENSEX|EN422:0005|ACTIVE']
    assert [claims['PRIMARY|' + a]['net'] for a in ('ordinary', 'adverse')] == [591491, 463714]
    target = HERE / 'wallet-review40.json'
    assert not target.exists()
    target.write_text(json.dumps(dict(status='PASS', counts=dict(counts), selected=selected,
        scope='Independent order cash/fee totals, daily net and book sums. Existing marks/price generation '
              'and controller mechanics were not independently resimulated in this script.'), indent=2) + '\n', encoding='utf-8', newline='\n')
    print(dict(counts))


if __name__ == '__main__':
    main()

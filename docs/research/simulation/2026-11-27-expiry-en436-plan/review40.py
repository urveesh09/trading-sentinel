"""Read-only audit of delivered round 39. No imports from trading engines."""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
from statistics import median
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name('2026-11-26-expiry-en421')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    delivery = read(OLD / 'delivery.json')
    verification = read(OLD / 'verification.json')
    files = delivery['files']
    for name, digest in files.items():
        assert sha((OLD / name).read_bytes()) == digest, name
    archive = verification['archive']
    archive_path = OLD / archive['file']
    assert sha(archive_path.read_bytes()) == archive['sha256']
    counts = Counter()
    summary = defaultdict(lambda: defaultdict(list))
    source_rows = defaultdict(list)
    first = {'NIFTY': [], 'SENSEX': []}
    with ZipFile(archive_path) as z:
        assert set(z.namelist()) == set(archive['members'])
        for name, digest in archive['members'].items():
            data = z.read(name)
            assert sha(data) == digest, name
            payload = json.loads(gzip.decompress(data))
            counts['archive_members_verified'] += 1
            if name.startswith('forecast-labels/'):
                u = payload['underlying']
                source_rows[u].append((payload['date'], sum(r['source'] for r in payload['actions'])))
                counts['label_files'] += 1
                for row in payload['actions']:
                    key = u + '|' + row['contract']
                    for arm, out in zip(('ordinary', 'adverse'), row['outcomes'].get('EN423:0003', [])):
                        event, dec, buy, sell, net, reserve, bp, sp = out
                        s = summary[key + '|' + arm]
                        s['attempted'].append(1)
                        s['filled'].append(int(buy is not None))
                        if buy is not None:
                            s['net'].append(net)
                            s['reserve'].append(reserve)
                            s[event + '_net'].append(net)
                            s[event + '_dates'].append(payload['date'])
            elif name.startswith('forecasts/'):
                for fit in payload['earlier_date_fits']:
                    assert max(fit['fit']) < min(fit['calibration'])
                    assert max(fit['calibration']) < min(fit['evaluation'])
                    counts['chronological_fit_vintages'] += 1
    stats = {}
    for key, s in summary.items():
        out = dict(attempted=len(s['attempted']), filled=sum(s['filled']),
                   median_reserve_rupees=median(s['reserve']) / 100 if s['reserve'] else None)
        for reason in ('TARGET', 'LOSS', 'TIME', 'UNRESOLVED'):
            a = s[reason + '_net']
            out[reason] = dict(actions=len(a), dates=len(set(s[reason + '_dates'])),
                               mean_net_rupees=sum(a) / len(a) / 100 if a else None,
                               median_net_rupees=median(a) / 100 if a else None,
                               nonpositive=sum(v <= 0 for v in a))
        stats[key] = out
    support = {}
    for u, rows in source_rows.items():
        rows.sort()
        windows = []
        for start in range(40, len(rows), 5):
            prior = [(d, n) for d, n in rows[max(0, start - 60):start] if n]
            fit = prior[:-10] if len(prior) >= 10 else []
            windows.append(dict(test_start=rows[start][0], nonempty_prior_dates=len(prior),
                                fit_actions=sum(n for _, n in fit)))
        support[u] = dict(total_source_rows=sum(n for _, n in rows),
                          source_dates=sum(n > 0 for _, n in rows),
                          windows_meeting_40_dates_and_300_actions=sum(
                              w['nonempty_prior_dates'] >= 40 and w['fit_actions'] >= 300 for w in windows),
                          maximum_nonempty_prior_dates=max((w['nonempty_prior_dates'] for w in windows), default=0),
                          maximum_fit_actions=max((w['fit_actions'] for w in windows), default=0))
    cells = sum(len(read(p)['cells']) for p in (OLD / 'family-results').glob('EN*.json'))
    assert cells == 76
    result = dict(status='PASS_WITH_LIMITED_SCOPE', source_head='fd416b6c',
                  delivered_files_verified=len(files), structural_cells=cells,
                  archive_sha256=archive['sha256'], verified=dict(counts),
                  inherited_verification_claims=verification['observations'],
                  descriptive_EN423_0003_labels=stats, source_training_support=support,
                  scope='Hashes, archive decode, date chronology, descriptive existing labels. '
                        'No candidate rescore, independent model refit, signal proof, or broker fill validation.')
    target = HERE / 'review40.json'
    assert not target.exists(), 'Retain earlier review, use a new version'
    target.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'descriptive_EN423_0003_labels'}, indent=2))
    print('DESCRIPTIVE', json.dumps(stats, indent=2))


if __name__ == '__main__':
    main()

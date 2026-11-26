"""Read-only bounded review of prior receipts and persisted ledgers; no trading imports."""
from pathlib import Path
import gzip
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLD = HERE.parent / '2026-11-26-expiry-en366'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    out = {'scope': 'READ_ONLY_HASH_AND_SELECTED_LEDGER_ARITHMETIC_REVIEW_NOT_FULL_INDEPENDENT_REBUILD',
           'reviewed_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
           'counts': {}, 'bad': [], 'references': {}}
    freeze = read(OLD / 'freeze36.json')
    for kind, base in [('source', OLD), ('receipts', OLD), ('inputs', OLD / '_local')]:
        for name, want in freeze[kind].items():
            p = base / name
            if not p.is_file() or digest(p) != want:
                out['bad'].append({'kind': kind, 'name': name})
        out['counts'][kind] = len(freeze[kind])
    for index_name, folder in [('ledger-index36.json', 'score36'), ('stress-index36.json', 'stress36')]:
        idx = read(OLD / index_name)
        for key, e in idx.items():
            p = OLD / '_local' / folder / e['file']
            if not p.is_file() or digest(p) != e['sha256']:
                out['bad'].append({'kind': index_name, 'name': key})
        out['counts'][index_name] = len(idx)
    idx = read(OLD / 'ledger-index36.json')
    for key in ('CAL36:REF34:B|MINUTE|NIFTY|PRIMARY', 'CAL36:REF34:L|MINUTE|NIFTY|PRIMARY'):
        if key not in idx:
            out['references'][key] = {'status': 'KEY_NOT_PRESENT'}
            continue
        with gzip.open(OLD / '_local' / 'score36' / idx[key]['file'], 'rt', encoding='utf-8') as f:
            rec = json.load(f)
        rows = {}
        for scenario in ('ordinary', 'adverse'):
            days = rec['days'][scenario]
            checks = [abs(d['net'] - (d['bank']['cash'] - d['bank']['opening']) / 100) < .011 for d in days]
            wallet = rec['wallet'][scenario]
            path_net = sum(d['result']['net'] for d in wallet['days'])
            good = all(checks) and abs(path_net - wallet['P']) < .011
            if not good:
                out['bad'].append({'kind': 'selected_arithmetic', 'name': key, 'scenario': scenario})
            rows[scenario] = {'independent_net': round(sum(d['net'] for d in days), 2),
                              'independent_2026': round(sum(d['net'] for d in days if d['day'].startswith('2026')), 2),
                              'continuous_net': wallet['P'], 'day_count': len(days),
                              'cash_identity_and_wallet_sum': good}
        out['references'][key] = rows
    triage = read(OLD / 'verification36b.json')
    out['independent_rule_omissions'] = {k: v for k, v in triage['counts'].items() if 'not_checked' in k}
    out['inherited_receipts'] = {n: {'sha256': digest(OLD / n), 'receipt': read(OLD / n)}
                                for n in ('stress36.json', 'archive36.json')}
    out['status'] = 'PASS_BOUNDED_REVIEW' if not out['bad'] else 'FAIL'
    (HERE / 'audit37.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'inherited_receipts'}, indent=2))
    raise SystemExit(bool(out['bad']))


if __name__ == '__main__':
    main()

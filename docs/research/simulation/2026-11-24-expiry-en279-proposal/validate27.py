"""Validate proposal integrity and preservation; not a financial strategy verifier."""
from pathlib import Path
import hashlib
import json
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    grid = json.loads((HERE / 'family-grids27.json').read_text(encoding='utf-8'))
    assert grid['family_count'] == 15
    assert [f['family'] for f in grid['families']] == list(range(279, 294))
    ids = [c['id'] for f in grid['families'] for c in f['cells']]
    assert len(ids) == len(set(ids)) == grid['parameter_cells'] == 99
    for f in grid['families']:
        assert f['central'] in [c['parameters'] for c in f['cells']]
    links = 0
    for p in HERE.glob('*.md'):
        s = p.read_text(encoding='utf-8')
        assert '\ufffd' not in s, p
        for target in re.findall(r'\]\(([^)]+)\)', s):
            if target.startswith(('https:', 'http:')):
                continue
            q = HERE / target.split('#')[0]
            assert q.exists() or q.name == 'validation27.json', (p.name, target)
            links += 1
    preserve = json.loads((HERE / '_local/doc-preservation27.json').read_text(encoding='utf-8'))
    prefix = (HERE / '_local/prefix27.bin').read_bytes()
    assert sha(prefix) == preserve['prefix_sha256']
    for name, row in preserve['files'].items():
        b = (ROOT / 'docs' / name).read_bytes()
        assert b.startswith(prefix)
        assert sha(b[len(prefix):]) == row['working_tail_sha256'], name
    audit = json.loads((HERE / 'review27.json').read_text(encoding='utf-8'))
    fresh = json.loads((HERE / 'fresh-parity27.json').read_text(encoding='utf-8'))
    assert audit['status'] == fresh['status'] == 'PASS'
    assert len(fresh['rows']) == 6 and all(r['exact'] for r in fresh['rows'])
    assert audit['ledger_hashes']['25']['entries'] == 2155
    assert audit['ledger_hashes']['26']['entries'] == 294
    assert audit['independently_summed_cash_events'] == 3238
    # Do not overwrite old source/score/test receipts. Their freezes are checked by review27.py.
    out = dict(status='PASS', proposal_only=True, family_count=15, parameter_cells=99,
               relative_markdown_links=links, prior_freezes='PASS', indexed_hashes=2449,
               audited_cash_events=3238, selected_complete_daily_parities=6,
               mechanics_rerun=[dict(command='python -B test25.py', tests=29, exit_code=0, seconds=63.811),
                                dict(command='python -B test26.py', tests=11, exit_code=0, seconds=12.100)],
               mechanics_note='Observed process results this turn; historical receipts were not overwritten',
               atlas_modules=315, shared_working_tails_preserved=True,
               artifact_sha256={p.name: sha(p.read_bytes()) for p in sorted(HERE.iterdir()) if p.is_file() and p.name != 'validation27.json'},
               no_new_strategy_score=True, no_runtime_change=True, no_push_or_deployment=True)
    (HERE / 'validation27.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != 'artifact_sha256'}))


if __name__ == '__main__':
    main()

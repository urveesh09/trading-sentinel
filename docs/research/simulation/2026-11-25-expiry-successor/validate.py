"""Validate the handover/specification; does not run a financial strategy."""
from pathlib import Path
import ast
import hashlib
import itertools
import json
import re

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]


def main():
    grid = json.loads((HERE / 'family-grids30.json').read_text(encoding='utf-8'))
    assert [f['family'] for f in grid['families']] == list(range(314, 324))
    ids = set()
    counts = []
    for f in grid['families']:
        expected = [dict(zip(f['axes'], v)) for v in itertools.product(*f['axes'].values())]
        assert [c['parameters'] for c in f['cells']] == expected
        assert [c['id'] for c in f['cells']] == [f"EN{f['family']}:{i:04d}" for i in range(1, len(expected) + 1)]
        for c in f['cells']:
            assert c['id'] not in ids
            ids.add(c['id'])
        counts.append(len(expected))
    assert counts == [6, 6, 6, 6, 6, 8, 8, 4, 8, 8] and sum(counts) == grid['primary_cells'] == 66
    fs = {f['family']: f for f in grid['families']}
    for n, params in [(314, dict(window_minutes=10, entry_ER=.6)),
                      (315, dict(reversal_sigma=1.5, extension_sigma=.5)),
                      (316, dict(horizon_minutes=2, residual_z=2)),
                      (317, dict(confirmation_bars=2, excursion_sigma=2))]:
        assert any(c['parameters'] == params for c in fs[n]['cells'])
    links = 0
    hashes = {}
    for p in sorted(HERE.iterdir()):
        if not p.is_file() or p.name == 'validation.json':
            continue
        raw = p.read_bytes()
        if p.suffix in ('.md', '.py', '.json'):
            text = raw.decode('utf-8')
            assert '\ufffd' not in text if p.name != 'history-index.json' else True
            assert '\r\n' not in text, p.name
            if p.suffix == '.py':
                ast.parse(text)
            if p.suffix == '.md':
                base = REPO / 'docs' if p.name == 'BANNER.md' else HERE
                for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', text):
                    if target.startswith(('https://', 'http://', '#')):
                        continue
                    target = target.split('#')[0].strip('<>')
                    assert (base / target).resolve().is_file(), (p.name, target)
                    links += 1
        hashes[p.name] = hashlib.sha256(raw).hexdigest()
    history = json.loads((HERE / 'history-index.json').read_text(encoding='utf-8'))
    assert len(history['chapters']) == 29 and len(history['documents']) >= 400
    for r in history['chapters']:
        assert (REPO / r['first']).is_file()
    review = json.loads((HERE / 'review29.json').read_text(encoding='utf-8'))
    assert review['status'] == 'PASS' and review['ledger_hashes'] == 345 and review['selected_ledgers'] == 9
    rows = {(r['config'], r['cohort']): r for r in review['rows']}
    assert rows['EN313:0008', 'NIFTY']['continuous']['ordinary']['y2026'] == 3962.03
    assert rows['EN302:0006', 'NIFTY']['continuous']['ordinary']['y2026'] == -1543.18
    assert rows['EN299:0005', 'NIFTY']['continuous']['adverse']['first_halt'] == '2024-03-07'
    assert rows['REF29:G1250', 'SENSEX']['independent']['adverse']['funded_days'] == 1
    out = dict(status='PASS', families=10, primary_cells=66, family_counts=counts, local_links=links,
               history_chapters=len(history['chapters']), history_documents=len(history['documents']), artifacts=hashes,
               scope='Specification/navigation/link/syntax/hash checks and targeted review assertions; not implemented strategy tests or financial score.')
    (HERE / 'validation.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('VALIDATE PASS', len(hashes), 'artifacts;', links, 'links; 10 families / 66 primary cells')


if __name__ == '__main__':
    main()

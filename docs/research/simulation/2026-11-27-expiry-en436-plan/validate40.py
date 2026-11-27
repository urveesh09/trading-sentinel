"""Validate proposal artifacts and local provenance; does not validate predictive edge."""
import ast
import hashlib
import json
from pathlib import Path
import re

from grid40 import build

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name('2026-11-26-expiry-en421')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    proposal = json.loads((HERE / 'grid40.json').read_text(encoding='utf-8'))
    assert proposal == build()
    assert len(proposal['families']) == 10 and proposal['primary_cells'] == 56
    ids = [c['id'] for f in proposal['families'] for c in f['cells']]
    assert len(ids) == len(set(ids)) == 56
    document = (HERE / 'FAMILIES40.md').read_text(encoding='utf-8')
    for family in proposal['families']:
        assert f"## {family['id']} " in document
        fingerprints = [json.dumps(c['parameters'], sort_keys=True) for c in family['cells']]
        assert len(fingerprints) == len(set(fingerprints))
    for p in HERE.glob('*.py'):
        ast.parse(p.read_text(encoding='utf-8'), filename=p.name)
    links = 0
    for p in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', p.read_text(encoding='utf-8')):
            if target.startswith(('http:', 'https:', '#')) or target == 'MANIFEST40.json':
                continue
            assert (p.parent / target.split('#')[0]).exists(), (p.name, target)
            links += 1
    prior = json.loads((OLD / 'delivery.json').read_text(encoding='utf-8'))
    for name, sha in prior['files'].items():
        assert digest(OLD / name) == sha, name
    review = json.loads((HERE / 'review40.json').read_text(encoding='utf-8'))
    wallet = json.loads((HERE / 'wallet-review40.json').read_text(encoding='utf-8'))
    assert review['verified']['archive_members_verified'] == 648
    assert wallet['counts'] == dict(day_cash_checks=281546, order_cash_checks=93414,
                                   paths=2106, accepted_books=182)
    manifest = {p.name: digest(p) for p in sorted(HERE.iterdir())
                if p.is_file() and p.name != 'MANIFEST40.json'}
    dest = HERE / 'MANIFEST40.json'
    payload = dict(status='PROPOSAL_VALIDATED_NOT_SCORED', reviewed_base='fd416b6c',
                   families=10, primary_cells=56, local_links_checked=links, files=manifest)
    if dest.exists():
        assert json.loads(dest.read_text(encoding='utf-8')) == payload, 'Package changed; version the manifest explicitly'
    else:
        dest.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f'PASS: {len(manifest)} proposal files; {links} local links; 56 unique primary cells; prior hashes intact')


if __name__ == '__main__':
    main()

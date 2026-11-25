"""Plan/data-audit acceptance, not a financial strategy verifier."""
import ast
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import archive_audit as A

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def main():
    grid = json.loads((HERE / 'grids32.json').read_text())
    assert grid['status'] == 'PLANNED_NOT_SCORED'
    assert [r['family'] for r in grid['families']] == ['EN'+str(i) for i in range(329,339)]
    cells = {}
    for family in grid['families']:
        axes = family['axes']
        wanted = [dict(zip(axes, values)) for values in itertools.product(*axes.values())]
        assert [r['parameters'] for r in family['primary_cells']] == wanted
        assert len(wanted) == family['count']
        for cell in family['primary_cells']:
            assert cell['id'] not in cells
            cells[cell['id']] = cell['parameters']
        assert '## ' + family['family'] + ' ' in (HERE / 'FAMILIES32.md').read_text()
    assert len(cells) == grid['total_primary_cells'] == 62
    f = grid['fixed_composition']
    assert cells[f['MICRO331']] == dict(window_seconds=60,standardized_move=2.5)
    assert cells[f['MORNING337']] == dict(entry_window='09:45-11:00',C10='ON')
    assert cells[f['parent_loss_overlay']] == dict(original_R0_loss=.20,persistence_seconds=5)
    audit = json.loads((HERE / 'archive32.json').read_text())
    assert audit['status'] == 'PASS_CHECKSUMS_INTEGRITY_COUNTS_AND_GAPS'
    assert not audit['financial_results_inspected']
    assert audit['source_sha256'] == A.sha(HERE / 'archive_audit.py')
    assert A.sha(A.SOURCE) == audit['zip_sha256']
    assert A.sha(HERE / '_local/candles-1second.sqlite') == audit['member_hashes']['candles-1second.sqlite']
    assert audit['instrument_masks_checked'] == 220
    ignored = subprocess.check_output(['git','check-ignore',str(HERE / '_local/candles-1second.sqlite')],cwd=ROOT,text=True)
    assert ignored.strip()
    tests = subprocess.run([__import__('sys').executable,'-B',str(HERE / 'archive_audit.py'),'--selftest'],
                           check=True,capture_output=True,text=True)
    links = 0
    for path in HERE.glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8'),filename=str(path))
    for path in HERE.glob('*.md'):
        text = path.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if '://' in target or target.startswith('#'):
                continue
            base = ROOT / 'docs' if path.name == 'BANNER32.md' else path.parent
            assert (base / target.split('#')[0]).exists(), (path.name,target)
            links += 1
    parents = {}
    for folder,name in [('2026-11-25-expiry-en324','acceptance31.json'),('2026-11-25-expiry-en314','acceptance30.json')]:
        receipt = HERE.parent / folder / name
        z = json.loads(receipt.read_text())
        # The two existing, immutable acceptance schemas use different field
        # names. Bind each explicit version, rather than assume one common key.
        bound = z['artifacts'] if name == 'acceptance30.json' else z['files']
        for file,digest in bound.items():
            assert A.sha(receipt.parent / file) == digest,(folder,file)
        parents[folder+'/'+name] = A.sha(receipt)
    out = dict(status='PASS_PLAN_AND_DATA_AUDIT_ONLY',families=10,primary_cells=62,
               strategy_scores=0,financial_results_inspected=False,audit_tests=3,
               local_links=links,parent_receipts=parents,
               audit_test_output=tests.stderr,prior_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
               command_outcomes=[dict(command='archive_audit.py --selftest',exit_code=0),
                                 dict(command='first redirected audit launch',exit_code=1,reason='Scratch log parent absent;Python audit never started'),
                                 dict(command='archive_audit.py after creating Dev scratch directory',exit_code=0),
                                 dict(command='first plan validation',exit_code=1,reason='Expected files key in older artifacts-keyed parent receipt;corrected explicit schema mapping before plan freeze')],
               configuration_migration_impact='NONE',deployment='DEV_ONLY_NOT_PUSHED_NOT_DEPLOYED',
               files={p.name:A.sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.name!='verification32.json'})
    (HERE / 'verification32.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n',encoding='utf-8',newline='\n')
    print('VALIDATE32 PASS:10 families,62 cells,3 audit tests,archive+snapshot+parent hashes,links;0 financial scores')


if __name__ == '__main__':
    main()

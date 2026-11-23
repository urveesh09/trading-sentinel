"""Validate proposed enumeration and evidence hashes; never score a strategy."""
from pathlib import Path
import hashlib,itertools,json,re

HERE=Path(__file__).resolve().parent

def digest(p):return hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()

def main():
    grid=json.loads((HERE/'family-grid.json').read_text(encoding='utf-8'))
    assert grid['status']=='PROPOSED_NOT_SCORED' and not grid['implementation_frozen']
    families=grid['families'];assert len(families)==10
    assert [f['id'] for f in families]==['EN'+str(i) for i in range(171,181)]
    spec=(HERE/'FAMILIES.md').read_text(encoding='utf-8');cells=[]
    for f in families:
        assert '## '+f['id']+' ' in spec
        assert len(f['axes'])==3 and len(f['controls'])>=3
        for values in f['axes'].values():
            assert len(values)==len({json.dumps(v,sort_keys=True) for v in values})==2
        variations=list(itertools.product(*f['axes'].values()));assert len(variations)==f['expected_cells']==8
        for n,values in enumerate(variations,1):
            cells.append(dict(id=f['id']+':'+f'{n:04d}',family=f['id'],settings=dict(zip(f['axes'],values)),primary=f['primary'],comparator=f['comparator']))
    assert len(cells)==grid['expected_cells']==80
    assert len({c['id'] for c in cells})==80
    evidence=json.loads((HERE/'prior-evidence.json').read_text(encoding='utf-8'));assert evidence['status']=='PASS'
    prior=HERE.parent/'2026-11-21-expiry-en161'
    for name,h in evidence['prior_files'].items():assert hashlib.sha256((prior/name).read_bytes()).hexdigest()==h
    assert hashlib.sha256((prior/'ledgers14.json.gz').read_bytes()).hexdigest()==evidence['prior_archive_sha']
    assert evidence['source_sha']==digest(HERE/'evidence.py')
    checked=[]
    for p in sorted(HERE.glob('*.md')):
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if '://' in link or link.startswith('#'):continue
            target=(p.parent/link.split('#')[0]).resolve();assert target.exists(),(p.name,link);checked.append(link)
    for name in ('README.md','PLAN.md','PROTOCOL.md','RESEARCH.md','FAMILIES.md'):
        assert (HERE/name).is_file()
    receipt=dict(status='PASS',families=10,nominal_cells=80,axes_enumerated=True,prior_receipts_bound=True,local_links_checked=len(checked),
                 source_sha=digest(Path(__file__)),family_grid_sha=digest(HERE/'family-grid.json'),
                 strategy_scoring_performed=False,strategies_implemented=False,financial_claim='prior-result decomposition only',
                 files={p.name:digest(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.name not in ('validation.json','enumerated-cells.json')})
    (HERE/'enumerated-cells.json').write_text(json.dumps(cells,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    (HERE/'validation.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print('PLAN VALIDATION PASS:10 families,80 nominal cells; no new strategy implemented or scored')

if __name__=='__main__':main()

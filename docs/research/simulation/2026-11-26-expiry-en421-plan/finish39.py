"""Validate and seal the completed investigation/proposal, without trading imports."""
from pathlib import Path
import ast
import hashlib
import json
import sys
import grid39

HERE=Path(__file__).resolve().parent


def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert read('grid39.json')==grid39.build()
    assert read('verification39.json')['status']=='PASS'
    assert read('diagnostic.json')['status']=='DESCRIPTIVE_AUDIT_COMPLETE'
    assert read('diagnostic-contract.json')['diagnostic_only']
    text=(HERE/'FAMILIES39.md').read_text(encoding='utf-8')
    assert all(f'## EN{n} ' in text for n in range(421,436))
    assert 'L + W + P + X' in (HERE/'CAPITAL39.md').read_text(encoding='utf-8')
    for p in HERE.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    contract=read('diagnostic-contract.json')
    assert sha(HERE/'investigate39.py')==contract['source']
    assert sha(HERE/'PLAN_SLICE.md')==contract['plan']
    files={p.relative_to(HERE).as_posix():sha(p) for p in sorted(HERE.rglob('*'))
           if p.is_file() and '_local' not in p.parts and '__pycache__' not in p.parts and p.name!='MANIFEST39.json'}
    manifest=dict(status='INVESTIGATION_AND_PROPOSAL_COMPLETE',files=files,reviewed_head='f35a1e0f',
        families=15,primary_cells=76,new_strategy_scores=0,prospective_qualification=False,
        wallet=30000,max_daily_loss=10000,capital_change_proposed_not_deployed=True,
        verification=read('verification39.json')['counts'],runtime_changes=False,pushed=False,deployed=False,
        input_scope='Same exposed 197 NIFTY / 63 SENSEX dates; old sealed labels and tapes; no new provider/archive access',
        python=sys.version)
    (HERE/'MANIFEST39.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PASS',len(files),'files;',manifest['families'],'families;',manifest['primary_cells'],'proposed cells; zero new strategies scored')


if __name__=='__main__':main()

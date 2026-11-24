"""Proposal/integrity checks only. No financial strategy scoring."""
from pathlib import Path
from itertools import product
import ast,hashlib,json,re,subprocess

HERE=Path(__file__).resolve().parent
def read(n):return json.loads((HERE/n).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    g=read('family-grids29.json');d=read('forensics29.json');f=read('funnel29.json')
    assert g['status']=='PROPOSAL_ONLY_NOT_IMPLEMENTED_OR_SCORED'
    assert [v['family'] for v in g['families']]==list(range(299,314))
    ids=[]
    for v in g['families']:
        keys=list(v['axes'])
        expect=[dict(zip(keys,vs)) for vs in product(*v['axes'].values())]
        assert [c['parameters'] for c in v['cells']]==expect
        assert len({json.dumps(c['parameters'],sort_keys=True) for c in v['cells']})==len(expect)
        assert all(c['id']==f'EN{v["family"]}:{i:04}' for i,c in enumerate(v['cells'],1))
        assert all(v[k] for k in ['title','mechanism','controls','lesson','support'])
        ids.extend(c['id'] for c in v['cells'])
    assert len(ids)==len(set(ids))==g['cell_count'] and len(g['families'])==g['family_count']==15
    assert d['status']=='PASS'
    for modes in d['studies'].values():
        for v in modes.values():
            assert abs(v['positive_campaign_total']+v['negative_campaign_total']-v['net'])<0.011
            assert abs(v['positive_day_total']+v['negative_day_total']-v['net'])<0.011
            assert v['winning_campaigns']+v['losing_campaigns']<=v['campaigns']
    a=d['studies']['L']['adverse'];o=d['studies']['L']['ordinary']
    assert (a['campaigns'],a['active_dates'],a['net'])==(5,4,4351.91)
    assert (o['campaigns'],o['active_dates'],o['net'])==(10,8,1994.49)
    assert a['positive_campaign_total']==5500.72 and a['negative_campaign_total']==-1148.81
    assert d['studies']['ADD_HALF_R']['ordinary']['continuous_2026_net']==-1543.18
    rows=f['rows'];assert len(rows)==43
    assert sum(r['raw_plans'] for r in rows)==17 and sum(bool(r['raw_plans']) for r in rows)==13
    assert sum(r['buy_intents'] for r in rows)==15
    assert sum(r['buy_rejections'] for r in rows)==10
    assert sum(r['campaigns'] for r in rows)==5
    assert sum(r['entry_skip_reasons'].get('NO_CONTRACT',0) for r in rows)==2
    for p in HERE.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    links=0
    for p in HERE.glob('*.md'):
        text=p.read_text(encoding='utf-8');assert '\ufffd' not in text,p
        base=HERE.parents[2] if p.name=='BANNER29.md' else p.parent
        for link in re.findall(r'\]\(([^)]+)\)',text):
            if re.match(r'https?://',link):continue
            assert (base/link.split('#')[0]).exists(),(p,link);links+=1
    artifacts={p.name:sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.name!='validation29.json'}
    out=dict(status='PASS',scope='Proposal structure, evidence arithmetic, Python syntax, local links and hashes; no new strategy implementation/score',
             families=15,primary_cells=len(ids),archive_attribution='forensics29.json',local_links_checked=links,
             application_tests='NOT_RUN: no runtime change',new_strategy_tests='NOT_APPLICABLE: proposal only',artifacts=artifacts)
    (HERE/'validation29.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PASS:',len(ids),'primary cells; 15 families; attribution identities; links; syntax; artifacts')

if __name__=='__main__':main()

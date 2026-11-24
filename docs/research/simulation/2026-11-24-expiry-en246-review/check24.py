"""Check this review's claims/artifacts without rewriting any prior study."""
from pathlib import Path
import hashlib
import json
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def main():
    read = lambda n: json.loads((HERE/n).read_text(encoding='utf-8'))
    a=read('audit24.json'); c=read('context24.json'); z=read('archive24.json')
    assert a['status']=='PASS' and len(a['fresh_complete_records'])==6
    assert sum(x['unique'] for x in a['totals'].values())==939
    assert sum(x['fee_events'] for x in a['totals'].values())==1553136
    assert sum(x['marks'] for x in a['totals'].values())==8602735
    assert sum(x['wallets'] for x in a['totals'].values())==1878
    assert all(e['nominees']==[] and e['rederived'] for e in a['evaluations'].values())
    t=c['all_six_trend_cells']['EN241:0003']
    assert (t['net'],t['without_best_two'],t['continuous_net'])==(12307.52,4160.36,-1124.86)
    opposed=[r for r in c['rows'] if r['config']=='EN243:0006' and r['underlying']=='NIFTY'
             and not r['aligned_with_current_10minute_direction']]
    assert len(opposed)==4 and round(sum(r['campaign_net'] for r in opposed),2)==-1129.53
    assert sum(r['campaign_net']>0 for r in opposed)==1
    assert z['members']==69 and z['sql_validation']['rows']==3074195
    assert all(v==0 for k,v in z['sql_validation'].items() if k!='rows')
    assert sum(s['identity']['request_windows_complete'] for s in z['sessions'])==4
    assert sum(s['identity']['name']=='SENSEX' and s['identity']['date']=='2026-11-23'
               and s['identity']['option_expiry']=='2026-11-26' for s in z['sessions'])==1
    s=(HERE/'FAMILIES_EN246_EN260.md').read_text(encoding='utf-8')
    cells=re.findall(r'^## (?:Optional )?EN(\d+) .*\((\d+)\)$',s,re.M)
    assert [int(k) for k,n in cells]==list(range(246,261))
    assert sum(int(n) for k,n in cells[:10])==66 and sum(int(n) for k,n in cells[10:])==34
    prefix=(HERE/'shared-prefix24.md').read_bytes()
    baseline=read('_local/baseline.json')
    for n,h in baseline['files'].items():
        b=(ROOT/n).read_bytes()
        if n in ('docs/SYSTEM_GUIDE.md','docs/NEXT_AGENT_PLAN.md','docs/HANDOVER_CHECKLIST.md','docs/EXPIRY_RESEARCH_EN.md'):
            assert b.startswith(prefix),n
            assert b[len(prefix):]==(HERE/'_local'/Path(n).name).read_bytes(),n
        else: assert hashlib.sha256(b).hexdigest()==h,n
    assert subprocess.check_output(['git','check-ignore',str(HERE/'_local'/'candles-1second.sqlite')],cwd=ROOT)
    artifacts={p.name:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest() for p in HERE.iterdir()
               if p.is_file() and p.name not in ('checks24.json','manifest24.json')}
    (HERE/'manifest24.json').write_text(json.dumps(dict(artifacts=artifacts,
          archive_sha256=z['zip_sha256'],baseline_head=baseline['head'],
          hash_basis='Review text artifacts use LF-normalized bytes; external ZIP/member hashes use original raw bytes.'),indent=2,sort_keys=True),encoding='utf-8')
    (HERE/'checks24.json').write_text(json.dumps(dict(status='PASS',families=15,variations=100,
          core_cells=66,optional_cells=34,unique_financial_files=939,mechanics_tests=43,
          complete_record_reruns=6,original_nominees=0,archive_members=69,sql_rows=3074195,
          old_working_tails_and_unrelated_files_preserved=True,new_strategy_scored=False,
          method_limits='Published signal rechecks/parity receipts reviewed, not all rerun; stress panel not rerun; no actual fill validation.'),
          indent=2,sort_keys=True),encoding='utf-8')
    print('PASS: 15 families /100 cells;939 financial files;archive QA;claims;preserved working tails.')


if __name__=='__main__': main()

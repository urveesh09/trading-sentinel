"""Capture actual retained process outcomes;never infer clean exit from a result."""
import json
import run34 as Q

rows=[]
for name in ('score34','verify34-original','verify34b','source-post34','source-post34b',
             'stress34','stress34b','report34','delivery34','components34b','execution34','polling34b'):
    p=Q.HERE/'_local'/(name+'-process.json');z=json.loads(p.read_text(encoding='utf-8-sig'))
    expected=1 if name in ('verify34-original','source-post34','stress34') else 0
    assert z['exit_code']==expected,(name,z)
    rows.append(dict(job=name,receipt=str(p.relative_to(Q.HERE)),sha256=Q.R.sha(p),**z))
Q.R.atomic(Q.HERE/'COMMANDS34.json',dict(status='PASS',processes=rows,
    mechanics=dict(receipt='test34.json',status='PASS',tests=15,log='_local/test34-release2.log'),
    polling_mechanics=dict(receipt='polling-test34b.json',status='PASS',checks=3),
    other_completed_checks=['parity34.json','source-audit34.json','phase0-34.json','fresh-extra34.json'],
    retained_attempts=['Initial missing context suffixes in test references','Two stopped count-only processes before executable freeze',
        'Shell quoting syntax error before polling test execution','Two nonstarvation assertions on a phase-refused entry',
        'Original fit diagnostic assertion','Original post-source NameError','Host stress memory guard',
        'Acceptance helper syntax error before any acceptance code executed'],
    primary_financial_scores=1,primary_strategy_rescores=0,
    scope='Actual process exits kept separate from receipt-level assertions and strategy evidence'))
print('COMMANDS34 PASS',len(rows),'actual process receipts')

"""Re-derive material round-10 claims from archived per-day ledgers; no policy score."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / '2026-11-18-expiry-en111'
R = json.loads((OLD/'results10.json').read_text())
A = json.loads((OLD/'anatomy10.json').read_text())
C = R['configs']


def row(key):
    x = C[key]
    return dict(settings=x['settings'], ordinary=x['ordinary']['net'], adverse=x['adverse']['net'],
        trades=x['ordinary']['trades'], wallet=x['wallet'], entry_plus1=x['entry_plus1_adverse'])


def paired(a, b):
    da, db = A['days'][a], A['days'][b]
    diff = [round(x-y, 2) for x,y in zip(da['adverse'], db['adverse'])]
    nonzero = [i for i,x in enumerate(diff) if abs(x) > .02]
    return dict(net=round(sum(diff),2), without_best_two=round(sum(diff)-sum(sorted(diff, reverse=True)[:2]),2),
        changed_dates=len(nonzero), indices=nonzero, deltas=[diff[i] for i in nonzero])


out = dict(status='PASS', references={k:row(k+'|NIFTY') for k in
    ('REF:EN87','REF:E03_env','REF:E032_native','REF:EN55_native','REF:EN87_ONE_LOT')})
out['sell_all'] = {k:dict(**row(k), vs_en87=paired(k,'REF:EN87|NIFTY')) for k in C
    if k.startswith('EN111:ctl:no_partial') and k.endswith('|NIFTY')}
out['exit_hold_factorial'] = dict(
    holding_only=paired('EN111:0003|NIFTY','REF:EN87|NIFTY'),
    banking_at_hold8=paired('EN111:ctl:no_partial_t1.0_h8|NIFTY','REF:EN87|NIFTY'),
    banking_at_hold12=paired('EN111:ctl:no_partial_t1.0_h12|NIFTY','EN111:0003|NIFTY'),
    holding_when_bank_all=paired('EN111:ctl:no_partial_t1.0_h12|NIFTY','EN111:ctl:no_partial_t1.0_h8|NIFTY'))
out['selected_cells'] = {k:dict(**row(k), vs_en87=paired(k,'REF:EN87|NIFTY')) for k in
    ('EN111:0010|NIFTY','EN111:0012|NIFTY','EN123:0002|NIFTY','EN115:0001|NIFTY','EN115:0002|NIFTY')}
out['nearer_equal_lot'] = []
for k,x in C.items():
    if x['family']=='EN111' and x['kind']=='CELL' and x['settings']['contract']=='NEARER_ONE_LOT':
        u=k.rsplit('|',1)[1]; st=x['settings']
        comp=f"EN111:ctl:equal_one_lot_t{float(st['target'])}_h{st['hold']}|{u}"
        if comp in C:
            out['nearer_equal_lot'].append(dict(id=k, comparator=comp, **paired(k,comp)))
out['call_gate_pairs']=[]
for k,x in C.items():
    if x['family']=='EN122' and x['kind']=='CELL' and x['settings']['gate']=='CALLS_ONLY' and k.endswith('|NIFTY'):
        base = next(z for z,y in C.items() if y['family']=='EN122' and y['kind']=='CELL' and z.endswith('|NIFTY')
            and y['settings']==dict(x['settings'],gate='NONE'))
        out['call_gate_pairs'].append(dict(id=k, comparator=base, settings=x['settings'], **paired(k,base)))
assert len(out['call_gate_pairs'])==16
assert all(x['net']>0 for x in out['call_gate_pairs'])
assert sum(x['net']>0 for x in out['nearer_equal_lot'] if x['id'].endswith('|NIFTY'))==9
out['nomination_hashes']={c['config']:C[c['config']+'|NIFTY']['hash'] for c in R['champions']}
assert len(set(out['nomination_hashes'].values()))==1
assert next(iter(out['nomination_hashes'].values()))==C['EN111:0010|NIFTY']['hash']
out['sell_late']={k:row(k) for k,x in C.items() if x['family']=='EN124' and k.endswith('|NIFTY')}
out['counts']=dict(configs=len(C), unavailable=len(R['unavailable']))
(HERE/'claims11.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status=out['status'], counts=out['counts'],
    refs={k:(v['adverse'],v['entry_plus1'],v['wallet']['adverse']['P']) for k,v in out['references'].items()},
    sell_all={k:v['vs_en87'] for k,v in out['sell_all'].items()},
    calls_only_pairs=len(out['call_gate_pairs']), nomination_hashes=out['nomination_hashes']),indent=2))

"""Validate a proposed grid and existing evidence; never score new strategies."""
from pathlib import Path
from itertools import product
import hashlib
import json
import math
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PRIOR = HERE.parent / '2026-11-23-expiry-en181'
sys.path.insert(0, str(PRIOR))
import run16 as X
from restore15_16 import stream


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def records(module, version, wanted):
    archive = module.HERE / f'ledgers{version}.json.gz'
    assert digest(archive) == module.read(module.HERE / f'archive{version}.json')['sha256']
    out = {}
    for key, row in stream(archive):
        if key in wanted:
            out[key] = row
            if len(out) == len(wanted):
                break
    assert set(out) == set(wanted)
    return out


def main():
    X.verify_freeze()
    spec = json.loads((HERE / 'families.json').read_text(encoding='utf-8'))
    assert spec['status'] == 'PROPOSED_NOT_IMPLEMENTED_NOT_SCORED'
    assert spec['initial_wallet'] == 30000 and spec['authorized_absolute_day_ceiling'] == 10000
    assert spec['profit_sweep'] == .5 and spec['max_buy_child_submissions'] == 6
    assert not any(spec[k] for k in ('unrealized_profit_can_fund_adds', 'stop_can_release_premium_risk', 'gross_purchase_commitment_recycles', 'qualification_on_old_history', 'production_changes'))
    assert [f['id'] for f in spec['families']] == [f'EN{n}' for n in range(186,196)]
    grid, signatures = [], set()
    for family in spec['families']:
        order = family['axis_order']
        assert set(order) == set(family['axes']) and len(order) == len(set(order))
        assert family['controls'] and family['stronger_comparator'] and family['learning'] and family['support']
        axes = [family['axes'][key] for key in order]
        assert math.prod(map(len, axes)) == family['variations']
        for n, values in enumerate(product(*axes), 1):
            settings = dict(zip(order, values))
            signature = json.dumps([family['id'], settings], sort_keys=True, separators=(',', ':'))
            assert signature not in signatures
            signatures.add(signature)
            grid.append(dict(id=f"{family['id']}:{n:04d}", family=family['id'], settings=settings,
                             primary_scope=family['primary_scope'], status='NOT_IMPLEMENTED',
                             syntactic_signature=hashlib.sha256(signature.encode()).hexdigest()))
    assert len(grid) == spec['total_variations'] == 156
    for p in ('PLAN.md','FAMILIES.md','PROTOCOL.md','RESEARCH.md'):
        assert (HERE/p).exists()
    a = records(X.A,15,{'EN180:0003|NIFTY','REF:COMBINED|NIFTY','EN180:0003|SENSEX','REF:CROSS|SENSEX'})
    b = records(X,16,{'EN182:0007|NIFTY','EN182:0007:NATIVE|NIFTY','EN183:0006|SENSEX','EN185:0003|BOTH'})
    cell, base = a['EN180:0003|NIFTY'], a['REF:COMBINED|NIFTY']
    assert cell['wallet']['adverse']['P'] == 22689.30
    assert base['wallet']['adverse']['P'] == 14271.75
    diffs = [round(x['net']-y['net'],2) for x,y in zip(cell['days']['adverse'],base['days']['adverse'])]
    assert round(sum(diffs),2) == 8417.55 and round(sum(diffs)-max(diffs),2) == -48.66
    assert sum(abs(d)>.005 for d in diffs) == 3
    day = next(d for d in cell['days']['adverse'] if d['day']=='2024-03-28')
    p = day['parents'][0]
    buys = [e for e in p['events'] if e['side']=='BUY']
    sells = [e for e in p['events'] if e['side']=='SELL']
    assert len(buys)==len(sells)==1 and buys[0]['lots']==sells[0]['lots']==1
    assert buys[0]['price']==7.7 and sells[0]['price']==149.1 and p['net']==9124.96
    sp = X.E.L4.SPECS['NIFTY']
    assert sp.lot==65 and round((149.1-7.7)*65,2)==9191
    reserve=[]
    for budget in (2500,5000,7500,10000):
        lots=max([0]+[n for n in range(1,200) if X.E.L4.reserve(sp,7.7,n)<=budget])
        assert X.E.L4.reserve(sp,7.7,lots+1)>budget
        reserve.append(dict(day_ceiling=budget,lots=lots,reserve=round(X.E.L4.reserve(sp,7.7,lots),2)))
    assert [r['lots'] for r in reserve]==[4,9,14,19]
    assert a['EN180:0003|SENSEX']['wallet']['adverse']['P']==6022.51
    assert a['REF:CROSS|SENSEX']['wallet']['adverse']['P']==4158.03
    assert b['EN182:0007|NIFTY']['metrics']['adverse']['net']==145.40
    assert b['EN182:0007:NATIVE|NIFTY']['metrics']['adverse']['net']==5108.34
    assert b['EN183:0006|SENSEX']['metrics']['adverse']['trades']==18
    assert b['EN185:0003|BOTH']['wallet']['adverse']['P']==16659.17
    facts=dict(status='PASS',new_strategy_configurations_scored=0,new_strategy_implemented=False,
               phase='PLAN_AND_PRIOR_EVIDENCE_ONLY',grid_cells=len(grid),families=10,
               prior_source_freeze='PASS',prior_ledger_records_rechecked=len(a)+len(b),
               prior_result_commit=spec['source_result_commit'],
               normalized_lot_example=dict(lot=sp.lot,entry=7.7,exit=149.1,gross=9191.,net=9124.96,
                   premium_multiple=149.1/7.7,rows=reserve,
                   warning='Literal same-price reserve arithmetic only, no liquidity/execution or scaled-profit claim'),
               nif_lease=dict(continuous_adverse=22689.30,parent=14271.75,paired=8417.55,
                   changed_parents=3,paired_without_best=-48.66),
               cash_fraction_ceiling_before_book_brakes=[dict(opening_wallet=w,ceiling=min(10000,math.floor(w*100/3)/100)) for w in (30000,20000,10000)],
               source_files={str(p.relative_to(ROOT)).replace('\\','/'):digest(p) for p in
                   (HERE/'families.json',HERE/'evidence.py',X.A.HERE/'archive15.json',X.HERE/'archive16.json',X.HERE/'LESSONS15_16.md')},
               provider_calls=0,production_access=False,pushed=False,deployed=False)
    (HERE/'configurations.json').write_text(json.dumps(grid,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    (HERE/'evidence.json').write_text(json.dumps(facts,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in facts.items() if k not in ('source_files','normalized_lot_example','cash_fraction_ceiling_before_book_brakes')}))


if __name__=='__main__':
    main()

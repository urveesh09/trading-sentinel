"""Finite EN366-EN380 registry: 82 proposal settings, named controls and references.

Case.kind: CELL (a proposal setting), CONTROL (named comparison, never a discovery),
REFERENCE (archived predecessor book), DIAGNOSTIC (EN366/EN372, no book).
lanes: MINUTE (197 NIFTY / 63 SENSEX minute tapes) and/or SECOND (native NIFTY core,
NIFTY_PARTIAL, SENSEX partial). calendar: FULL (all dates) or COMMON (model calendar,
from each index's 41st date). Comparators are fixed here, before money.
"""
from dataclasses import dataclass, field
from itertools import product
import json
import round36 as R

PLAN_GRID = json.loads((R.PLAN / 'grids36.json').read_text(encoding='utf-8'))


@dataclass(frozen=True)
class Case:
    id: str
    family: int
    kind: str
    x: dict
    lanes: tuple = ('MINUTE',)
    calendar: str = 'COMMON'
    comparator: str = ''
    context: str = 'V0'
    controllers: tuple = ('PRIMARY', 'LEGACY')


def cells(n):
    f = next(f for f in PLAN_GRID['families'] if f['id'] == f'EN{n}')
    return [(c['id'], c['parameters']) for c in f['cells']]


def policy_name(H, pair):
    tp, sl = {'TP025_SL020': (25, 20), 'TP050_SL025': (50, 25)}[pair]
    return f'B{H}_{tp:03}_{sl:03}'


def registry():
    out = []; add = out.append
    V0 = 'EN368:0004'
    # ---- references (archived; parity) and common-calendar re-scores of the matched sources
    for ref in ('REF34:B', 'REF34:MG', 'REF34:S15', 'REF34:L', 'EN344:0004', 'EN352:0003~B', 'EN352:0003~MG'):
        add(Case(ref, 0, 'REFERENCE', dict(ref=ref, round=34), lanes=('MINUTE', 'SECOND'), calendar='FULL', context=ref))
    for ref in ('EN360:0003', 'EN361:0001', 'EN361:0005', 'EN364:0003'):
        add(Case(ref, 0, 'REFERENCE', dict(ref=ref, round=35), lanes=('MINUTE', 'SECOND'), calendar='FULL', context=ref))
    for ref in ('REF34:B', 'REF34:L', 'EN344:0004', 'EN360:0003', 'EN352:0003~B'):
        add(Case('CAL36:' + ref, 0, 'CONTROL', dict(ref=ref), lanes=('MINUTE',), calendar='COMMON', context=ref))
    # ---- EN366 diagnostics (labels only)
    for cid, p in cells(366):
        add(Case(cid, 366, 'DIAGNOSTIC', dict(p), lanes=(), calendar='COMMON'))
    # ---- EN367 underlying then option
    for cid, p in cells(367):
        add(Case(cid, 367, 'CELL', dict(p, policy=f"H{p['horizon_minutes']}"), comparator=f"CTL36:367:VELOCITY:{p['horizon_minutes']}"))
    for H in (2, 4, 8):
        for ctl in ('VELOCITY', 'ZERO', 'UNCONDITIONAL', 'DIRECT'):
            add(Case(f'CTL36:367:{ctl}:{H}', 367, 'CONTROL', dict(horizon_minutes=H, estimator='RIDGE', control=ctl, policy=f'H{H}'),
                     comparator=f'CTL36:367:VELOCITY:{H}' if ctl != 'VELOCITY' else ''))
    # ---- EN368 joint path payoff (V0 = EN368:0004)
    for cid, p in cells(368):
        pol = policy_name(p['horizon_minutes'], p['barrier_pair'])
        lanes = ('MINUTE', 'SECOND') if cid == V0 else ('MINUTE',)
        add(Case(cid, 368, 'CELL', dict(p, policy=pol), lanes=lanes, comparator='CAL36:EN344:0004' if cid == V0 else V0))
        add(Case(f'CTL36:368:UNCUSHIONED:{cid[-4:]}', 368, 'CONTROL', dict(p, policy=pol, control='UNCUSHIONED'), comparator=cid))
    for ctl in ('BASERATE', 'CASH', 'FIXED_CALL', 'RANDOM_SIDE'):
        add(Case(f'CTL36:368:{ctl}', 368, 'CONTROL', dict(policy='B8_050_025', control=ctl), comparator=V0))
    # ---- EN369 tail head
    for cid, p in cells(369):
        pol = f"T{p['horizon_minutes']}_{int(p['tail_premium_gain'] * 100)}"
        add(Case(cid, 369, 'CELL', dict(p, policy=pol), comparator=V0))
        add(Case(f'CTL36:369:UNCONDITIONAL:{cid[-4:]}', 369, 'CONTROL', dict(p, policy=pol, control='UNCONDITIONAL'), comparator=cid))
        add(Case(f'CTL36:369:V0EXIT:{cid[-4:]}', 369, 'CONTROL', dict(p, policy=pol, control='V0EXIT'), comparator=cid))
    # ---- EN370 cross-strike repricing
    for cid, p in cells(370):
        key = f"{p['response_minutes']}_{p['confirm_minutes']}"
        add(Case(cid, 370, 'CELL', dict(p, policy='B8_050_025', key=key), comparator=f'CTL36:370:V0SAME:{key}'))
        for ctl in ('V0SAME', 'OWN', 'COMMON', 'SHUFFLED'):
            add(Case(f'CTL36:370:{ctl}:{key}', 370, 'CONTROL', dict(p, policy='B8_050_025', key=key, control=ctl),
                     comparator='' if ctl == 'V0SAME' else f'CTL36:370:V0SAME:{key}'))
    # ---- EN371 shock persistence
    for cid, p in cells(371):
        add(Case(cid, 371, 'CELL', dict(p, policy='B8_050_025'), comparator=V0))
        add(Case(f'CTL36:371:SHUFFLED:{cid[-4:]}', 371, 'CONTROL', dict(p, policy='B8_050_025', control='SHUFFLED'), comparator=cid))
    for w in (20, 40):
        for ctl in ('CONT_EXPERT', 'REV_EXPERT'):
            add(Case(f'CTL36:371:{ctl}:{w}', 371, 'CONTROL', dict(state_fit_expiries=w, switch_margin=0., policy='B8_050_025', control=ctl), comparator=V0))
    # ---- EN372 native feasibility (diagnostic)
    for cid, p in cells(372):
        add(Case(cid, 372, 'DIAGNOSTIC', dict(p), lanes=(), calendar='FULL'))
    # ---- EN373 contract selection
    for cid, p in cells(373):
        add(Case(cid, 373, 'CELL', dict(p, policy='B8_050_025'), comparator=f"CTL36:373:ORIG_ONLY:{p['initial_cap']}"))
        add(Case(f'CTL36:373:ONE_LOT:{cid[-4:]}', 373, 'CONTROL', dict(p, policy='B8_050_025', one_lot=True), comparator=cid))
    for cap in (2500, 5000):
        for ctl in ('ORIG_ONLY', 'NEAR_ONLY'):
            add(Case(f'CTL36:373:{ctl}:{cap}', 373, 'CONTROL', dict(initial_cap=cap, rank='NET_PER_RESERVE', policy='B8_050_025', control=ctl),
                     comparator='' if ctl == 'ORIG_ONLY' else f'CTL36:373:ORIG_ONLY:{cap}'))
    # ---- EN374 executable value cap (native)
    for cid, p in cells(374):
        add(Case(cid, 374, 'CELL', dict(p, policy='B8_050_025'), lanes=('SECOND',), calendar='FULL', comparator=f"CTL36:374:FIXED_1PCT_REF:{p['validity_seconds']}"))
        add(Case(f'CTL36:374:ONE_LOT:{cid[-4:]}', 374, 'CONTROL', dict(p, policy='B8_050_025', one_lot=True), lanes=('SECOND',), calendar='FULL', comparator=cid))
    for v in (5, 15, 30):
        for ctl in ('FIXED_1PCT_REF', 'FIXED_2PCT', 'UNCAPPED'):
            add(Case(f'CTL36:374:{ctl}:{v}', 374, 'CONTROL', dict(cap_mode=ctl, validity_seconds=v, policy='B8_050_025'), lanes=('SECOND',), calendar='FULL',
                     comparator='' if ctl == 'FIXED_1PCT_REF' else f'CTL36:374:FIXED_1PCT_REF:{v}'))
    # ---- EN375 incremental winner exit: contexts B (minute + native) and MG (native)
    for cid, p in cells(375):
        for ctx, lanes in (('B', ('MINUTE', 'SECOND')), ('MG', ('SECOND',))):
            base = 'REF34:B' if ctx == 'B' else 'REF34:MG'
            add(Case(f'{cid}~{ctx}', 375, 'CELL', dict(p), lanes=lanes, calendar='COMMON' if 'MINUTE' in lanes else 'FULL',
                     context=base, comparator=f'EN352:0003~{ctx}'))
            if p['trigger'] != 'STALL':
                add(Case(f"CTL36:375:UNARMED:{p['trigger']}:{p['arm_R']}~{ctx}", 375, 'CONTROL', dict(p, control='UNARMED'), lanes=lanes,
                         calendar='COMMON' if 'MINUTE' in lanes else 'FULL', context=base, comparator=f'{cid}~{ctx}'))
    for ctx, lanes in (('B', ('MINUTE', 'SECOND')), ('MG', ('SECOND',))):
        base = 'REF34:B' if ctx == 'B' else 'REF34:MG'
        add(Case(f'CTL36:375:FIXED_HOLD~{ctx}', 375, 'CONTROL', dict(arm_R=.5, trigger='FIXED_HOLD', hold=4), lanes=lanes,
                 calendar='COMMON' if 'MINUTE' in lanes else 'FULL', context=base, comparator=f'EN352:0003~{ctx}'))
    # ---- EN376 conditional runner, EN377 invalidation, EN378 marginal addition: contexts B and V0
    for fam in (376, 377, 378):
        for cid, p in cells(fam):
            for ctx in ('B', 'V0'):
                base = 'REF34:B' if ctx == 'B' else V0
                comp = {376: f"CTL36:376:SELL_ALL:{p.get('checkpoint_gain')}~{ctx}", 377: base,
                        378: f"CTL36:378:GAIN_ONLY:{p.get('gain_R')}~{ctx}"}[fam]
                add(Case(f'{cid}~{ctx}', fam, 'CELL', dict(p), context=base, comparator=comp))
    for ctx in ('B', 'V0'):
        base = 'REF34:B' if ctx == 'B' else V0
        for c in (.5, 1.):
            add(Case(f'CTL36:376:SELL_ALL:{c}~{ctx}', 376, 'CONTROL', dict(checkpoint_gain=c, control='SELL_ALL'), context=base, comparator=base))
            for fr in (.25, .5):
                add(Case(f'CTL36:376:ALWAYS:{c}:{fr}~{ctx}', 376, 'CONTROL', dict(checkpoint_gain=c, runner_fraction=fr, control='ALWAYS'), context=base,
                         comparator=f'CTL36:376:SELL_ALL:{c}~{ctx}'))
        for dmg in (.5, 1.):
            add(Case(f'CTL36:377:STRUCTURE_ONLY:{dmg}~{ctx}', 377, 'CONTROL', dict(damage_sigma=dmg, persistent_reviews=2, control='STRUCTURE_ONLY'), context=base, comparator=base))
        for pr in (2, 3):
            add(Case(f'CTL36:377:MODEL_ONLY:{pr}~{ctx}', 377, 'CONTROL', dict(damage_sigma=.5, persistent_reviews=pr, control='MODEL_ONLY'), context=base, comparator=base))
        for g in (.125, .25):
            add(Case(f'CTL36:378:GAIN_ONLY:{g}~{ctx}', 378, 'CONTROL', dict(gain_R=g, add_value='MEAN', control='GAIN_ONLY'), context=base,
                     comparator=f'CTL36:378:NO_ADD~{ctx}'))
        add(Case(f'CTL36:378:NO_ADD~{ctx}', 378, 'CONTROL', dict(control='NO_ADD'), context=base, comparator=base))
        add(Case(f'CTL36:378:LARGER_INITIAL~{ctx}', 378, 'CONTROL', dict(control='LARGER_INITIAL', initial_cap=5000), context=base,
                 comparator=f'CTL36:378:NO_ADD~{ctx}'))
    # ---- EN379 confidence allocation (three controllers)
    ctl3 = ('PRIMARY', 'LEGACY', 'AUTHORIZED10')
    for cid, p in cells(379):
        add(Case(cid, 379, 'CELL', dict(p, policy='B8_050_025'), controllers=ctl3, comparator='CTL36:379:FIXED2500'))
        add(Case(f'CTL36:379:FLAT_MATCHED:{cid[-4:]}', 379, 'CONTROL', dict(p, policy='B8_050_025', control='FLAT_MATCHED'), controllers=ctl3, comparator=cid))
    add(Case('CTL36:379:FIXED2500', 379, 'CONTROL', dict(policy='B8_050_025', control='FIXED2500'), controllers=ctl3, comparator=V0))
    add(Case('CTL36:379:CONSTANT_QTY', 379, 'CONTROL', dict(policy='B8_050_025', control='CONSTANT_QTY'), controllers=ctl3, comparator='CTL36:379:FIXED2500'))
    # ---- EN380 fixed shared wallet
    for cid, p in cells(380):
        lanes = ('MINUTE', 'SECOND') if p['bundle'] == 'B_PLUS_V0' else ('SECOND',)
        add(Case(cid, 380, 'CELL', dict(p, policy='B8_050_025'), lanes=lanes, calendar='COMMON' if 'MINUTE' in lanes else 'FULL',
                 controllers=ctl3, comparator=f"CTL36:380:NO_V0:{p['bundle']}"))
    for b, lanes in (('B_PLUS_V0', ('MINUTE', 'SECOND')), ('S15_MG05_PLUS_V0', ('SECOND',))):
        cal = 'COMMON' if 'MINUTE' in lanes else 'FULL'
        add(Case(f'CTL36:380:NO_V0:{b}', 380, 'CONTROL', dict(bundle=b, control='NO_V0'), lanes=lanes, calendar=cal, controllers=ctl3))
        add(Case(f'CTL36:380:IDLE_SLEEVE:{b}', 380, 'CONTROL', dict(bundle=b, quota='PARENT_RESERVED', risk='FIXED2500', control='IDLE_SLEEVE'), lanes=lanes,
                 calendar=cal, controllers=ctl3, comparator=f'CTL36:380:NO_V0:{b}'))
    ids = [c.id for c in out]; assert len(ids) == len(set(ids)), 'duplicate case id'
    prop = {c['id'] for f in PLAN_GRID['families'] for c in f['cells']}
    covered = {c.id.split('~')[0] for c in out if c.kind in ('CELL', 'DIAGNOSTIC')}
    assert covered == prop and len(prop) == 82, (len(prop), prop ^ covered)
    return {c.id: c for c in out}


REG = registry()

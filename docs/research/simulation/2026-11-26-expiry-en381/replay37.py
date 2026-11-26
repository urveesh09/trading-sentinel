"""Run the sealed source in the inherited offline minute engine."""
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict, dataclass, replace
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
OLDER = HERE.parent / '2026-11-26-expiry-en366'
sys.path.insert(0, str(OLDER))
import round36 as R
import sources37 as S

P, E = R.P, R.E
H = E.H29
B = P.REG['REF34:B']
SCENARIOS = {
    'ordinary': ('ordinary', {}),
    'adverse': ('adverse', {}),
    'catastrophe': ('catastrophe', {}),
    'initial_plus1': ('adverse', {'entry_delay': 1}),
    'sell_plus1': ('adverse', {'sell_delay': 1}),
    'spread_plus_half': ('adverse', {'spread': 1}),
    'participation_05': ('adverse', {'participation_override': .05}),
}


@dataclass(frozen=True)
class Case:
    id: str
    family: int
    parameters: dict
    control: str
    management: str
    horizon: int | None
    quantity: str

    def __post_init__(self):
        if self.quantity not in ('FIT', 'ONE') or self.management not in ('BASE_LEASE37', 'H_SAFE37'):
            raise ValueError(self)
        if (self.horizon in (8, 12, 20, 24, 30)) != (self.management == 'H_SAFE37'):
            raise ValueError(self)


CONTROLS = {
    381: ('FAST_ONLY', 'SLOW_ONLY', 'OPPOSITE', 'RANDOM_SIDE', 'H8'),
    382: ('MOMENTUM', 'REVERSED_INCREMENTS', 'SHUFFLED_SIGNS', 'DELAYED'),
    383: ('VARIANCE_ONLY', 'DIRECTION_ONLY', 'UNCONDITIONAL'),
    384: ('NO_CONCENTRATION', 'BURST'),
    385: ('FIRST_OUTSIDE', 'RANDOM_SIDE'),
    387: ('IMMEDIATE',),
    388: ('FIRST_OUTSIDE', 'RANDOM_SIDE'),
    390: ('PRICE_ONLY',),
}


def proposal():
    return R.read(HERE.with_name(HERE.name + '-plan') / 'grid37.json')['families']


def cases():
    for f in proposal():
        n = int(f['id'][2:])
        if n not in CONTROLS:
            continue
        for z in f['cells']:
            x, cid = z['parameters'], z['id']
            horizon = x.get('horizon_minutes', 20)
            for quantity in ('FIT', 'ONE'):
                for policy, minutes in (('H_SAFE37', horizon), ('BASE_LEASE37', None)):
                    yield Case(f'{cid}|{policy}|{quantity}', n, x, 'MAIN', policy, minutes, quantity)
            for control in CONTROLS[n]:
                yield Case(f'{cid}|{control}|ONE', n, x, control, 'H_SAFE37', 8 if control == 'H8' else horizon, 'ONE')


def settings(case, controller='PRIMARY', spread=0):
    s = P.F.settings(B)
    s.pop('r25', None)
    for key in ('add29', 'gate29', 'sat29'):
        s['r29'].pop(key, None)
    s.update(add=False, campaign_limit24=6, cooldown24=5, guard_fraction=0,
             initial_cap=2500, initial_lots20=case.quantity, spread27=spread)
    if case.management == 'H_SAFE37':
        s['r30']['exit'] = 'NATIVE'
    if controller == 'LEGACY':
        s['r29'].pop('risk29', None)
    elif controller != 'PRIMARY':
        raise ValueError(controller)
    return s


def registry():
    return {c.id: dict(**asdict(c), entry_policy_id='ORIGINAL2500_LIMIT_101_TTL2',
                       cost_schedule_id='INHERITED_NORMALIZED_65_20', clock_id='COMPLETED_MINUTE',
                       model_vintage_id='DETERMINISTIC', controllers={
                           k: settings(c, k) for k in ('PRIMARY', 'LEGACY')},
                       scenarios=SCENARIOS) for c in cases()}


def source_events(t, case):
    control = case.control
    baseline = 'MAIN' if control in ('H8', 'UNCONDITIONAL') else control
    key = case.family, tuple(sorted((k, v) for k, v in case.parameters.items() if k != 'horizon_minutes')), baseline
    cache = vars(t).setdefault('source37_cache', {})
    if key not in cache:
        cache[key] = S.events(t, case.family, case.parameters, baseline)
    events = cache[key]
    if control != 'UNCONDITIONAL':
        return events
    return [replace(e, side=S.coin(t.und, t.day, e.bar, control)) for e in events]


def plans(t, case):
    offers, opportunities = {}, []
    for event in source_events(t, case):
        i, d = event.bar, event.side
        p = R.EC.choose(t, i, d, 2500)
        event_id = f'{t.und}:{t.day}:{int(t.minute[i])}:{d}:{int(t.minute[event.origin])}'
        row = dict(event_id=event_id, i=i, side=d, origin=event.origin)
        if p is None:
            row['status'] = 'NO_ORIGINAL_PICK'
        else:
            action = dict(source_id=f'EN{case.family}:{case.control}', decision_event_id=event_id,
                          contract_id=t.symbols[p['j']], entry_policy_id='ORIGINAL2500_LIMIT_101_TTL2',
                          management_policy_id=case.management, quantity_policy_id=case.quantity,
                          cost_schedule_id='INHERITED_NORMALIZED_65_20', clock_id='COMPLETED_MINUTE',
                          controller_id='SET_BY_BOOK', model_vintage_id='DETERMINISTIC')
            offers[i] = dict(p, source34=action['source_id'], meta=dict(p['meta'], action37=action))
            row.update(status='PICKED', j=p['j'], limit=p['limit'])
        opportunities.append(row)
    return offers, opportunities


@contextmanager
def hooks(case, scenario, controller):
    old = {name: getattr(H, name) for name in ('entry', 'buy_ready', 'closed_gate', 'cooling', 'native_decide')}

    def entry(t, i, raw, s, entry_plan, st=None):
        plan = entry_plan(t, i, raw, s)
        if plan is not None:
            plan['j'], plan['limit'] = raw['j'], raw['limit']
            plan['meta']['action37']['controller_id'] = controller
        return plan

    def buy_ready(t, i, st, order):
        first = order['decided'] + 1
        last = first + 1
        if i > last:
            return 'DROP'
        if i == first:
            p = order['plan']
            n, price = E.I.execute(t, i, p['j'], 'BUY', scenario, order['qty'], {},
                                   st['settings'].get('participation', .2), st['ticks'])
            if not n or price > p['limit']:
                return 'WAIT'
        return 'READY'

    def closed_gate(t, i, st, active, blocked, pm, submit):
        return bool(active or st['pending'] or len(st['groups']) >= 2 or st['bank']['budget'] <= 0)

    def cooling(t, i, st, plan):
        return float(t.minute[i]) < st['cooldown']

    def native_decide(t, i, st, group, bids, default):
        if case.management == 'BASE_LEASE37':
            return old['native_decide'](t, i, st, group, bids, default)
        anchor = group['anchor']
        lots = sum(p['open'] for p in group['positions'])
        now = t.minute[i]
        if now >= 914:
            return 'FLAT37', lots
        bid = bids.get(anchor['j'])
        if bid is not None:
            why, _ = E.M16.safety(R.L4.spec_of(t), t, i, anchor, group['r'], bid, t.q[i, anchor['j']], False)
            if why:
                return why, lots
        return ('HORIZON37', lots) if now >= group['entry_minute'] + case.horizon else (None, lots)

    callbacks = (entry, buy_ready, closed_gate, cooling, native_decide)
    try:
        for callback in callbacks:
            setattr(H, callback.__name__, callback)
        yield
    finally:
        for name, func in old.items():
            setattr(H, name, func)


def replay(t, case, arm='ordinary', controller='PRIMARY', cash=30000, budget=None, *, injected=None, **resume):
    scenario, options = SCENARIOS[arm]
    options = dict(options)
    setting = settings(case, controller, options.pop('spread', 0))
    if budget is None:
        budget = R.OLD29.budget0(setting)
    with P.scope(t, setting, B), hooks(case, scenario, controller):
        pm, opportunities = plans(t, case) if injected is None else injected
        result = E.run(t, setting, P.F.signature(setting), case.id, scenario, cash, budget,
                       planmap=pm, **options, **resume)
    if result['complete']:
        result['opportunities37'] = opportunities
    return result


def counts(t, case, day):
    n = Counter(r['status'] for r in day['opportunities37'])
    n['funded'] = len(day['groups'])
    n['unresolved'] = day['unresolved']
    n['submitted'] = sum(e['event'] == 'BUY_INTENT' for e in day['trace'])
    n['not_filled'] = n['submitted'] - n['funded']
    n['picked_without_submission'] = n['PICKED'] - n['submitted']
    return n


def ledger(t, case, day):
    """Keep raw orders, marks and decision evidence without copying engine state per minute."""
    positions = {p['pid']: p for g in day['groups'] for p in g['positions']}
    orders = [dict(e, contract=t.symbols[positions[e['pid']]['j']], j=positions[e['pid']]['j'],
                   action=positions[e['pid']]['meta14']['action37']) for e in day['bank']['events']]
    return dict(day=t.day, net=day['net'], marked_worst=day['marked_worst'],
                opening=day['bank']['opening'], cash=day['bank']['cash'], budget=day['bank']['budget'],
                commitment=day['bank']['max_committed'], writeoff=day['assumed_writeoff'],
                unresolved=day['unresolved'], orders=orders, activity=dict(counts(t, case, day)),
                opportunities=day['opportunities37'], trace=day['trace'],
                marks=[(m['i'], m['low'], m['close']) for m in day['marks']])

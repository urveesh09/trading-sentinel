"""EN299-EN313 registry: the proposal's 95 primary cells (stable IDs from family-grids29.json), named controls,
exact archived references and the effective settings of each. No result-based selection."""
from copy import deepcopy
from dataclasses import dataclass, asdict
import json
import round29 as V

GRID = V.read(V.PROPOSAL / 'family-grids29.json')
AXES = {f['family']: f['axes'] for f in GRID['families']}
CELLS = {f['family']: [(c['id'], c['parameters']) for c in f['cells']] for f in GRID['families']}
PROTECTED = dict(kind='PROTECTED', F0=22000, ratchet=.25)

# Exact archived references: (round, archived config id, protected-controller flag).
REFS = {'L': ('R28', 'REF28:L', False), 'COST': ('R28', 'REF28:COST', False), 'COST_H1': ('R27', 'EN287:0003', False),
        'A25': ('R28', 'EN298:0003', False), 'A50': ('R28', 'EN298:0005', False),
        'HALF': ('R28', 'EN297:0002', False), 'ALL': ('R28', 'EN297:0003', False),
        'P': ('R28', 'REF28:P', False), 'S60L': ('R28', 'REF28:S60L', False),
        'LV2_2500': ('R28', 'EN292:0002:LEASE_V2', False), 'LV2_5000': ('R28', 'EN292:0004:LEASE_V2', False),
        'LV2_7500': ('R28', 'EN292:0006:LEASE_V2', False),
        'PROT2500': ('R27', 'EN293:0001', True), 'PROT5000': ('R27', 'EN293:0003', True), 'LEG5000': ('R27', 'EN293:0003', False)}
CAL = V.HERE / 'calibration29.json'


@dataclass(frozen=True)
class Config:
    id: str
    family: int
    x: dict
    control: str = ''
    kind: str = 'CELL'


def registry():
    out = []
    for n in sorted(CELLS):
        for cid, x in CELLS[n]:
            out.append(Config(cid, n, x))
            for ctl in controls(n, x): out.append(Config(cid + ':' + ctl, n, x, ctl, 'CONTROL'))
    out.extend(Config('REF29:' + k, 0, {}, k, 'REFERENCE') for k in REFS)
    out.extend(Config('REF29:' + k, 0, {}, k, 'CONTROL') for k in ('V2', 'V2_COST', 'G1250', 'COST_ONE', 'COST_H2'))
    return out


def controls(n, x):
    if n == 300: return ['NO_DRIFT', 'TWO_ACTIVE']
    if n == 301: return ['SCOUT_ONLY'] if x['promotion'] == 'MANAGE_ONLY' else []
    if n == 304: return ['TIME']
    if n == 305: return ['DOUBLE_CHARGE'] + (['FIXED_HOLD'] if x['uncertainty_multiple'] == 0 else [])
    if n == 306: return ['NO_TRANSITION'] if x['price_anchor'] == 'ORIGINAL_CUE' else []
    if n == 307: return ['RANDOM_VETO'] + (['NO_OI'] if x == dict(oi_reading='FROZEN_EN87', action='REQUIRE_AGREEMENT') else [])
    if n == 309: return ['RANDOM_CANCEL']
    if n == 310: return ['CORE_CONTRACT'] if x['tail_exit'] == 'OWN_PREMIUM_STOP' else []
    return []


def ref(name):
    """The archived configuration's own effective settings, byte for byte (protected controller as run27 applied it)."""
    rnd, cid, prot = REFS[name]
    s = V.F28.settings(V.Q28.REG[cid]) if rnd == 'R28' else V.F27.settings(V.Q27.REG[cid])
    s = deepcopy(s)
    if prot: s = dict(s, risk21=dict(PROTECTED))
    return s


def calibration(key):
    z = V.read(CAL) if CAL.exists() else {}
    if key not in z.get('rates', {}): return None
    return z['rates'][key]


def settings(c):
    n, x, z = c.family, dict(c.x), c.control
    if c.kind == 'REFERENCE': return ref(z)
    meta = dict(id=c.id, family=n, x=x, control=z, kind=c.kind)
    if n == 0:   # new controls without an archived ledger
        if z in ('V2', 'V2_COST'):
            s = ref('L'); s['r29'] = dict(meta, upfront29=True)
            if z == 'V2_COST': s['r29']['gate29'] = dict(kind='ONE_LOT', h=1.5)
        elif z == 'G1250': s = ref('L'); s['initial_cap'] = 1250; s['r29'] = meta
        elif z == 'COST_ONE': s = ref('L'); s['one_lot27'] = True; s['r29'] = dict(meta, gate29=dict(kind='ONE_LOT', h=1.5))
        elif z == 'COST_H2': s = ref('L'); s['r29'] = dict(meta, gate29=dict(kind='ONE_LOT', h=2))
        return s
    if n == 299:
        s = ref('LV2_%d' % x['trend_day_quota']); s['r29'] = meta
        if x['concurrent_campaigns'] == 2: s['r29']['conc29'] = dict(total=2, per_stream=1, late_adds=True)
        return s
    if n == 300:
        s = ref('LV2_5000'); s['r29'] = dict(meta, retain29=dict(ttl=x['ttl_minutes'], k=x['adverse_move_sigma'], drift=z != 'NO_DRIFT'))
        if z == 'TWO_ACTIVE': s['r29']['conc29'] = dict(total=2, per_stream=1, late_adds=True)
        return s
    if n in (301, 307):
        s = ref('L'); s['campaign_limit24'] = 4
        if n == 301:
            y = dict(cap=x['scout_cap'], lease=x['scout_lease_minutes'], promotion='NONE' if z == 'SCOUT_ONLY' else x['promotion'], one_lot=False, oi=None)
        else:
            y = dict(cap=1250, lease=3, promotion='MANAGE_ONLY', one_lot=True, oi=None if z == 'NO_OI' else dict(reading=x['oi_reading'], action=x['action']))
            if z == 'RANDOM_VETO': y['oi'] = dict(random=calibration(c.id))
        s['r29'] = dict(meta, scout29=y); return s
    if n == 302:
        gate = x['cost_gate'] == 'EN287_0004'; a = x['add_gain_R0']
        s = ref('L' if a is None else 'A25' if a == .25 else 'A50'); s['r29'] = meta
        if gate: s['r29']['gate29'] = dict(kind='ONE_LOT', h=1.5)
        return s
    if n == 303:
        s = ref('A25' if x['add_gain_R0'] == .25 else 'A50')
        s['r29'] = dict(meta, gate29=dict(kind='ONE_LOT', h=1.5), add29=dict(arm=x['add_gain_R0'], cushion=x['retained_net_fraction'], strike='SAME', cap=2500))
        return s
    if n == 304:
        s = ref('L'); s['r29'] = dict(meta, bank29=dict(W=x['progress_window_minutes'], fraction=x['bank_fraction'], mode='TIME' if z == 'TIME' else 'DETERIORATION'))
        return s
    if n == 305:
        mode = 'FIXED' if z == 'FIXED_HOLD' else 'DOUBLE' if z == 'DOUBLE_CHARGE' else 'BOUND'
        s = ref('L'); s['r29'] = dict(meta, hold29=dict(H=x['forecast_horizon_minutes'], u=x['uncertainty_multiple'], mode=mode))
        return s
    if n == 306:
        s = ref('L'); s['campaign_limit24'] = 3
        s['r29'] = dict(meta, conc29=dict(total=2, per_stream=1, late_adds=True),
                        aux29=dict(ttl=x['cue_ttl_minutes'], anchor=x['price_anchor'], transition=z != 'NO_TRANSITION'))
        return s
    if n == 308:
        s = ref('L'); s['r29'] = dict(meta, gate29=dict(kind=x['cost_quantity'], h=x['hurdle_multiple']))
        return s
    if n == 309:
        y = dict(k=x['max_adverse_move_sigma'], action=x['unsent_action'], random=None)
        if z == 'RANDOM_CANCEL': y.update(action='CANCEL', random=calibration(c.id))
        s = ref('L'); s['r29'] = dict(meta, presend29=y); return s
    if n == 310:
        s = ref('HALF'); s['r29'] = dict(meta, sat29=dict(cap=x['tail_cap'], exit=x['tail_exit'], contract='CORE' if z == 'CORE_CONTRACT' else 'FURTHER_OTM'))
        return s
    if n == 311:
        s = ref('A50'); s['r29'] = dict(meta, gate29=dict(kind='ONE_LOT', h=1.5),
                                        add29=dict(arm=.5, cushion=None, strike=x['added_strike'], cap=x['add_reservation_cap']))
        return s
    if n == 312:
        s = ref('L'); s['initial_cap'] = x['initial_cap']; s['r29'] = dict(meta, risk29=dict(alpha=x['headroom_fraction'])); return s
    if n == 313:
        s = ref('A50' if x['paid_add'] == 'GAIN_HALF_R' else 'L'); s['r29'] = dict(meta, risk29=dict(alpha=x['headroom_fraction']))
        if x['cost_gate'] == 'EN287_0004': s['r29']['gate29'] = dict(kind='ONE_LOT', h=1.5)
        return s
    raise KeyError(c.id)


def cohorts(c):
    if c.family == 307: return ('NIFTY',)
    if c.family in (299, 300) or (c.kind == 'REFERENCE' and c.control in ('L', 'P', 'S60L', 'LV2_2500', 'LV2_5000', 'LV2_7500')):
        return ('NIFTY', 'SENSEX', 'BOTH')
    return ('NIFTY', 'SENSEX')


def delays2(c):
    """EN309 is judged at one/two-minute send delays; its comparators carry the same extra arm."""
    return c.family == 309 or c.id in ('REF29:L',)


def signature(c): return json.dumps(settings(c), sort_keys=True, separators=(',', ':'), default=str)

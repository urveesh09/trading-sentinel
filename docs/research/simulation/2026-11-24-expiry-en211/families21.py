"""EN211-EN225 finite registry, matched controls and effective settings (round 21).

Fixed parent P21 = EN202:0001, the round-20 early gain-only addition book: LEASE admissions, initial
cap 2,500, gain-only additions at 0.25R then 0.5R of immutable original-core net, at most two adds of
up to 2,500, same contract, shared 10,000 day ceiling and one third of spendable cash, 50% sweep.
Every new mechanism is a key whose default is OFF, so P21 with every key off is EN202:0001 exactly
(proved against the archived round-20 ledger before the freeze).

EN211 and EN219 need recorded quote packets on scored sessions; packets21.py shows none exist, so
they have no money cells (UNAVAILABLE). EN222 (one account for both expiries) is the BOTH cohort,
scored for every configuration. EN225 (2026 regime census) is descriptive market statistics only.
"""
from dataclasses import replace
from itertools import product
import json
import round21  # noqa: F401
import families17 as F17
import families20 as F20

Config = F17.Config
PARENT_ID = 'EN202:0001'
_REG20 = {c.id: c for c in F20.registry()}
_REG17 = {c.id: c for c in F17.registry()}
OFF = dict(_v21=True, unit21=None, rescue21=None, thesis21=None, bank21=None, tail21=None, floor21=None,
           chase21=None, target21=None, risk21=None)
# EN220 central protected controller, fixed by the proposal (EN218 24,000 floor, 25% ratchet).
PROTECTED_CENTRAL = dict(kind='PROTECTED', F0=24000, ratchet=.25)

AXES = {
    212: dict(first_arm_R=[.125, .25, .5], add_contract=['SAME', 'ATM']),
    213: dict(window=[1, 2], chase=[.04, .08, .12]),
    214: dict(loss_fraction=[.10, .25], invalidation=['FUTURES', 'JOINT'], reads=[1, 2]),
    215: dict(arm_R=[.25, .5], fraction=[1 / 3, 1 / 2], reads=[1, 2]),
    216: dict(extra=[3, 6], proof=['NET', 'JOINT']),
    218: dict(F0=[24000, 26000], ratchet=[0., .25, .5]),
    220: dict(first_arm_R=[.25, .5], add_contract=['SAME', 'ATM'], controller=['LEGACY', 'PROTECTED']),
    221: dict(arm_R=[.15, .25], floor_R=[0., .10]),
    223: dict(chase=[.12, .16, .25]),
    224: dict(target=[.75, 1.5, 2.0]),
}
UNITS_217 = [('NET_R', .125), ('NET_R', .25), ('NET_R', .5), ('PREMIUM', .15), ('PREMIUM', .30), ('PREMIUM', .45),
             ('FUTURES', .5), ('FUTURES', 1.), ('FUTURES', 1.5)]
CONTROLS = {212: ['NO_ADD', 'LEAD18'], 213: ['ABANDON', 'KEEP_LIMIT'], 214: ['NO_STOP', 'PREMIUM_ONLY', 'WHOLE'],
            215: ['UNCHANGED', 'BANK_ALL', 'KEEP_ALL'], 216: ['WITH_CORE', 'UNCONDITIONAL', 'NO_ADD'], 217: ['NO_ADD', 'P21'],
            218: ['LEGACY', 'HEADROOM_MATCHED'], 220: ['NO_ADD'], 221: ['NO_FLOOR'], 223: ['BASE_LIMIT'], 224: ['BASE_TARGET']}
COMP = {212: 'NO_ADD', 213: 'ABANDON', 214: 'NO_STOP', 215: 'UNCHANGED', 216: 'WITH_CORE', 217: 'NO_ADD', 218: 'LEGACY',
        220: 'NO_ADD', 221: 'NO_FLOOR', 223: 'BASE_LIMIT', 224: 'BASE_TARGET'}
ALLOCATION = {218}                    # support = changed funded campaigns (20 on two years)
DELAY_PRIMARY = {213}                 # support and paired screens measured on the initial-only delay arm
REFS = ('P21', 'NO_ADD', 'LEAD18', 'NATIVE', 'UPFRONT')


def _cells(n, axes):
    order = list(axes)
    return [(f'EN{n}:{k:04d}', dict(zip(order, v))) for k, v in enumerate(product(*(axes[a] for a in order)), 1)]


def registry():
    out = []
    groups = {n: _cells(n, a) for n, a in AXES.items()}
    groups[217] = [(f'EN217:{k:04d}', dict(unit=u, level=v)) for k, (u, v) in enumerate(UNITS_217, 1)]
    for n in sorted(groups):
        for cid, x in groups[n]:
            comp = cid + ':' + COMP[n]
            if n == 212 and x['add_contract'] == 'ATM':
                comp = next(c for c, y in groups[212] if y == dict(x, add_contract='SAME'))
            out.append(Config(cid, n, x, comparator=comp))
            for ctl in CONTROLS[n]:
                out.append(Config(cid + ':' + ctl, n, x, control=ctl, kind='CONTROL'))
    for name in REFS:
        out.append(Config('REF21:' + name, 0, {}, control=name, kind='REFERENCE'))
    assert sum(c.kind == 'CELL' for c in out) == 65 and len({c.id for c in out}) == len(out)
    return out


def parent():
    return dict(F20.settings(_REG20[PARENT_ID]), **OFF)


def settings(c):
    f, x, z = c.family, c.x, c.control
    if c.id.startswith('REF20:') or (f and f < 211):
        return F20.settings(c)                          # earlier rounds' configurations, unchanged (parity)
    if f == 0 and z == 'NATIVE':
        return F17.settings(_REG17['EN186:0001'])        # native E03.2, one lot, 2,500 day ceiling (round-18 contract)
    if f == 0 and z == 'LEAD18':
        return dict(F20.settings(_REG20['REF20:BASE']), **OFF)
    p = parent()
    if z == 'NO_ADD':
        p['add'] = False
    if z == 'UPFRONT':
        p.update(add=False, initial_cap=7500)
    if z == 'LEAD18':
        p = dict(F20.settings(_REG20['REF20:BASE']), **OFF)
    if f == 212:
        if z != 'LEAD18':
            p.update(first_arm_R=x['first_arm_R'], add_contract=x['add_contract'])
    elif f == 213:
        if z != 'ABANDON':
            p['rescue21'] = dict(window=x['window'], chase=None if z == 'KEEP_LIMIT' else x['chase'],
                                 limit='ORIGINAL' if z == 'KEEP_LIMIT' else 'FRESH')
    elif f == 214:
        if z == 'PREMIUM_ONLY':
            p['tranche20'] = dict(loss_fraction=x['loss_fraction'], reads=x['reads'])
        elif z != 'NO_STOP':
            p['thesis21'] = dict(loss_fraction=x['loss_fraction'], invalidation=x['invalidation'], reads=x['reads'],
                                 scope='CAMPAIGN' if z == 'WHOLE' else 'TRANCHE')
    elif f == 215:
        p['add'] = False
        if z != 'UNCHANGED':
            mode = {'BANK_ALL': 'BANK_ALL', 'KEEP_ALL': 'KEEP_ALL'}.get(z, 'SPLIT')
            p['bank21'] = dict(arm_R=x['arm_R'], fraction=x['fraction'] if mode == 'SPLIT' else None,
                               reads=x['reads'] if mode != 'BANK_ALL' else None, mode=mode)
    elif f == 216:
        if z not in ('WITH_CORE', 'NO_ADD'):
            p['tail21'] = dict(extra=x['extra'], proof='UNCONDITIONAL' if z == 'UNCONDITIONAL' else x['proof'])
    elif f == 217:
        if z != 'P21':
            if x['unit'] == 'NET_R':
                p['first_arm_R'] = x['level']
            else:
                p['unit21'] = dict(kind=x['unit'], level=x['level'])
    elif f == 218:
        if z == 'HEADROOM_MATCHED':
            p['risk20'] = dict(kind='HEADROOM', A=30000 - x['F0'], use=1.)
        elif z != 'LEGACY':
            p['risk21'] = dict(kind='PROTECTED', F0=x['F0'], ratchet=x['ratchet'])
    elif f == 220:
        p.update(first_arm_R=x['first_arm_R'], add_contract=x['add_contract'])
        if x['controller'] == 'PROTECTED':
            p['risk21'] = dict(PROTECTED_CENTRAL)
    elif f == 221:
        if z != 'NO_FLOOR':
            p['floor21'] = dict(arm_R=x['arm_R'], floor_R=x['floor_R'])
    elif f == 223:
        if z != 'BASE_LIMIT':
            p['chase21'] = x['chase']
    elif f == 224:
        if z != 'BASE_TARGET':
            p['target21'] = x['target']
    if not p['add']:
        # Addition-only keys cannot act without additions: normalise to the parent so declared aliases
        # share one cache identity. Entry, exit, controller and banking keys still act on the core.
        b = parent()
        for k in ('first_arm_R', 'add_cap', 'proof', 'gain_fraction', 'add_contract', 'proof_reads', 'late_add', 'time_add',
                  'add_lots20', 'cost20', 'tranche20', 'chase20', 'retry20', 'cutoff20', 'unit21', 'thesis21', 'tail21'):
            p[k] = b[k]
    return p


def signature(c):
    return json.dumps(settings(c), sort_keys=True, separators=(',', ':'))


def bind(c):
    return F17.bind(c)

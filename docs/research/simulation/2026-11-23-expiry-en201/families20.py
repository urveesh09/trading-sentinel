"""EN201-EN210 finite registry, matched controls and effective settings.

Every cell starts from one fixed base, the round-17/18 staged-addition lead EN187:0012
(LEASE admissions, initial cap 2,500, first add at 0.5R original-core net gain, at most two adds
of up to 2,500, PRICE_NET_BREAK proof, shared 10,000 day ceiling and one third of spendable cash).
New mechanisms are explicit keys whose defaults are OFF, so a cell with every new key off is the
base exactly (proved against the archived round-18 ledger before freezing).
"""
from dataclasses import replace
from itertools import product
import json
import round20  # noqa: F401
import families17 as F17

Config = F17.Config
BASE_ID = 'EN187:0012'
_REG17 = {c.id: c for c in F17.registry()}
OFF = dict(_v20=True, risk20=None, initial_lots20='FIT', add_lots20='FIT', cost20=None, tranche20=None, agg20=None,
           cutoff20=None, chase20=None, retry20='NONE')
# EN210 central settings, fixed before any score (not chosen from EN201-EN209 results).
CENTRAL = dict(risk20=dict(kind='HEADROOM', A=8000, use=.5), cost20=dict(cushion_R=.10, basis='ADVERSE'),
               tranche20=dict(loss_fraction=.25, reads=2), agg20=dict(arm_R=1., keep=.5))

AXES = {
    201: dict(allowance=[4000, 8000], use=[.25, .5, 1.], profile=['INITIAL_ONLY', 'STAGED']),
    202: dict(first_arm_R=[.25, .5, 1.], proof=['GAIN', 'PROGRESS', 'BREAK']),
    203: dict(cushion_R=[0., .10, .25], basis=['ORDINARY', 'ADVERSE']),
    204: dict(loss_fraction=[.10, .25, .40], reads=[1, 2]),
    205: dict(initial_size=['ONE', 'FIT2500'], add_size=['ONE', 'HALF_UP', 'FIT2500']),
    206: dict(add_contract=['ORIGINAL', 'ATM', 'ATM_BEYOND'], add_cap=[2500, 5000]),
    207: dict(latest=[895, 900, 905], remaining=[4, 8]),
    208: dict(chase=[.04, .08], retry=['NONE', 'HOLD1', 'REPRICE1']),
    209: dict(arm_R=[1., 1.5], keep=[.25, .5, .75]),
    210: dict(controller=['LEGACY', 'HEADROOM'], cost=[False, True], tranche=[False, True], agg=[False, True]),
}
# Pre-registered geometry revision (before any run): every parent's hard flat is 15:14, so a 4- or
# 8-minute remaining-time buffer can never bind before a 14:55-15:05 latest time. Two extra cells
# at 15:10 make the remaining-time axis identifiable. Reported separately as EN207:r1.
R1_207 = dict(latest=[910], remaining=[4, 8])
CONTROLS = {201: ['LEGACY', 'WIDE', 'CONSTANT'], 202: ['NO_ADD', 'UPFRONT'], 203: ['NO_CHECK', 'NO_ADD'],
            204: ['NO_STOP', 'NO_ADD'], 205: ['NO_ADD', 'BASE'], 206: ['NO_ADD'], 207: ['BASE_CUTOFF', 'NO_ADD'],
            208: ['BASE', 'NO_ADD'], 209: ['NO_FLOOR', 'NO_ADD'], 210: ['NO_ADD']}
COMP = {201: 'LEGACY', 202: 'NO_ADD', 203: 'NO_CHECK', 204: 'NO_STOP', 205: 'NO_ADD', 206: 'NO_ADD',
        207: 'BASE_CUTOFF', 208: 'BASE', 209: 'NO_FLOOR', 210: None}
MANAGEMENT = {202, 203, 204, 205, 206, 207, 208, 209, 210}   # support = activated changed states
ALLOCATION = {201}                                            # support = changed funded campaigns


def _cells(n, axes, prefix=''):
    order = list(axes)
    out = []
    for k, values in enumerate(product(*(axes[a] for a in order)), 1):
        out.append((f'EN{n}:{prefix}{k:04d}', dict(zip(order, values))))
    return out


def registry():
    out = []
    for n, axes in AXES.items():
        cells = _cells(n, axes) + (_cells(n, R1_207, 'r1:') if n == 207 else [])
        for cid, x in cells:
            comp = f'EN210:0001' if n == 210 else cid + ':' + COMP[n]
            c = Config(cid, n, x, comparator=comp)
            out.append(c)
            for ctl in CONTROLS[n]:
                out.append(replace(c, id=cid + ':' + ctl, control=ctl, kind='CONTROL', comparator=''))
    for name in ('BASE', 'NO_ADD', 'UPFRONT'):
        out.append(Config('REF20:' + name, 0, {}, control=name, kind='REFERENCE'))
    assert sum(c.kind == 'CELL' for c in out) == 81 and len({c.id for c in out}) == len(out)
    return out


def base():
    return dict(F17.settings(_REG17[BASE_ID]), **OFF)


def settings(c):
    if c.family and c.family < 201:
        return F17.settings(c)
    f, x, z = c.family, c.x, c.control
    p = base()
    if z == 'NO_ADD':
        p['add'] = False
    if z == 'UPFRONT':
        p.update(add=False, initial_cap=7500)
    if f == 0:
        pass
    elif f == 201:
        if x['profile'] == 'INITIAL_ONLY':
            p.update(add=False, initial_cap=7500)
        A, use = x['allowance'], x['use']
        p['risk20'] = (None if z == 'LEGACY' else dict(kind='WIDE', A=A) if z == 'WIDE'
                       else dict(kind='CONSTANT', A=A, use=use) if z == 'CONSTANT' else dict(kind='HEADROOM', A=A, use=use))
        if p['risk20'] and p['risk20']['kind'] == 'WIDE' and A == 4000:
            p['risk20'] = None   # declared alias: legacy steps already scale to a 4,000 halt
    elif f == 202:
        p['first_arm_R'] = x['first_arm_R']
        if x['proof'] == 'GAIN':
            p['time_add'] = True          # exactly the round-17 TIME_ADD semantics (proof skipped)
        else:
            p['proof'] = 'PRICE_NET' if x['proof'] == 'PROGRESS' else 'PRICE_NET_BREAK'
    elif f == 203:
        if z != 'NO_CHECK':
            p['cost20'] = dict(cushion_R=x['cushion_R'], basis=x['basis'])
    elif f == 204:
        if z != 'NO_STOP':
            p['tranche20'] = dict(loss_fraction=x['loss_fraction'], reads=x['reads'])
    elif f == 205:
        if z != 'BASE':
            p['initial_lots20'] = 'ONE' if x['initial_size'] == 'ONE' else 'FIT'
            p['add_lots20'] = {'ONE': 'ONE', 'HALF_UP': 'HALF_UP', 'FIT2500': 'FIT'}[x['add_size']]
    elif f == 206:
        p['add_cap'] = x['add_cap']
        p['add_contract'] = 'SAME' if x['add_contract'] == 'ORIGINAL' else x['add_contract']
    elif f == 207:
        if z != 'BASE_CUTOFF':
            p['cutoff20'] = dict(latest=x['latest'], remaining=x['remaining'])
    elif f == 208:
        if z != 'BASE':
            p['chase20'] = x['chase']
            p['retry20'] = x['retry']
    elif f == 209:
        if z != 'NO_FLOOR':
            p['agg20'] = dict(arm_R=x['arm_R'], keep=x['keep'])
    elif f == 210:
        if x['controller'] == 'HEADROOM':
            p['risk20'] = dict(CENTRAL['risk20'])
        for key, name in (('cost', 'cost20'), ('tranche', 'tranche20'), ('agg', 'agg20')):
            if x[key]:
                p[name] = dict(CENTRAL[name])
    if p.get('chase20') == .08:
        p['chase20'] = None             # 8% is the parent's own chase: declared alias of OFF
    if not p['add']:
        # Addition-only keys cannot act without additions: normalise so declared aliases share one
        # cache identity. The aggregate floor (agg20) and allocation keys still act on the core.
        b = base()
        for k in ('first_arm_R', 'add_cap', 'proof', 'gain_fraction', 'add_contract', 'proof_reads', 'late_add',
                  'time_add', 'add_lots20', 'cost20', 'tranche20', 'chase20', 'retry20', 'cutoff20'):
            p[k] = b[k]
    return p


def signature(c):
    return json.dumps(settings(c), sort_keys=True, separators=(',', ':'))


def bind(c):
    return F17.bind(c)

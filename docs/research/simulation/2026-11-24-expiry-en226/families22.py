"""EN226-EN240 finite registry, matched controls and effective settings (round 22).

Parent book P21 = EN202:0001 (round 20): LEASE admissions, initial cap 2,500, gain-only additions at 0.25R
then 0.5R of immutable original-core net, at most two adds of up to 2,500, 10,000 day ceiling and one third
of spendable cash, 50% sweep. Every round-22 key defaults OFF, so every round-21 configuration keeps its
exact round-21 settings (parity against the archived round-21 ledgers before the freeze).

Entry-only families (EN227-EN233) use the fixed template: the parent's NIFTY EARLY rule / SENSEX CROSS rule
with the admission window 13:00-15:00, NO additions, contract by the original data18 picker at 2,500 unless
the family declares otherwise. EN236 / EN237 need recorded quote packets on scored sessions: none exist
(packets21.json), so they are registered NOT_TESTABLE with no money cells (12 of the 97 proposals).
"""
from itertools import product
import json
import round22  # noqa: F401
import families17 as F17
import families21 as F21

Config = F17.Config
OFF = dict(_v22=True, entry22=None, pick22=None, exit22=None, addsize22=None, stream22=None, warmup22=None)
CENTRAL227 = dict(kind='CUSUM', h=3, k=.25)
NOT_TESTABLE = {236: 6, 237: 6}

AXES = {
    226: dict(cap=[1250, 2500, 5000], picker=['ORIGINAL', 'NEAREST_ATM']),
    227: dict(h=[2, 3, 4], k=[.10, .25]),
    228: dict(n=[1, 2], ext=[.5, 1., 2.]),
    229: dict(s=[2, 3, 4], m=[1, 2]),
    230: dict(theta=[1, 2, 3], target=['MID', 'DC']),
    231: dict(rep=['LEVEL', 'CHANGE'], stance=['AGREE', 'OPPOSE'], W=[3, 10]),
    232: dict(cap=[2500, 5000], rank=['NEAREST_ATM', 'COST', 'RESPONSE']),
    233: dict(H=[3, 6, 12], lam=[1., 10.]),
    234: dict(H=[1, 3, 6], margin=['ZERO', 'FEE']),
    235: dict(W=[3, 6], p=[.5, 1., 2.]),
    238: dict(release=[840, 870, 895], reserve=[1250, 2500]),
    239: dict(b=[.25, .40, .55], w=[.05, .10, .15]),
    240: dict(contract=['ORIGINAL', 'RESPONSE'], adds=['FLAT', 'CONTEXT'], exit=['TEMPLATE', 'HOLD']),
}
CONTROLS = {226: ['ONE_LOT'], 227: ['OPPOSITE', 'RANDOM', 'MOMENTUM'], 228: ['FIRST', 'DELAY'],
            229: ['CONTINUATION', 'PULLBACK', 'RANDOM'], 230: ['NOCOST', 'RAW'], 231: ['UNCENTERED', 'E03'],
            232: ['ONE_LOT', 'RANDOM'], 233: ['MEAN_ONLY', 'SIGN_ONLY'], 234: ['UNCOND', 'P21'], 235: ['MATCHED', 'RANDOM'],
            238: [], 239: [], 240: []}
CENTRAL = {227: dict(h=3, k=.25), 228: dict(n=1, ext=1.), 229: dict(s=3, m=1), 230: dict(theta=2, target='MID')}
REFS = ('P21', 'NO_ADD', 'NATIVE', 'EN187', 'PARENT_FIXED')
SHARED = ['CTRL22:UNION231', 'CTRL22:UNION231_E03', 'CTRL22:ORIGINAL5000',
          *[f'CTRL22:FIXED233_H{h}' for h in (3, 6, 12)], *[f'CTRL22:UNCOND233_H{h}' for h in (3, 6, 12)],
          'CTRL22:TEMPLATE234', *[f'CTRL22:FIXED234_H{h}' for h in (3, 6, 12)], 'CTRL22:NOADD_WARM',
          'CTRL22:UNRESERVED238', 'CTRL22:UNION239', 'CTRL22:MIX239', *[f'CTRL22:NOHYST239_b{b}' for b in (.25, .40, .55)],
          'CTRL22:EN227_WARM', 'CTRL22:EN230_CENTRAL',
          *[f'CTRL22:H{h}_{f}' for f in (227, 228, 229, 230) for h in (3, 6, 12)]]
SUPPORT = {226: 'ENTRY', 227: 'ENTRY', 228: 'ENTRY', 229: 'ENTRY', 230: 'ENTRY', 231: 'ENTRY', 232: 'ENTRY', 233: 'ENTRY',
           234: 'MANAGEMENT', 235: 'MANAGEMENT', 238: 'ALLOCATION', 239: 'ENTRY', 240: 'ENTRY'}
LEARNED = {233, 234, 240}        # chronological 60-session warmup; SENSEX is support-limited (3 test sessions)
OI = {231}                       # SENSEX has no OI: NOT_TESTABLE there


def _cells(n, axes):
    order = list(axes)
    return [(f'EN{n}:{k:04d}', dict(zip(order, v))) for k, v in enumerate(product(*(axes[a] for a in order)), 1)]


def find(n, x):
    return next(cid for cid, y in _cells(n, AXES[n]) if y == x)


def comparator(n, cid, x):
    if n == 226: return 'REF22:NO_ADD'
    if n in (227, 228, 229, 230): return 'REF22:PARENT_FIXED'
    if n == 231: return 'CTRL22:UNION231'
    if n == 232: return find(227, CENTRAL[227]) if x['cap'] == 2500 else 'CTRL22:ORIGINAL5000'
    if n == 233: return f"CTRL22:FIXED233_H{x['H']}"
    if n == 234: return 'CTRL22:TEMPLATE234'
    if n in (235, 238): return 'REF22:P21'
    if n == 239: return 'CTRL22:UNION239'
    if n == 240:
        base = dict(contract='ORIGINAL', adds='FLAT', exit='TEMPLATE')
        return 'CTRL22:EN227_WARM' if x == base else find(240, base)
    raise KeyError(n)


def registry():
    out = []
    for n in sorted(AXES):
        for cid, x in _cells(n, AXES[n]):
            out.append(Config(cid, n, x, comparator=comparator(n, cid, x)))
            for ctl in CONTROLS[n]:
                out.append(Config(cid + ':' + ctl, n, x, control=ctl, kind='CONTROL'))
    for name in SHARED:
        out.append(Config(name, 0, {}, control=name.split(':', 1)[1], kind='CONTROL'))
    for name in REFS:
        out.append(Config('REF22:' + name, 0, {}, control=name, kind='REFERENCE'))
    assert sum(c.kind == 'CELL' for c in out) == 85 and len({c.id for c in out}) == len(out)
    return out


def parent():
    return dict(F21.parent(), **OFF)


def no_add(p):
    """Addition-only keys cannot act without additions: normalise them to the parent's (one cache identity)."""
    b = parent(); p['add'] = False
    for k in ('first_arm_R', 'add_cap', 'proof', 'gain_fraction', 'add_contract', 'proof_reads', 'late_add', 'time_add',
              'add_lots20', 'cost20', 'tranche20', 'chase20', 'retry20', 'cutoff20', 'unit21', 'thesis21', 'tail21', 'addsize22'):
        p[k] = b[k]
    return p


def entry(e, **kw):
    """Entry-only book: template exit, no additions, original picker at 2,500 unless overridden."""
    p = no_add(parent()); p.update(entry22=dict(e), pick22='ORIGINAL'); p.update(kw)
    return p


def shared(name):
    if name == 'UNION231': return entry(dict(kind='UNION231', stratum='NEW'), warmup22=True)
    if name == 'UNION231_E03': return entry(dict(kind='UNION231', stratum='E03'), warmup22=True)
    if name == 'ORIGINAL5000': return entry(CENTRAL227, initial_cap=5000)
    if name.startswith('FIXED233_H'): return entry(dict(kind='FIXED233'), exit22=dict(kind='HORIZON', H=int(name[10:])), warmup22=True)
    if name.startswith('UNCOND233_H'):
        H = int(name[11:]); return entry(dict(kind='MODEL233', H=H, lam=10., rule='UNCOND'), exit22=dict(kind='HORIZON', H=H), warmup22=True)
    if name == 'TEMPLATE234': return entry(dict(kind='CAND233'), warmup22=True)
    if name.startswith('FIXED234_H'): return entry(dict(kind='CAND233'), exit22=dict(kind='HORIZON', H=int(name[10:])), warmup22=True)
    if name == 'NOADD_WARM': return entry(dict(kind='PARENT_CACHE'), warmup22=True, pick22=None)
    if name == 'UNRESERVED238':
        p = parent(); p.update(entry22=dict(kind='STREAMS'), pick22='ORIGINAL', stream22=dict(release=0, reserve=0)); return p
    if name == 'UNION239': return entry(dict(kind='UNION239'))
    if name == 'MIX239': return entry(dict(kind='UNION239'), initial_cap=1250)
    if name.startswith('NOHYST239_b'): return entry(dict(kind='ROUTER', b=float(name[11:]), w=0.))
    if name == 'EN227_WARM': return entry(CENTRAL227, warmup22=True)
    if name == 'EN230_CENTRAL': return entry(dict(kind='SWING', theta=2, target='MID', variant='GATED'))
    if name.startswith('H') and '_' in name:
        h, f = name[1:].split('_'); f = int(f)
        base = settings(Config(find(f, CENTRAL[f]), f, CENTRAL[f]))
        base['exit22'] = dict(kind='HORIZON', H=int(h)); return base
    raise KeyError(name)


def settings(c):
    f, x, z = c.family, c.x, c.control
    if f == 0 and c.kind == 'CONTROL': return shared(z)
    if f == 0:
        if z == 'P21': return parent()
        if z == 'NO_ADD': return no_add(parent())
        if z == 'NATIVE': return F21.settings(F21.Config('REF21:NATIVE', 0, {}, control='NATIVE', kind='REFERENCE'))
        if z == 'EN187': return F17.settings(F17.Config('EN187:0012', 187, {'initial_cap': 2500, 'first_arm_R': 0.5, 'add_cap': 2500, 'proof': 'PRICE_NET_BREAK'}, comparator='EN187:0012:NO_ADD'))
        if z == 'PARENT_FIXED': return entry(dict(kind='PARENT_FIXED'))
        raise KeyError(z)
    if f == 226:
        p = entry(dict(kind='PARENT'), initial_cap=x['cap'], pick22=x['picker'])
        if z == 'ONE_LOT': p['initial_lots20'] = 'ONE'
        return p
    if f == 227:
        e = dict(kind='CUSUM', h=x['h'], k=x['k'])
        if z in ('OPPOSITE', 'RANDOM'): e['side'] = z
        if z == 'MOMENTUM': e = dict(kind='MOMENTUM', h=x['h'], k=x['k'])
        return entry(e)
    if f == 228:
        return entry(dict(kind='BREAKOUT', n=x['n'], ext=x['ext'], variant={'FIRST': 'FIRST', 'DELAY': 'DELAY'}.get(z, 'ACCEPT')))
    if f == 229:
        return entry(dict(kind='REVERSAL', s=x['s'], m=x['m'], variant=z or 'REVERSAL'))
    if f == 230:
        return entry(dict(kind='SWING', theta=x['theta'], target=x['target'], variant=z or 'GATED'))
    if f == 231:
        return entry(dict(kind='OI', rep=x['rep'], stance=x['stance'], W=x['W'], center=z != 'UNCENTERED',
                          stratum='E03' if z == 'E03' else 'NEW'), warmup22=True)
    if f == 232:
        p = entry(CENTRAL227, initial_cap=x['cap'], pick22='RANDOM' if z == 'RANDOM' else x['rank'])
        if z == 'ONE_LOT': p['initial_lots20'] = 'ONE'
        return p
    if f == 233:
        rule = {'MEAN_ONLY': 'MEAN', 'SIGN_ONLY': 'SIGN'}.get(z, 'PENALIZED')
        return entry(dict(kind='MODEL233', H=x['H'], lam=x['lam'], rule=rule), exit22=dict(kind='HORIZON', H=x['H']), warmup22=True)
    if f == 234:
        e = dict(kind='PARENT_CACHE') if z == 'P21' else dict(kind='CAND233')
        hold = dict(kind='HOLD', H=x['H'], margin=x['margin'] == 'FEE', cap=20, rule='UNCOND' if z == 'UNCOND' else 'MODEL')
        p = entry(e, exit22=hold, warmup22=True)
        if z == 'P21': p['pick22'] = None
        return p
    if f == 235:
        p = parent()
        kind = {'MATCHED': 'MATCHED', 'RANDOM': 'RANDOM'}.get(z, 'CONTEXT')
        p['addsize22'] = dict(kind=kind, W=x['W'], p=x['p'], base=2500)
        return p
    if f == 238:
        p = parent(); p.update(entry22=dict(kind='STREAMS'), pick22='ORIGINAL', stream22=dict(release=x['release'], reserve=x['reserve']))
        return p
    if f == 239:
        return entry(dict(kind='ROUTER', b=x['b'], w=x['w']))
    if f == 240:
        p = parent(); p.update(entry22=dict(CENTRAL227), pick22=x['contract'], warmup22=True)
        if x['adds'] == 'CONTEXT': p['addsize22'] = dict(kind='CONTEXT', W=3, p=1., base=2500)
        if x['exit'] == 'HOLD': p['exit22'] = dict(kind='HOLD', H=3, margin=False, cap=20, rule='MODEL')
        return p
    raise KeyError(c.id)


def signature(c):
    return json.dumps(settings(c), sort_keys=True, separators=(',', ':'))


def bind(c):
    return F17.bind(c)

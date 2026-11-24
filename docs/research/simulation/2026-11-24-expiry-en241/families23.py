"""EN241-EN245 registry (round 23): the owner's five learning slots, designed from the round-22 results.

Round-22 lessons used (all exposed history, so these are development hypotheses, not confirmations):
  * raw impulse / breakout chasing loses and the opposite side loses less (minute impulses fade);
  * central impulses taken only in a persistent high-efficiency TREND state made money in 2023-2025 (EN239);
  * the parent's money comes from its own LATE-sleeve lease runner (NO_ADD +49.6k vs the fixed template +14.4k);
  * larger size scales the parent's winners but the legacy permanent Rs 4,000 drawdown halt stops the
    continuous book before them (EN226 cap 5,000 halted 2024-01-18, before 28 Mar 2024);
  * learned payoff / hold models, new contract pickers and context-weighted add sizes added nothing.

EN241  trend-gated impulse: boundary b {0.50, 0.55, 0.60} x exit {EARLY template, LATE lease runner}
EN242  scaled parent P21: initial cap {3,750; 5,000} x controller {LEGACY; PROTECTED F0 24,000 / 22,000, ratchet 0.25}
EN243  P21 + trend stream in one wallet: b {0.50, 0.55, 0.60} x reservation {first arrival; parent slot until 14:30 + 2,500}
EN244  fade impulses in low-efficiency states: ER_10 max {0.25, 0.35, 0.45} x exit {EARLY template, 6-minute horizon}
EN245  fixed successor: size {2,500 LEGACY; 3,750 PROTECTED 24,000} x trend stream {none; EARLY; LEASE}
"""
from itertools import product
import json
import round23  # noqa: F401
import families17 as F17
import families22 as F22

Config = F17.Config
PROTECTED = lambda F0: dict(kind='PROTECTED', F0=F0, ratchet=.25)
AXES = {
    241: dict(b=[.50, .55, .60], exit=['EARLY', 'LEASE']),
    242: dict(cap=[3750, 5000], controller=['LEGACY', 'PROTECTED24', 'PROTECTED22']),
    243: dict(b=[.50, .55, .60], reserve=['NONE', 'SLOT1430']),
    244: dict(cmax=[.25, .35, .45], exit=['EARLY', 'H6']),
    245: dict(size=['2500_LEGACY', '3750_PROTECTED'], stream=['NONE', 'EARLY', 'LEASE']),
}
CONTROLS = {241: ['OPPOSITE', 'RANDOM', 'UNGATED'], 242: ['NO_ADD'], 243: [], 244: ['CONTINUATION', 'RANDOM'], 245: []}
SUPPORT = {241: 'ENTRY', 242: 'ALLOCATION', 243: 'ALLOCATION', 244: 'ENTRY', 245: 'ALLOCATION'}
REFS = ('P21', 'NO_ADD', 'PARENT_FIXED', 'NATIVE')
SHARED = ['CTRL23:EN239_0008']          # replicate of the round-22 cell (parity of the dispatcher)
LEARNED, OI = set(), set()


def _cells(n, axes):
    order = list(axes)
    return [(f'EN{n}:{k:04d}', dict(zip(order, v))) for k, v in enumerate(product(*(axes[a] for a in order)), 1)]


def find(n, x): return next(cid for cid, y in _cells(n, AXES[n]) if y == x)


def comparator(n, x):
    return 'REF23:PARENT_FIXED' if n in (241, 244) else 'REF23:P21'


def registry():
    out = []
    for n in sorted(AXES):
        for cid, x in _cells(n, AXES[n]):
            out.append(Config(cid, n, x, comparator=comparator(n, x)))
            for ctl in CONTROLS[n]:
                out.append(Config(cid + ':' + ctl, n, x, control=ctl, kind='CONTROL'))
    for name in SHARED: out.append(Config(name, 0, {}, control=name.split(':', 1)[1], kind='CONTROL'))
    for name in REFS: out.append(Config('REF23:' + name, 0, {}, control=name, kind='REFERENCE'))
    assert sum(c.kind == 'CELL' for c in out) == 30 and len({c.id for c in out}) == len(out)
    return out


def size(p, cap, controller):
    p['initial_cap'] = cap
    if controller.startswith('PROTECTED'): p['risk21'] = PROTECTED(int(controller[9:]) * 1000)
    return p


def settings(c):
    f, x, z = c.family, c.x, c.control
    if f == 0:
        if z == 'EN239_0008': return F22.settings(F22.Config('EN239:0008', 239, dict(b=.55, w=.10)))
        return F22.settings(F22.Config('REF22:' + z, 0, {}, control=z, kind='REFERENCE'))
    if f == 241:
        e = dict(kind='UNGATED', exit=x['exit']) if z == 'UNGATED' else dict(kind='TREND', b=x['b'], exit=x['exit'])
        if z in ('OPPOSITE', 'RANDOM'): e['side'] = z
        return F22.entry(e)
    if f == 242:
        p = size(F22.parent(), x['cap'], x['controller'])
        return F22.no_add(p) if z == 'NO_ADD' else p
    if f == 243:
        p = F22.parent(); p.update(entry22=dict(kind='STREAMS23', b=x['b'], exit='EARLY'), pick22='ORIGINAL',
                                   stream22=dict(release=0, reserve=0) if x['reserve'] == 'NONE' else dict(release=870, reserve=2500))
        return p
    if f == 244:
        e = dict(kind='FADE', cmax=x['cmax'], side={'CONTINUATION': 'CONTINUATION', 'RANDOM': 'RANDOM'}.get(z, 'FADE'))
        return F22.entry(e, exit22=dict(kind='HORIZON', H=6) if x['exit'] == 'H6' else None)
    if f == 245:
        p = F22.parent()
        if x['size'] == '3750_PROTECTED': size(p, 3750, 'PROTECTED24')
        if x['stream'] != 'NONE':
            p.update(entry22=dict(kind='STREAMS23', b=.55, exit=x['stream']), pick22='ORIGINAL', stream22=dict(release=870, reserve=2500))
        return p
    raise KeyError(c.id)


def signature(c): return json.dumps(settings(c), sort_keys=True, separators=(',', ':'))


def bind(c): return F17.bind(c)

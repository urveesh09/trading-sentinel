"""EN274-EN278: the owner's five slots, designed from rounds 22-25 (30 parameter cells + controls + references).

Lesson carried in (round 25, EN266): refusing to pay more than ~2% over the decision ask improves the trend /
impulse streams (TL60 NIFTY +10.9k paired, family-max p=0.0015) but HURTS the parent (P21 entries, -8.4k), whose
winners include chased fills. Every slot below asks where that no-chase rule belongs and what it unlocks."""
from copy import deepcopy
from dataclasses import dataclass, asdict
from itertools import product
import json
import round26 as V
F23 = V.F23; F24 = V.F24; F25 = V.F25

AXES = {
    274: dict(stream_exit=['EARLY', 'LEASE'], cap=[.01, .02, .03]),     # no-chase stream inside the P21 portfolio
    275: dict(b=[.50, .55, .60], cap=[.01, .02]),                       # no-chase rescues looser trend gates?
    276: dict(W=[1, 3, 5], cap=[.01, .02]),                             # marketable retry inside the cap
    277: dict(add_chase=[.01, .02, .04], book=['P21', 'S60']),          # no-chase additions
    278: dict(cap0=[2500, 3750, 5000], controller=['LEGACY', 'PROTECTED22']),  # scale the cleaned portfolio
}
CENTRAL = {274: dict(stream_exit='EARLY', cap=.02), 275: dict(b=.55, cap=.02), 276: dict(W=3, cap=.02),
           277: dict(add_chase=.02, book='S60'), 278: dict(cap0=3750, controller='PROTECTED22')}
CONTROLS = {274: ['ALL_SCOPE'], 276: ['NO_RETRY'], 278: ['NO_LIMIT']}
REFS = ['S60', 'S60L', 'P21', 'TL50', 'TL55', 'TL60', 'EN266TL']


@dataclass(frozen=True)
class Config:
    id: str
    family: int
    x: dict
    control: str = ''
    kind: str = 'CELL'


def cells(n):
    ax = AXES[n]; ks = list(ax)
    return [(f'EN{n}:{i:04d}', dict(zip(ks, v))) for i, v in enumerate(product(*(ax[k] for k in ks)), 1)]


def find(n, x): return next(cid for cid, y in cells(n) if y == x)


def registry():
    out = []
    for n in AXES:
        for cid, x in cells(n):
            out.append(Config(cid, n, x))
            for ctl in CONTROLS.get(n, []): out.append(Config(cid + ':' + ctl, n, x, ctl, 'CONTROL'))
    out += [Config('REF26:' + r, 0, {}, r, 'REFERENCE') for r in REFS]
    assert sum(c.kind == 'CELL' for c in out) == 30 and len({c.id for c in out}) == len(out)
    return out


def s60(stream_exit='EARLY'):
    s = F23.settings(F23.Config('EN243:0006', 243, dict(b=.60, reserve='SLOT1430')))
    if stream_exit != 'EARLY': s['entry22'] = dict(s['entry22'], exit=stream_exit)
    return s


def tl(b): return F23.settings(F23.Config('x', 241, dict(b=b, exit='LEASE')))
def p21(): return F24.settings(F25.REG24['REF24:P21'])


def en266tl(): return next(c for c in F25.registry() if c.id == 'EN266:0001@TL60')


def settings(c):
    f, x, z = c.family, c.x, c.control
    if f == 0:
        if z == 'S60': return s60()
        if z == 'S60L': return s60('LEASE')
        if z == 'P21': return p21()
        if z.startswith('TL'): return tl(int(z[2:]) / 100)
        if z == 'EN266TL': return F25.settings(en266tl())
    if f == 274:
        s = s60(x['stream_exit']); s['limit26'] = dict(cap=x['cap'], scope='ALL' if z == 'ALL_SCOPE' else 'STREAM'); return s
    if f == 275:
        s = tl(x['b']); s['limit26'] = dict(cap=x['cap'], scope='ALL'); return s
    if f == 276:
        s = tl(.60); s['limit26'] = dict(cap=x['cap'], scope='ALL')
        if z != 'NO_RETRY': s['retry26'] = dict(W=x['W'], b=.60, w=.10)
        return s
    if f == 277:
        s = p21() if x['book'] == 'P21' else s60(); s['chase20'] = x['add_chase']; return s
    if f == 278:
        s = F23.size(s60(), x['cap0'], x['controller']); s['stream_cap24'] = 2500
        s['stream22'] = dict(s['stream22'], reserve=x['cap0'])
        if z != 'NO_LIMIT': s['limit26'] = dict(cap=.02, scope='STREAM')
        return s
    raise KeyError(c.id)


def signature(c): return json.dumps(settings(c), sort_keys=True, separators=(',', ':'), default=str)
def bind(c): return asdict(c)


def comparator(c):
    f, x = c.family, c.x
    if f == 274: return 'REF26:S60' if x['stream_exit'] == 'EARLY' else 'REF26:S60L'
    if f == 275: return f"REF26:TL{int(round(x['b'] * 100))}"
    if f == 276: return 'REF26:TL60'
    if f == 277: return 'REF26:' + x['book']
    if f == 278: return 'REF26:S60'
    return None


def controller_declared(c): return c.family == 278

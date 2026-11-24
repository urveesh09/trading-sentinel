"""EN261-EN273 registry: 77 primary + 16 conditional parameter cells, controls, bases, availability.

A Config names its family, parameter cell x, control (''=the cell itself), and BASE entry stream:
  B      EN251:0002 (index-only trend stream, 5 s source age) - native; on minute tapes a labelled analogue
  NO_ADD REF24:NO_ADD (P21 entries, no additions)           - minute analogue base
  TL60   REF24:TREND_LEASE60 (EN241:0006)                    - minute analogue base
  S60    REF24:STREAM60 (EN243:0006, P21 + strict trend stream) - EN269
No financial search happens here."""
from copy import deepcopy
from dataclasses import dataclass, asdict
from itertools import product
import json
import round25 as V
F24 = V.F24

BASE24 = {'B': 'EN251:0002', 'B8': 'EN251:0008', 'NO_ADD': 'REF24:NO_ADD', 'TL60': 'REF24:TREND_LEASE60',
          'S60': 'REF24:STREAM60', 'P21': 'REF24:P21', 'E246': 'EN246:0002', 'NATIVE': 'REF24:NATIVE'}
REG24 = {c.id: c for c in F24.registry()}

AXES = {
    261: dict(mode=['CANDLE', 'HYBRID', 'QUOTE'], arrival=[0, 1, 5]),
    262: dict(anchor=['FILL', 'DECISION'], uplift=[0., .05, .10]),
    263: dict(persist=[0, 2, 5], buffer=[0., .5, 1.]),
    264: dict(k=[.5, 1., 1.5], persist=[0, 5]),
    265: dict(renew=[2, 4, 8], hurdle=[0., .5]),
    266: dict(k=[.25, .5, 1.], cap=[.02, .04, .08]),
    267: dict(W=[5, 15, 30], band=[0., .25], fallback=['INDEX_ONLY', 'INDEX_OPTIONS']),
    268: dict(life=[5, 15, 30], reprice=['ORIGINAL_PRICE', 'WITHIN_CAP']),
    269: dict(policy=['CURRENT_MATCH', 'STORED_MATCH', 'EXPLICIT_SWITCH'], ttl=[60, 180]),
    270: dict(A=[False, True], B=[False, True], C=[False, True]),
    271: dict(retain=[.25, .5, .75], when=['ALWAYS_AFTER_ARM', 'ONLY_AFTER_DAMAGE']),
    272: dict(W=[30, 60], thr=[1., 2., 3.]),
    273: dict(arm=[.25, .5], confirm=['GAIN_ONLY', 'INDEX_PROGRESS']),
}
PRIMARY = range(261, 271)
CONDITIONAL = (271, 272, 273)
# EN270's fixed central components (registered before scoring, never a retrospective maximum).
CENTRAL270 = dict(A=dict(anchor='DECISION', uplift=.10), B=dict(persist=2, buffer=.5),
                  C=dict(W=5, band=.25, fallback='INDEX_OPTIONS'))
CENTRAL271_DAMAGE = dict(k=1., persist=5)          # EN271's fixed damage predicate (EN264 central)
CELL_CONTROLS = {
    261: ['ONE_LOT'], 263: ['FIXED_DELAY'], 264: ['LOSS_ONLY', 'SOFT_PROFIT_ONLY', 'STRUCTURE_ONLY'],
    266: ['FIXED_LOT'], 269: ['STREAM_ONLY'], 272: ['DIRECTIONAL_ONLY', 'COMMON_ONLY'],
}
MINUTE_BASES = ['NO_ADD', 'B', 'TL60']
NATIVE_DAYS = [('NIFTY', '2026-11-17'), ('SENSEX', '2026-11-19'), ('NIFTY', '2026-11-23')]


@dataclass(frozen=True)
class Config:
    id: str
    family: int
    x: dict
    control: str = ''
    kind: str = 'CELL'
    base: str = 'B'


def cells(n):
    ax = AXES[n]; ks = list(ax)
    return [(f'EN{n}:{i:04d}', dict(zip(ks, v))) for i, v in enumerate(product(*(ax[k] for k in ks)), 1)]


def find(n, x): return next(cid for cid, y in cells(n) if y == x)


def family_controls():
    """Controls that do not depend on a parameter cell (one per family / horizon)."""
    out = [(262, 'LOCK_OFF', {}), (264, 'PREMIUM_ONLY', dict(k=1., persist=0)), (264, 'PREMIUM_ONLY', dict(k=1., persist=5)),
           (264, 'FIXED_WAIT10', dict(k=1., persist=0))]
    for L in (2, 4, 8):
        for ctl in ('UNCONDITIONAL', 'JOINT', 'FIXED'): out.append((265, ctl, dict(renew=L, hurdle=0.)))
    for W, b in product((5, 15, 30), (0., .25)):
        for ctl in ('VETO_UNAVAILABLE', 'REQUIRE_AGREE', 'RANDOM_VETO'): out.append((267, ctl, dict(W=W, band=b, fallback='INDEX_ONLY')))
    out += [(267, 'COVERAGE_1S', dict(W=5, band=.25, fallback='INDEX_OPTIONS'))]
    out += [(268, 'NEW_COUNTER', dict(life=0, reprice='ORIGINAL_PRICE'))]
    out += [(268, 'FIXED_WAIT', dict(life=L, reprice='ORIGINAL_PRICE')) for L in (5, 15, 30)]
    out += [(269, 'OLD_STATE', dict(policy='STORED_MATCH', ttl=180)), (272, 'RANDOM_TIME', dict(W=60, thr=2.)),
            (273, 'UPFRONT_PLUS1', dict(arm=.25, confirm='GAIN_ONLY'))]
    return out


def bases_of(n):
    if n == 269: return ['S60']
    if n in (262, 264, 265, 266, 271, 272): return ['B'] + [b for b in MINUTE_BASES if b != 'B']
    if n == 273: return ['B', 'TL60']
    return ['B']


def registry():
    out = []
    for n in AXES:
        for base in bases_of(n):
            for cid, x in cells(n):
                out.append(Config(f'{cid}@{base}', n, x, '', 'CELL', base))
                for ctl in CELL_CONTROLS.get(n, []):
                    if n == 263 and ctl == 'FIXED_DELAY' and x['persist'] == 0: continue
                    out.append(Config(f'{cid}:{ctl}@{base}', n, x, ctl, 'CONTROL', base))
    for n, ctl, x in family_controls():
        for base in bases_of(n):
            tag = '_'.join(f'{k}{v}' for k, v in x.items())
            out.append(Config(f'EN{n}:C:{ctl}:{tag}@{base}', n, x, ctl, 'CONTROL', base))
    for name in ('B', 'B8', 'P21', 'NO_ADD', 'TL60', 'S60', 'E246', 'NATIVE'):
        out.append(Config(f'REF25:{name}', 0, {}, name, 'REFERENCE', name))
    ids = [c.id for c in out]; assert len(set(ids)) == len(ids)
    n_cells = sum(len(cells(n)) for n in AXES)
    assert n_cells == 93 and sum(len(cells(n)) for n in PRIMARY) == 77
    return out


def base_config(c): return REG24[BASE24[c.base]]


def availability(c, cohort):
    """cohort: NATIVE (a native day or the combined three-day account) or MINUTE_<und>."""
    f, x, z = c.family, c.x, c.control
    native = cohort.startswith('NATIVE')
    if f == 0:
        if c.base in ('B', 'B8', 'P21', 'NO_ADD', 'NATIVE'): return 'NATIVE_DEVELOPMENT' if native else ('MINUTE_EXACT' if c.base != 'B' and c.base != 'B8' else 'MINUTE_ANALOGUE_OF_B')
        if c.base in ('TL60', 'S60'): return 'NATIVE_BRIDGE' if native else 'MINUTE_EXACT'
        if c.base == 'E246': return 'NOT_RUN' if native else 'MINUTE_EXACT'
    if native:
        if c.base not in ('B', 'S60'): return 'NOT_RUN'
        if f == 270: return 'ELIGIBILITY_GATED'
        return 'NATIVE_DEVELOPMENT'
    # Minute cohorts.
    if c.base == 'S60': return 'MINUTE_EXACT' if f == 269 else 'NOT_RUN'
    if f in (261, 263, 267, 268, 270): return 'SUB_MINUTE_ONLY'
    if f == 264:
        ok = x['persist'] == 0 and (z in ('LOSS_ONLY', 'PREMIUM_ONLY'))
        return 'MINUTE_ANALOGUE' if ok else 'SUB_MINUTE_ONLY'
    if f == 272:
        if z == 'RANDOM_TIME': return 'SUB_MINUTE_ONLY'
        return 'MINUTE_ANALOGUE' if x['W'] == 60 else 'SUB_MINUTE_ONLY'
    if f == 271 and x['when'] == 'ONLY_AFTER_DAMAGE': return 'MINUTE_ANALOGUE'
    if f in (262, 265, 266, 271): return 'MINUTE_EXACT' if c.base != 'B' else 'MINUTE_ANALOGUE_OF_B'
    if f == 273: return 'MINUTE_ANALOGUE'
    return 'NOT_RUN'


def runnable(c, cohort): return not availability(c, cohort).startswith(('NOT_RUN', 'SUB_MINUTE', 'ELIGIBILITY'))


def settings(c):
    s = deepcopy(F24.settings(base_config(c)))
    if c.family == 0: return s
    f, x, z = c.family, dict(c.x), c.control
    if f == 270:
        comp = {}
        if x['A']: comp[262] = CENTRAL270['A']
        if x['B']: comp[263] = CENTRAL270['B']
        if x['C']: comp[267] = CENTRAL270['C']
        s['r25'] = dict(family=270, x=x, control=z, components={str(k): v for k, v in comp.items()})
        return s
    s['r25'] = dict(family=f, x=x, control=z, underlying='INDEX' if c.base == 'B' else 'FUTURES')
    if f == 271: s['r25']['damage'] = CENTRAL271_DAMAGE
    if f == 261 and z == 'ONE_LOT': s['lot_cap'] = 'ONE'
    if f == 273 and z == 'UPFRONT_PLUS1': s['upfront25'] = True
    return s


def components(s):
    """{family: x} of the active round-25 exit/entry components in settings s (EN270 expands)."""
    r = s.get('r25')
    if not r: return {}
    if r['family'] == 270: return {int(k): dict(v, control='') for k, v in r['components'].items()}
    return {r['family']: dict(r['x'], control=r['control'], **({'damage': r['damage']} if 'damage' in r else {}))}


def signature(c): return json.dumps(settings(c), sort_keys=True, separators=(',', ':'), default=str)
def bind(c): return asdict(c)


def comparator(c):
    """Matched control a cell must beat (identity of its own base unless declared)."""
    return f'REF25:{c.base}' if c.base != 'S60' else 'REF25:S60'

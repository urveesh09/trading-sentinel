"""66 primary cells plus declared controls; no data/result-dependent registry."""
from dataclasses import dataclass, asdict
from copy import deepcopy
import json
import round30 as V

@dataclass(frozen=True)
class Config:
    id: str
    family: int
    x: dict
    control: str = ''
    kind: str = 'CELL'

GRID = V.read(V.PROPOSAL / 'family-grids30.json')
REFS = ['REF29:L', 'REF29:P', 'REF29:PROT2500', 'REF29:PROT5000', 'REF29:LV2_5000',
        'EN313:0008', 'EN302:0006', 'EN304:0004', 'EN305:0001', 'EN299:0005']

def registry():
    out = []
    for f in GRID['families']:
        for z in f['cells']:
            c = Config(z['id'], f['family'], z['parameters']); out.append(c)
            controls = []
            if 314 <= c.family <= 317: controls = ['RANDOM_SIDE', 'ONE_LOT', 'LEGACY']
            if c.family == 316: controls += ['RAW_PAIR', 'FULL_BASKET']
            if c.family == 317: controls += ['CONTINUATION']
            if c.family == 319: controls = ['NATIVE', 'LEGACY']
            if c.family in (322, 323): controls = ['SINGLE_CAPACITY', 'LEGACY'] if (c.family == 322 or c.x['deployment'] == 'AUXILIARY_TO_L') else ['LEGACY']
            out += [Config(c.id + ':' + k, c.family, c.x, k, 'CONTROL') for k in controls]
    out += [Config('REF30:' + k, 0, {}, k, 'REFERENCE') for k in REFS]
    return out

def previous(cid): return deepcopy(V.OLD.F.settings(V.OLD.REG[cid]))

def base(protected=True):
    s = previous('REF29:L')
    if protected: s['risk21'] = dict(kind='PROTECTED', F0=22000, ratchet=.25)
    else: s.pop('risk21', None)
    return s

def settings(c):
    if c.kind == 'REFERENCE': return previous(c.control)
    n, x, z = c.family, c.x, c.control
    meta = dict(id=c.id, family=n, x=dict(x), control=z)
    if n == 320:
        s = previous('EN299:0005' if x['concurrent_campaigns'] == 2 else 'EN299:0002')
        if x['controller'] == 'PROTECTED': s['risk21'] = dict(kind='PROTECTED', F0=22000, ratchet=.25)
        s['r30'] = meta; return s
    s = previous('EN313:0008') if n == 319 and x['parent'] == 'EN313:0008' else base()
    if z == 'LEGACY':
        s.pop('risk21', None)
        if s.get('r29'): s['r29'].pop('risk29', None)
    if 314 <= n <= 318 or n == 321:
        if n <= 318:
            s['campaign_limit24'] = 6  # two FILLED campaigns, separately checked; six absolute submissions retained
            meta['standalone'] = True
            if z == 'ONE_LOT': s['one_lot27'] = True
        if n == 321: s['initial_cap'] = x['initial_cap']
    if n == 319: meta['exit'] = 'NATIVE' if z == 'NATIVE' else x['exit']
    if n in (322, 323):
        multi = n == 322 or x['deployment'] == 'AUXILIARY_TO_L'
        if multi:
            s['campaign_limit24'] = 6
            s['stream22'] = dict(release=0, reserve=0)
            s['stream_cap24'] = 2500
            s['r29'] = dict(conc29=dict(total=1 if z == 'SINGLE_CAPACITY' else 2, per_stream=1, late_adds=True))
            meta['auxiliary'] = True
        else:
            s['campaign_limit24'] = 6; meta['standalone'] = True
        meta['exit'] = x['exit'] if n == 322 else ('FIRST_TRUE' if x['exit'] == 'FIRST_TRUE_319' else 'NATIVE')
    s['r30'] = meta
    return s

def available(c):
    if c.family == 318: return False, 'QUOTE_LIFECYCLE_REQUIRES_QUALIFYING_RECEIVED_PACKETS; separate coverage and order mechanics only'
    if c.family == 321 and c.x['contract_basis'] == 'DATED_VERIFIED': return False, 'NO_BOUND_POINT_IN_TIME_LOT_TICK_FEE_MASTER'
    return True, ''

def cohorts(c):
    if c.family == 320 or c.kind == 'REFERENCE' and c.control in ('REF29:L', 'REF29:P', 'REF29:LV2_5000', 'EN299:0005'):
        return ('NIFTY', 'SENSEX', 'BOTH')
    return ('NIFTY', 'SENSEX')

def comparator(c):
    if c.family == 320:
        x=c.x;off=4 if x['controller']=='PROTECTED' else 0
        if x['concurrent_campaigns']==2:return f"EN320:{off+1+(x['quota']=='FIXED_ALL_DAY'):04d}"
        if x['quota']=='FIXED_ALL_DAY':return f'EN320:{off+1:04d}'
        return 'EN320:0001' if off else 'REF30:REF29:LV2_5000'
    if c.family == 319 and c.x['parent'] == 'EN313:0008': return 'REF30:EN302:0006' if c.control=='LEGACY' else 'REF30:EN313:0008'
    if c.family == 321: return 'REF30:REF29:PROT' + str(c.x['initial_cap'])
    if c.control=='LEGACY':return 'REF30:REF29:L'
    return 'REF30:REF29:PROT2500'

def signature(c): return json.dumps(settings(c), sort_keys=True, separators=(',', ':'), default=str)

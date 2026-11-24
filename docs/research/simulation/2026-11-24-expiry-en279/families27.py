"""99 proposed cells plus prospective named controls; no result-based selection."""
from copy import deepcopy
from dataclasses import dataclass,asdict
import json
import round27 as V
GRID=V.read(V.HERE.parent/'2026-11-24-expiry-en279-proposal/family-grids27.json')
AXES={f['family']:f for f in GRID['families']}
CONTROLS={279:['ONE_LOT','COMMON_RESERVE'],280:[],281:['CAP8','ONE_LOT','CAP8_ONE_LOT'],282:['MINUTE_WAIT'],
283:['CAP8','ONE_LOT','CAP8_ONE_LOT'],284:['NO_RESET'],285:[],286:['WAIT_FRESH'],287:['COST_ONLY','NO_RESIDUAL'],
288:['CAP8','ONE_LOT','CAP8_ONE_LOT','RANDOM_SIDE'],289:['RANDOM_VETO'],290:['TIME_ONLY','OPTION_ONLY'],
291:['ONE_LOT'],292:['NO_QUOTA'],293:['ONE_LOT']}
QUOTE_ONLY={280,285,286}

@dataclass(frozen=True)
class Config:
    id:str
    family:int
    x:dict
    control:str=''
    kind:str='CELL'

def registry():
    out=[]
    for f in GRID['families']:
        for c in f['cells']:
            out.append(Config(c['id'],f['family'],c['parameters']))
            for ctl in CONTROLS[f['family']]:out.append(Config(c['id']+':'+ctl,f['family'],c['parameters'],ctl,'CONTROL'))
    out.extend(Config('REF27:'+n,0,{},n,'REFERENCE') for n in ['L','T','P','S60','NATIVE','L_ONE','T_ONE'])
    return out

def settings(c):
    if c.family==0:
        if c.control.endswith('_ONE'):
            s=settings(Config(c.id,0,{},c.control[:-4],'REFERENCE'));s['lot_cap']='ONE';return s
        if c.control=='L':return V.F26.settings(V.Q26.reg()['EN275:0005'])
        if c.control=='T':return V.F26.tl(.60)
        if c.control=='P':return V.F26.p21()
        if c.control=='S60':return V.F26.s60()
        return V.V.F25.settings(V.V.F25.Config('REF25:NATIVE',0,{},kind='REFERENCE',base='NATIVE'))
    s=deepcopy(V.F26.s60() if c.family==292 else V.F26.settings(V.Q26.reg()['EN275:0005']))
    s['r27']=asdict(c)
    if c.family==281:s['entry22']['b']=c.x['gate']
    if c.control.startswith('CAP8'):s.pop('limit26',None)
    if c.family==292:
        s['limit26']=dict(cap=.01,scope='STREAM')
        s['stream22']=dict(release=0,reserve=0)
        s['campaign_limit24']=4 if c.x['slot_policy']=='OWNED_TWO_EACH' else 2
    if c.family==293:s['initial_cap']=c.x['initial_reservation_cap']
    if c.control.endswith('ONE_LOT'):s['one_lot27']=True
    return s

def comparator(c):return 'REF27:S60' if c.family==292 else 'REF27:L_ONE' if c.control.endswith('ONE_LOT') else 'REF27:L'
def signature(c):return json.dumps(settings(c),sort_keys=True,separators=(',',':'),default=str)
def central(n):return next(c for c in registry() if c.family==n and c.kind=='CELL' and c.x==AXES[n]['central'])
def feasible(c,scope):
    if c.family in QUOTE_ONLY:return False,'QUOTE_ONLY: no inherited TL60 opportunity on exported depth day'
    if c.family==279 and c.x['fill_model']=='ARRIVAL_DEPTH':return False,'No qualifying L campaign on exported quote day'
    if c.family==282 and scope=='MINUTE':return False,'Sub-minute clock unavailable on minute bars'
    return True,''

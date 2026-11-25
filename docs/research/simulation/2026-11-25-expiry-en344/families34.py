"""Finite proposal grid and named matched controls. No outcome-driven selection."""
from dataclasses import dataclass
from copy import deepcopy
import json
import round34 as R

@dataclass(frozen=True)
class Config:
    id:str
    family:int
    x:dict
    context:str='DEFAULT'
    control:str=''
    kind:str='CELL'


def registry():
    out=[]
    for f in R.read(R.PROPOSAL/'grids34.json')['families']:
        for z in f['primary_cells']:
            for ctx in f['contexts']:
                cid=z['id']+('~'+ctx if ctx in ('B','MG') else '')
                out.append(Config(cid,int(f['family'][2:]),z['parameters'],ctx))
    out += [Config('REF34:'+name,0,{},name,kind='REFERENCE') for name in ('B','MG','S15','C10','L','P21')]
    # Control profiles are fixed before counting,never selected by financial output.
    controls={344:['UNGATED','RANDOM_SIDE','ONE_LOT','COMMON_FRESH'],345:['STATIC_LIMIT'],
        346:['IMMEDIATE','RANDOM_SIDE'],347:['NO_COST','RANDOM_SIDE'],348:['CONTINUE','NO_COST','RANDOM_SIDE'],
        349:['NO_CONCENTRATION','NO_COST','RANDOM_SIDE'],350:['NO_COMMON','DIRECTIONAL_ONLY','RANDOM_VETO'],
        351:['TEN_ONLY','THIRTY_ONLY','ONE_LOT','FULL'],352:['NATIVE','HOLD_ONLY'],353:['NO_GIVEBACK','GIVEBACK_ONLY','NATIVE'],
        354:['LOSS_ONLY','NO_MODELS'],355:['NO_RELOAD','ONE_LOT'],356:['IDLE'],357:['IDLE'],358:['IDLE','ONE_LOT']}
    grid=R.read(R.PROPOSAL/'grids34.json')['families']
    for f in grid:
        n=int(f['family'][2:]);base=f['primary_cells'][0]['parameters']
        # Same deadline controls for both validity periods.
        variants=[dict(base,validity_seconds=v) for v in (5,15)] if n==345 else [base]
        if n==351:variants=[dict(base,cost_hurdle=h) for h in (1.,1.5)]
        if n==356:variants=[dict(auxiliary=a,availability='RESERVED') for a in ('EC2','MG')]
        if n==358:variants=[dict(auxiliary_MG='ON',parent_exit='B',parent_A50_add='ON')]
        for ctl in controls[n]:
            for v,x in enumerate(variants):
                for ctx in f['contexts']:
                    out.append(Config(f'CTL34:{n}:{ctl}:{v}'+('~'+ctx if ctx in ('B','MG') else ''),n,dict(x),ctx,ctl,'CONTROL'))
    return {c.id:c for c in out}


REF={'B':'REF32:EN319:0007','MG':'EN342:0002','S15':'EN340:0001','C10':'CTL32:333:C10','L':'REF32:REF30:REF29:L','P21':'REF32:REF30:REF29:P'}


def old_config(name):
    cid=REF[name]
    return R.Q33.REG[cid] if cid in R.Q33.REG else R.Q32.REG[cid]


def _read_old_settings(name,native=False):
    c=old_config(name)
    if c.id in R.Q33.REG:return R.Q33.native_settings(c) if native else R.Q33.settings(c)
    return R.F32.native_settings(c) if native else R.F32.settings(c)


TEMPLATES={(name,native):_read_old_settings(name,native) for name in REF for native in (False,True)}


def old_settings(name,native=False):return deepcopy(TEMPLATES[name,native])


def composite(c):return c.family in (356,357) or c.family==358 and c.x.get('auxiliary_MG')=='ON'


def settings(c,native=False):
    if c.kind=='REFERENCE':return old_settings(c.context,native)
    base='MG' if c.context=='MG' else 'B'
    s=deepcopy(old_settings(base,native))
    new_source=c.family in (344,345,346,347,348,349,350,351)
    if new_source:
        s.pop('r25',None);s.get('r29',{}).pop('add29',None);s.get('r29',{}).pop('gate29',None)
        s['r30']['exit']='NATIVE';s['r32']=dict(family=0,x={},native=native,add=False) if native else {}
    if c.family==358:
        if c.x['parent_A50_add']=='OFF':s.pop('r25',None);s.get('r29',{}).pop('add29',None);s.get('r32',{})['add']=False
    if native:
        s['study24']=dict(family=0,x=dict(poll=1))
    old_limit=s.get('campaign_limit24',2)
    s['r34']=dict(family=c.family,x=dict(c.x),context=c.context,control=c.control,id=c.id,parent_attempt_limit=old_limit)
    if new_source or c.family in (355,356,357) or c.family==358 and c.x['auxiliary_MG']=='ON':s['campaign_limit24']=6
    if c.control=='ONE_LOT':s['initial_lots20']='ONE'
    return s


def minute_supported(c):
    if c.kind=='REFERENCE':return c.context not in ('MG','S15')
    return c.family not in (345,352,353,358) and not(c.family==356 and c.x['auxiliary']=='MG')


def controllers(c):return ('PRIMARY','LEGACY') if c.family in (351,355,356,357,358) or c.id=='EN344:0004' or c.kind=='REFERENCE' and c.context=='B' else ('PRIMARY',)
def signature(s):return json.dumps(s,sort_keys=True,separators=(',',':'),default=str)

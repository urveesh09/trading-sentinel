"""Frozen-grid family and control bindings, never selected from outcomes."""
from dataclasses import dataclass,asdict,replace
from functools import lru_cache
import itertools,json
import round13
import families12 as OLD

@dataclass
class Config:
    id:str
    family:str
    settings:dict
    base:str='S'
    kind:str='CELL'
    comparator:str='REF:S'

def registry():
    spec=json.loads((round13.HERE/'families13-proposed.json').read_text());out=[]
    extra={
        'EN156':{'base':['S','T'],'net_goal':[.25,.5,.75,1.]},
        'EN157':{'base':['S','T'],'look':[5,10],'stat':['MIN','MEDIAN']},
        'EN158':{'base':['S','T'],'extra_friction':[0,.5,1.]},
        'EN159':{'base':['S','T'],'retry':['FIRST_ONLY','DENY_AFTER_PROFIT','STOP_RECLAIM']},
        'EN160':{'profile':['BANK12','THESIS','TRANSMISSION','STALL','COMBINED'],'lots':['ONE','NATIVE']}}
    grids=[(f['id'],f['axes']) for f in spec['families']]+list(extra.items())
    for fam,axes in grids:
        for n,vals in enumerate(itertools.product(*axes.values()),1):
            x=dict(zip(axes,vals));base=x.pop('base','B1' if fam=='EN160' else 'S')
            c=Config(f'{fam}:{n:04}',fam,x,base,comparator='REF:'+('B1BANK' if fam=='EN160' else base));out.append(c)
            def ctl(name,**kw):out.append(replace(c,id=c.id+':'+name,kind='CONTROL',settings=dict(x,**kw)))
            if fam=='EN146':
                for pick in ('LEGACY','NEAREST','ONE','ROOM_LEGACY'):ctl(pick.lower(),selector_control=pick)
            elif fam=='EN148':
                ctl('steps',risk_control='STEPS')
                for z in (.25,.5,.75,1.):ctl('static'+str(z),risk_control='STATIC',fraction=z)
            elif fam=='EN149':
                ctl('premium',progress_control='PREMIUM');ctl('exit8',manage_control='EXIT8');ctl('no_retry',retry_control='FIRST_ONLY')
            elif fam=='EN151':
                for mode in ('NATIVE','LEVEL','NO_FUTURE','RANDOM'):ctl(mode.lower(),oi_control=mode)
            elif fam=='EN152':
                for mode in ('NATIVE','LOSS','RESIDUAL','UNDERLYING','RANDOM'):ctl(mode.lower(),transmission_control=mode)
            elif fam=='EN153':
                for mode in ('NATIVE','FIXED_PROFIT','EFFICIENCY'):ctl(mode.lower(),stall_control=mode)
            elif fam=='EN155':
                for mask in ('000','001','010','100'):ctl('mask'+mask,nonempty_components=mask)
            elif fam=='EN156':ctl('native',manage_control='NATIVE');ctl('premium',net_control='PREMIUM')
            elif fam=='EN157':ctl('native',size_control='NATIVE');ctl('one',size_control='ONE')
            elif fam=='EN158':ctl('native',limit_control='NATIVE')
            elif fam=='EN159':ctl('native',retry_control='NATIVE')
            elif fam=='EN160':ctl('bank12',profile='BANK12');ctl('literal_native',profile='LITERAL_NATIVE')
    for b in ('S','T','B0','B1','B1BANK','E032_native','EN55_native'):out.append(Config('REF:'+b,'REF',{},b,'REFERENCE','REF:'+b))
    assert sum(c.kind=='CELL' for c in out)==162
    assert len(out)==len({c.id for c in out})
    return out

@lru_cache(None)
def base_rule(base):
    name='B1' if base=='B1BANK' else base
    r=OLD.config_rule(OLD.Config('ANCHOR','REF',{},name,'REFERENCE'))
    return replace(r,target=1.,hold=12,split=False) if base=='B1BANK' else r

def rule(c):
    r=base_rule('B1BANK' if c.family=='EN160' else c.base)
    if c.family=='EN160':
        if c.settings['profile']=='LITERAL_NATIVE':r=base_rule('B1')
        r=replace(r,max_lots=1 if c.settings['lots']=='ONE' else 3)
    if c.settings.get('manage_control')=='EXIT8':r=replace(r,hold=8)
    return r

def gate(c,u):
    if c.family in ('EN147','EN150'):return 'SOURCE_GATED: fewer than20 synchronized expiry tapes with candidate discovery and verified volume units'
    if c.family=='EN154':return 'SOURCE_GATED: dated constituent weights and synchronized stock/future/option packets absent'
    if u.startswith('SENSEX') and c.base not in ('B1','B1BANK','E032_native','EN55_native'):return 'OI_UNAVAILABLE'
    return None

def fingerprint(c):return json.dumps(dict(family=c.family,settings=c.settings,base=c.base),sort_keys=True)
def binding(c):return asdict(c)

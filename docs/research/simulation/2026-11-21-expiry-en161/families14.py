from dataclasses import dataclass,asdict,replace
from functools import lru_cache
import itertools,json
import round14 as V
import run13 as OLD

@dataclass
class Config:
    id:str
    family:str
    settings:dict
    base:str='N'
    kind:str='CELL'
    comparator:str='REF:N'

def registry():
    spec=json.loads((V.AUDIT/'family-grid.json').read_text());out=[]
    controls={161:('BANK','LONG','ORIGINAL'),162:('SHARED','LATE_ONLY','EARLY_ONLY','EQUAL'),163:('BANK','LONG','PREMIUM','PEAK'),164:('NATIVE','ONE','HALF','QUARTER','STOP_ONLY'),165:('FUTURE','RANDOM','RANDOM_TIME','UNADJUSTED','NATIVE_EXITS'),166:('NO_PREMIUM','NATIVE_DIRECTION','RANDOM_STRIKE'),167:('ONE','NATIVE_SIZE'),168:('BANK','CONTINUE','PERMUTED'),169:('BANK','KEEP','SAME_STRIKE')}
    comparisons={163:'N_ONE',164:'N',165:'N_EARLY_ONE',166:'N_ONE',167:'N_RISK450',168:'N_ONE_BANK',169:'N_ONE_BANK',170:'N_EARLY'}
    for fam in spec['families']:
        name=fam['id'];n=int(name[2:]);axes=fam['axes']
        for z,vals in enumerate(itertools.product(*axes.values()),1):
            x=dict(zip(axes,vals));c=Config(f'{name}:{z:04}',name,x,comparator='REF:'+comparisons.get(n,'N'));out.append(c)
            for ctl in controls.get(n,()):out.append(replace(c,id=c.id+':'+ctl,kind='CONTROL',settings=dict(x,control=ctl)))
    for b in ('N','N_EARLY','N_ONE','N_ONE_BANK','N_EARLY_ONE','N_RISK450','S','T','B1','E032_native','EN55_native'):
        out.append(Config('REF:'+b,'REF',{},b,'REFERENCE','REF:'+b))
    assert sum(c.kind=='CELL' for c in out)==80
    assert len(out)==len({c.id for c in out})
    return out

@lru_cache(None)
def native():
    c=next(c for c in OLD.F.registry() if c.id=='REF:E032_native')
    return OLD.E.rule11(OLD.native_rule(c),put_mult=1.,call_mult=1.,max_lots=3,day_budget=2500.,max_intents=2,max_parents=2,room_mode='loss',size_k=1.)

def rule(c):
    if c.base in ('S','T','B1'):return OLD.F.base_rule(c.base)
    r=native();x=c.settings;f=c.family;ctl=x.get('control','')
    if c.base in ('N_ONE','N_ONE_BANK','N_EARLY_ONE') or f in ('EN163','EN165','EN166','EN168','EN169'):r=replace(r,max_lots=1)
    if c.base in ('N_EARLY','N_EARLY_ONE') or f in ('EN165','EN170'):r=replace(r,end=870)
    if c.base in ('N_ONE_BANK','N_EARLY_ONE'):r=replace(r,split=False)
    if f=='EN165':r=replace(r,target=1.,hold=12,split=False)
    if f=='EN166':r=replace(r,target=1.,hold=x['hold'],split=False)
    if f=='EN167':r=replace(r,stop=x['premium_stop'],target=x['cashout_target']-1.,hold=x['hold'],split=False)
    if f in ('EN163','EN168','EN169'):r=replace(r,split=False)
    if f=='EN164' and ctl=='ONE':r=replace(r,max_lots=1)
    if f=='EN167' and ctl=='ONE':r=replace(r,max_lots=1)
    return r

def gate(c,u):
    if c.base in ('S','T') and u!='NIFTY':return 'OI_UNAVAILABLE'
    if c.family=='EN162' and u!='NIFTY':return 'OI_UNAVAILABLE: early S sleeve'
    return None

def fingerprint(c):
    x=dict(c.settings);f=c.family;b=c.base;ctl=x.get('control','')
    if f=='EN161' and ctl=='BANK':x={'trigger_multiple':x['trigger_multiple'],'control':ctl}
    if f=='EN163' and ctl=='LONG':x={'maximum_age':x['maximum_age'],'control':ctl}
    if f=='EN164' and ctl in ('NATIVE','ONE'):f='REF';b='N' if ctl=='NATIVE' else 'N_ONE';x={}
    return json.dumps(dict(family=f,settings=x,base=b),sort_keys=True)

def binding(c):return asdict(c)

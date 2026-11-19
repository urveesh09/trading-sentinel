"""Bounded registry and literal controls; no outcome-dependent expansion."""
from dataclasses import dataclass,asdict,replace
from functools import lru_cache
from pathlib import Path
import itertools,json
import round12
import families11 as OLD

@dataclass
class Config:
    id:str
    family:str
    settings:dict
    base:str='S'
    kind:str='CELL'
    deployable:str='REF:S'

@lru_cache(None)
def anchor(name):
    ids={'S':'EN126:0002','T':'EN129:0011','B0':'REF:B0','B1':'REF:B1',
         'B2':'REF:B2','E032_native':'REF:E032_native','EN55_native':'REF:EN55_native'}
    return next(c for c in OLD.registry() if c.id==ids[name])

def registry():
    spec=json.loads((round12.HERE/'families12-proposed.json').read_text())
    out=[]
    for f in spec['families']:
        for n,v in enumerate(itertools.product(*f['axes'].values()),1):
            x=dict(zip(f['axes'],v)); b=x.pop('base','T' if f['id'] in ('EN136','EN139','EN145') else 'S')
            c=Config(f"{f['id']}:{n:04}",f['id'],x,b,deployable='REF:'+b);out.append(c)
            def ctl(tag,**kw):
                out.append(replace(c,id=c.id+':'+tag,kind='CONTROL',settings=dict(x,**kw)))
            if c.family=='EN136':
                ctl('no_oi',calls='NONE',puts='NONE');ctl('bank_all',management='BANK_ALL_100')
                ctl('calls_only',puts='NONE');ctl('puts_only',calls='NONE')
            elif c.family=='EN137':
                ctl('close_only',observation='MINUTE_CLOSE');ctl('fast_stop',fast_stop=True,fast_target=False)
                ctl('both_fast',fast_stop=True,fast_target=True)
            elif c.family=='EN138':
                ctl('bank_all',bank_all=True);ctl('old_half',old_half=True);ctl('no_floor',realized_floor_R=0)
            elif c.family=='EN139':
                for mode in ('LEVEL_ONLY','PRICE_ONLY','LAGGED','RANDOM','LEAVE_TRADE_STRIKE'):
                    ctl(mode.lower(),innovation_control=mode)
            elif c.family=='EN140':
                for mode in ('LEGACY_ONLY','NEAR_ONLY'):
                    ctl(mode.lower(),allocation=mode,no_reentry=True)
                ctl('one_child',basket_control='ONE_CHILD')
            elif c.family=='EN141':
                for mode in ('EXIT8','HOLD12','UNCONDITIONAL','RANDOM'):
                    ctl(mode.lower(),learn_control=mode)
            elif c.family=='EN142':
                ctl('native',persistence_seconds=0);ctl('instant',persistence_seconds=1,confirmation='PREMIUM_ONLY')
                ctl('no_future',confirmation='PREMIUM_ONLY')
            elif c.family=='EN143':ctl('immediate',deadline_seconds=0)
            elif c.family=='EN144':
                for mode in ('S','T','CASH','PRIOR_ONLY'):ctl(mode.lower(),controller_control=mode)
            elif c.family=='EN145':
                for mode in ('CASH','ORIGINAL','OPPOSITE','RANDOM','ORIGINAL_SAME_DELAY'):ctl(mode.lower(),side_control=mode)
    for b in ('S','T','B0','B1','E032_native','EN55_native'):
        out.append(Config('REF:'+b,'REF',{},b,'REFERENCE','REF:'+b))
    assert sum(c.kind=='CELL' for c in out)==124
    assert len({c.id for c in out})==len(out)
    return out

def config_rule(c):
    r=OLD.config_rule(anchor(c.base));x=c.settings;f=c.family
    if f=='EN136':
        runner=x['management']=='BOUNDED_RUNNER_100'
        r=replace(r,end=870,target=1.,hold=x['hold'],split=runner,
            mode11='NET_RUNNER' if runner else '',p11=(.85,4) if runner else ())
    elif f=='EN137':r=replace(r,target=x['target_pct']/100.,split=False,hold=12)
    elif f=='EN138':r=replace(r,target=x['target_pct']/100.,split=False,hold=12,mode11='')
    elif f in ('EN139','EN145'):r=replace(r,end=870,hold=12,split=False,target=1.,mode11='')
    elif f=='EN141':r=replace(r,hold=12,split=False)
    if x.get('override'):r=replace(r,**x['override'])
    return r

def binding(c):return asdict(c)

def source_gate(c,u):
    if c.family=='EN143':return 'PACKET_GATE: fewer than20 synchronized expiry packet sessions'
    if c.family=='EN136' and c.settings.get('calls')=='NONE' and c.settings.get('puts')=='NONE':return None
    if c.family=='EN139' and c.settings.get('innovation_control')=='PRICE_ONLY':return None
    if u=='SENSEX' and c.base not in ('B1','E032_native','EN55_native'):
        return 'OI_UNAVAILABLE: all new SENSEX minute option OI is zero; old capability false'
    return None

def fingerprint(c):
    if c.family=='REF':return 'REF:'+c.base
    return json.dumps(dict(family=c.family,base=c.base,settings=c.settings),sort_keys=True)

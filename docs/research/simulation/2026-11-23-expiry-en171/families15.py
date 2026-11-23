"""Finite policy families and named, matched controls; no scored selection."""
from dataclasses import dataclass,replace,asdict
import itertools,json
import round15 as V

@dataclass
class Config:
    id:str
    family:str
    settings:dict
    parent:str='AUTO'
    kind:str='CELL'
    comparator:str='REF:AUTO'

def registry():
    spec=json.loads((V.PROPOSAL/'family-grid.json').read_text());out=[]
    controls={171:('UNCONDITIONAL','ELIGIBLE_LONG','BANK_CHECKPOINT','PRICE_ONLY','CASH_ONLY'),
              172:('UNCONDITIONAL','STRUCTURE_ONLY'),173:('DELAY_ONLY','TIME_MATCHED','NO_PREMIUM','NO_ACCEPTANCE'),
              174:('ORIGINAL','NEAREST','CHEAPEST'),175:('NO_RETRY','NO_PROOF'),
              176:('EARLY_ONLY','LATE_ONLY'),177:('BANK','CONTINUE','DIRECTION_ONLY'),
              178:('TIME_ONLY','LOSS_ONLY','MOVE_ONLY'),179:('IMMEDIATE','LATENCY_ONLY','NO_QUEUE','UNRESTRICTED')}
    parent={171:'TAIL',172:'TAIL',173:'CROSS',174:'CROSS',176:'SHARED',177:'TAIL',180:'COMBINED'}
    for f in spec['families']:
        n=int(f['id'][2:]);axes=f['axes']
        for k,values in enumerate(itertools.product(*axes.values()),1):
            x=dict(zip(axes,values));c=Config(f"EN{n}:{k:04d}",f'EN{n}',x,parent.get(n,'AUTO'),comparator='REF:COMBINED' if n==180 else 'REF:SHARED' if n==176 else 'REF:CROSS' if n in (173,174) else 'REF:TAIL' if n in (171,172,177) else 'REF:AUTO')
            if n==176:c.comparator=c.id+':EARLY_ONLY'
            out.append(c)
            for ctl in controls.get(n,()):out.append(replace(c,id=c.id+':'+ctl,kind='CONTROL',settings=dict(x,control=ctl)))
            if n in (173,174):
                for seed in range(20261123,20261128):out.append(replace(c,id=c.id+':RANDOM'+str(seed),kind='CONTROL',settings=dict(x,control='RANDOM',seed=seed)))
            if n==177:
                for seed in range(20261123,20261128):out.append(replace(c,id=c.id+':PERMUTED'+str(seed),kind='CONTROL',settings=dict(x,control='PERMUTED',seed=seed)))
    for b in ('TAIL','CROSS','SHARED','COMBINED','AUTO','N','N_ONE','S','T','B1'):
        out.append(Config('REF:'+b,'REF',{},b,'REFERENCE','REF:'+b))
    assert sum(c.kind=='CELL' for c in out)==80 and len({c.id for c in out})==len(out)
    return out

def parent(c,t):
    b=c.parent
    if b=='AUTO':return 'TAIL' if t.und=='NIFTY' else 'CROSS'
    if b=='COMBINED':return 'SHARED' if t.und=='NIFTY' else 'CROSS'
    return b

def gate(c,u):
    if c.family=='EN179':return 'QUOTE_TRACK'
    if (c.family=='EN176' or c.parent in ('SHARED','S','T')) and u!='NIFTY':return 'OI_UNAVAILABLE'
    return None

def binding(c):return asdict(c)
def signature(c):
    x=dict(c.settings);f=c.family;b=c.parent;ctl=x.get('control','')
    if f=='EN174' and ctl=='ORIGINAL':return signature(Config('','REF',{},'CROSS'))
    if f=='EN175' and ctl=='NO_RETRY':return signature(Config('','REF',{},'AUTO'))
    if f=='EN173' and ctl=='DELAY_ONLY':x.pop('premium_proof',None)
    if f=='EN173' and ctl=='TIME_MATCHED':x.pop('control',None)
    if f=='EN172' and ctl=='STRUCTURE_ONLY':x.pop('peak_keep',None)
    if f=='EN175' and ctl=='NO_PROOF':x.pop('retry_proof',None)
    if f=='EN176' and ctl=='EARLY_ONLY':x.pop('late_permission',None)
    if f=='EN176' and ctl=='LATE_ONLY':x={'control':ctl,'late_permission':x['late_permission']}
    if f=='EN177' and ctl=='BANK':x={'control':ctl}
    return json.dumps([f,x,b],sort_keys=True,separators=(',',':'))

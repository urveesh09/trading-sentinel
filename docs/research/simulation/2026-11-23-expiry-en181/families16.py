from dataclasses import dataclass,replace,asdict
import itertools,json

@dataclass
class Config:
    id:str
    family:str
    settings:dict
    parent:str='AUTO'
    kind:str='CELL'
    comparator:str='REF:AUTO'

AXES={181:dict(minimum_net_R=[.1,.25,.5],extra_minutes=[4,8,16]),
      182:dict(banker=['S','T'],arm_R=[.5,1.],cap=[24,40]),
      183:dict(refresh=[15,30],rearm=['NEVER','CONFIRMED'],proof=['MONOTONE_2','NET_FRICTION_2']),
      184:dict(funding=['HALF_PROFIT','PROFIT','DAY_ROOM'],offset=[0,1],hold=[12,24]),
      185:dict(priority=['NIFTY','SENSEX'],banker=['S','T'],sensex=['CROSS','N_ONE'])}

def registry():
    out=[];controls={181:('NO_EXTRA','UNCONDITIONAL','NO_FLOOR','CENTRAL171'),182:('NATIVE','SIZE_NATIVE','FIXED_HOLD'),
                     183:('FIXED_1300','NO_REARM','NO_PREMIUM'),184:('BANK','NO_CONFIRM','SAME_STRIKE','KEEP'),185:('NIFTY_ONLY','SENSEX_ONLY')}
    for f,axes in AXES.items():
        for k,vals in enumerate(itertools.product(*axes.values()),1):
            x=dict(zip(axes,vals));cid=f'EN{f}:{k:04d}';comp='REF:TAIL' if f==181 else 'REF:'+x['banker']+'_ONE' if f==182 else 'REF:CROSS' if f==183 else cid+':BANK' if f==184 else cid+':NIFTY_ONLY'
            c=Config(cid,'EN'+str(f),x,comparator=comp);out.append(c)
            for ctl in controls[f]:out.append(replace(c,id=cid+':'+ctl,kind='CONTROL',settings=dict(x,control=ctl)))
            if f==183:
                for seed in range(20261123,20261128):out.append(replace(c,id=cid+':RANDOM'+str(seed),kind='CONTROL',settings=dict(x,control='RANDOM',seed=seed)))
    for b in ('TAIL','CROSS','N_ONE','S','T','S_ONE','T_ONE'):
        out.append(Config('REF:'+b,'REF',{},b,'REFERENCE','REF:'+b))
    assert sum(c.kind=='CELL' for c in out)==45 and len({c.id for c in out})==len(out)
    return out

def gate(c,u):
    if c.family=='EN185':return None if u=='BOTH' else 'PORTFOLIO_ONLY'
    if u=='BOTH':return 'SINGLE_INDEX_ONLY'
    if (c.family=='EN182' or c.parent in ('S','T','S_ONE','T_ONE')) and u!='NIFTY':return 'OI_UNAVAILABLE'
    return None

def binding(c):return asdict(c)
def signature(c):
    x=dict(c.settings);f=c.family;ctl=x.get('control','');b=c.parent
    if f=='EN181' and ctl=='NO_EXTRA':return signature(Config('','REF',{},'TAIL'))
    if f=='EN181' and ctl=='CENTRAL171':x={'control':ctl}
    if f=='EN181' and ctl=='UNCONDITIONAL':x.pop('minimum_net_R')
    if f=='EN182' and ctl=='NATIVE':return signature(Config('','REF',{},x['banker']+'_ONE'))
    if f=='EN182' and ctl=='SIZE_NATIVE':return signature(Config('','REF',{},x['banker']))
    if f=='EN182' and ctl=='FIXED_HOLD':x.pop('arm_R')
    if f=='EN183' and ctl=='FIXED_1300':return signature(Config('','REF',{},'CROSS'))
    if f=='EN183' and ctl=='NO_REARM':x.pop('rearm')
    if f=='EN183' and ctl=='NO_PREMIUM':x.pop('proof')
    if f=='EN184' and ctl=='BANK':x={'control':ctl}
    if f=='EN184' and ctl=='SAME_STRIKE':x.pop('offset')
    if f=='EN184' and ctl=='KEEP':x={'control':ctl,'hold':x['hold']}
    if f=='EN185' and ctl=='NIFTY_ONLY':x={'control':ctl,'banker':x['banker']}
    if f=='EN185' and ctl=='SENSEX_ONLY':x={'control':ctl,'sensex':x['sensex']}
    return json.dumps([f,x,b],sort_keys=True,separators=(',',':'))

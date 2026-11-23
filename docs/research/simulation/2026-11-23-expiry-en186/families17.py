"""Finite main and five pre-result extra families with named controls."""
from dataclasses import dataclass,replace,asdict
from itertools import product
import json
from round17 import PROPOSAL

@dataclass
class Config:
    id:str
    family:int
    x:dict
    control:str=''
    kind:str='CELL'
    comparator:str=''

CONTROLS={186:['ONE_LOT','SCALE_ONLY','GUARD_OFF'],187:['NO_ADD','UPFRONT','TIME_ADD','LATE_ADD'],
188:['BANK_NATIVE','SELL_ALL','KEEP_ALL','NATIVE_SPLIT'],189:['OLD_MIXED','NET_BANK','NO_HYSTERESIS'],
190:['ORIGINAL','SAME_LOTS','SPEND_MATCH','LOW_CAPACITY'],191:['NO_TRIM','FULL_EXIT','PRICE_ONLY','NET_ONLY'],
192:['CORE_ONLY','ALL_CORE','ALL_TAIL','SAME_CONTRACT'],193:['BANK_ONLY','KEEP_ORIGINAL','LARGER_INITIAL','NO_PROOF'],
194:['FIXED_BASE','FIXED_HIGH','LATE_STATE'],195:['LEGACY','FIXED_CASH','NO_SWEEP'],
196:['NO_ADD','FIXED_ADD'],197:['GUARD_OFF','REALIZED'],198:['NO_THROTTLE','ONE_LOT'],
199:['UNRESERVED','FIXED_SECOND'],200:['SAME','NO_GAIN_CAP','NO_ADD']}
COMP={186:'ONE_LOT',187:'NO_ADD',188:'BANK_NATIVE',189:'OLD_MIXED',190:'ORIGINAL',191:'NO_TRIM',
192:'CORE_ONLY',193:'BANK_ONLY',194:'FIXED_BASE',195:'LEGACY',196:'NO_ADD',197:'GUARD_OFF',
198:'NO_THROTTLE',199:'UNRESERVED',200:'SAME'}
EXTRA={196:dict(gain_fraction=[.5,1.,2.],first_arm_R=[.5,1.]),
197:dict(guard_fraction=[.1,.25,.5],guard_basis=['REALIZED','MARKED']),
198:dict(prior_participation=[.01,.05,.1],prior_minutes=[1,3]),
199:dict(first_fraction=[.25,.5,.75],release_unused=['AFTER_BANK','FIXED']),
200:dict(add_contract=['SAME','ONE_NEARER'],gain_fraction=[.5,1.],proof_reads=[1,2])}

def registry():
    main=json.loads((PROPOSAL/'families.json').read_text());out=[]
    specs=[(int(f['id'][2:]),f['axes'],f['axis_order']) for f in main['families']]
    specs.extend((n,x,list(x)) for n,x in EXTRA.items())
    for n,axes,order in specs:
        for k,values in enumerate(product(*(axes[a] for a in order)),1):
            cid=f'EN{n}:{k:04d}';c=Config(cid,n,dict(zip(order,values)),comparator=cid+':'+COMP[n]);out.append(c)
            for ctl in CONTROLS[n]:out.append(replace(c,id=cid+':'+ctl,control=ctl,kind='CONTROL'))
            if n==194:
                for seed in range(20261123,20261128):out.append(replace(c,id=cid+':SHUFFLED'+str(seed),control='SHUFFLED',kind='CONTROL',x=dict(c.x,seed=seed)))
    for parent in ('NATIVE','BANK','LEASE'):
        for budget in (2500,10000):
            out.append(Config(f'REF:{parent}:{budget}',0,dict(parent=parent,day_ceiling=budget),kind='REFERENCE'))
    assert sum(c.kind=='CELL' for c in out)==188
    return out

def bind(c):return asdict(c)

def settings(c):
    f,x,z=c.family,c.x,c.control
    p=dict(parent='LEASE',initial_cap=2500,day_ceiling=10000,lot_cap='RESERVE_CAPACITY',mode='PARENT',add=False,
           guard_fraction=.25,guard_basis='REALIZED',controller='LEGACY_ABSOLUTE',cash_ceiling='ONE_THIRD_FREE',sweep=.5,control=z)
    if f==0:p.update(parent=x['parent'],initial_cap=10000,day_ceiling=x['day_ceiling'])
    elif f==186:
        p.update(x,initial_cap=10000)
        if z=='ONE_LOT':p['lot_cap']='ONE'
        if z=='GUARD_OFF':p['guard_fraction']=0
    elif f in (187,196,200) or f==195 and x['profile']=='SCOUT_CENTRAL':
        p.update(initial_cap=x.get('initial_cap',1250),add=True,first_arm_R=x.get('first_arm_R',.5),
                 add_cap=x.get('add_cap',2500),proof=x.get('proof','PRICE_NET'),gain_fraction=x.get('gain_fraction',None),
                 add_contract=x.get('add_contract','SAME'),proof_reads=x.get('proof_reads',2),late_add=(z=='LATE_ADD'),time_add=(z=='TIME_ADD'))
        if z=='NO_ADD':p['add']=False
        if z=='UPFRONT':p.update(initial_cap=p['initial_cap']+2*p['add_cap'],add=False)
        if z in ('FIXED_ADD','NO_GAIN_CAP'):p['gain_fraction']=None
        if z=='SAME':p['add_contract']='SAME'
    elif f==188:
        p.update(parent='BANK',initial_cap=5000,mode='BANK_RUNNER',**x)
        if z=='BANK_NATIVE':p['mode']='PARENT'
        if z=='SELL_ALL':p['mode']='NET_BANK'
        if z=='KEEP_ALL':p.update(parent='LEASE',mode='PARENT')
        if z=='NATIVE_SPLIT':p.update(mode='PARENT',force_native_split=True)
    elif f==189:
        p.update(parent='BANK',initial_cap=5000,mode='COHERENT',**x)
        if z=='OLD_MIXED':p['mode']='MIXED'
        if z=='NET_BANK':p['decision']='BANK_ALL'
        if z=='NO_HYSTERESIS':p['hysteresis_R']=0.
        if p['decision']=='BANK_ALL':p['hysteresis_R']=0.
    elif f==190:
        p.update(parent=x['exit'],initial_fraction=x['campaign_fraction'],initial_cap=10000,contract=x['contract'])
        if z=='ORIGINAL':p['contract']='ORIGINAL'
        if z=='SAME_LOTS':p['lot_cap']='ONE'
        if z=='SPEND_MATCH':p['spend_match']=True
        if z=='LOW_CAPACITY':p['participation']=.01
    elif f==191:
        p.update(initial_cap=5000,mode='TRIM',**x)
        if z=='NO_TRIM':p['mode']='PARENT'
        if z=='FULL_EXIT':p['trim_fraction']=1.
        p['trigger']=z if z in ('PRICE_ONLY','NET_ONLY') else 'JOINT'
    elif f==192:
        p.update(parent='BANK',initial_cap=x['core_cap'],wing_cap=x['wing_cap'],wing_contract=x['wing_contract'])
        if z=='CORE_ONLY':p['wing_cap']=0
        if z=='ALL_CORE':p.update(initial_cap=x['core_cap']+x['wing_cap'],wing_cap=0)
        if z=='ALL_TAIL':p.update(parent='LEASE',initial_cap=x['core_cap']+x['wing_cap'],wing_cap=0)
        if z=='SAME_CONTRACT':p['wing_contract']='SAME'
    elif f==193:
        p.update(parent='BANK',**x,replacement=True)
        if z=='BANK_ONLY':p['replacement']=False
        if z=='KEEP_ORIGINAL':p.update(replacement=False,mode='KEEP')
        if z=='LARGER_INITIAL':p.update(replacement=False,initial_cap=10000)
        p['replacement_proof']=z!='NO_PROOF'
    elif f==194:
        p.update(parent='BANK',initial_cap=x['base_cap'],state_size=True,**x)
        if z=='FIXED_BASE':p['state_size']=False
        if z=='FIXED_HIGH':p.update(initial_cap=x['strong_cap'],state_size=False)
        p.update(state_late=z=='LATE_STATE',state_shuffle=z=='SHUFFLED',seed=x.get('seed',0))
    elif f==195:p.update(parent=x['profile'],initial_cap=10000)
    elif f==197:p.update(initial_cap=5000,**x)
    elif f==198:
        p.update(initial_cap=10000,**x)
        if z=='NO_THROTTLE':p['prior_participation']=None
        if z=='ONE_LOT':p['lot_cap']='ONE'
    elif f==199:
        p.update(parent='BANK',initial_cap=10000,**x)
        if z=='UNRESERVED':p.update(first_fraction=1.,release_unused='AFTER_BANK')
        if z=='FIXED_SECOND':p['release_unused']='FIXED'
    if f==195:
        p.update(controller=x['controller'],cash_ceiling=x['cash_ceiling'])
        if z=='LEGACY':p['controller']='LEGACY_ABSOLUTE'
        if z=='FIXED_CASH':p['cash_ceiling']='FIXED10000'
        if z=='NO_SWEEP':p['sweep']=0.
    if f==197:
        if z=='GUARD_OFF':p['guard_fraction']=0
        if z=='REALIZED':p['guard_basis']='REALIZED'
    p.pop('control',None)
    return p

def signature(c):return json.dumps(settings(c),sort_keys=True,separators=(',',':'))

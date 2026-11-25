"""Five finite post-round30 learning families; frozen before their new scores."""
from dataclasses import dataclass
from copy import deepcopy
import itertools,json
import packet31 as P
Q=P.Q
ORIGINAL_SETTINGS=Q.F.settings

@dataclass(frozen=True)
class Config:
    id:str
    family:int
    x:dict
    control:str=''
    kind:str='CELL'

AXES={
324:dict(delay=[.25,1,3],cap=[.01,.02]),
325:dict(stall=[3,4,6],uncertainty=[0,.5,1]),
326:dict(dc_k=[1.5,2],cost=[False,True],exit=['NATIVE','FIRST_TRUE']),
327:dict(initial=[1250,2500,5000],add_cap=[0,1250,2500]),
328:dict(contract=['ORIGINAL','ONE_NEARER','ATM'],initial=[2500,5000]),
}
PARENTS=['REF30:REF29:PROT2500','EN319:0007','REF30:EN313:0008','EN315:0003','EN315:0005','REF30:REF29:PROT5000']

def registry():
    out=[]
    for n,axes in AXES.items():
        for i,x in enumerate(itertools.product(*axes.values()),1):out.append(Config(f'EN{n}:{i:04d}',n,dict(zip(axes,x))))
    out += [Config('REF31:'+p,0,{},p,'CONTROL') for p in PARENTS]
    out += [Config('FIX31:'+c.id,0,{},c.id,'FIX_CONTROL') for c in Q.REG.values() if c.family==316 and c.control=='RANDOM_SIDE']
    out += [Config('SIZE31:'+str(cap),0,dict(initial=cap),'MATCHED_NATIVE','CONTROL') for cap in (1250,2500,5000)]
    out += [Config(c.id+':ONE_LOT',328,c.x,'ONE_LOT','CONTROL') for c in out.copy() if c.family==328]
    return out

def settings(c):
    if c.family==0:
        if c.kind=='FIX_CONTROL':return ORIGINAL_SETTINGS(Q.REG[c.control])
        if c.control=='MATCHED_NATIVE':
            s=ORIGINAL_SETTINGS(Q.REG['EN319:0007']);s.pop('r25',None);s['initial_cap']=c.x['initial'];s['r30']['exit']='NATIVE';return s
        return ORIGINAL_SETTINGS(Q.REG[c.control])
    n,x=c.family,c.x
    if n==324:
        p=next(a for a in Q.REG.values() if a.family==318 and a.x['arrival_delay_seconds']==x['delay'] and a.x['original_limit_fraction']==x['cap'])
        s=ORIGINAL_SETTINGS(p);s['r31']=dict(quote=True,delay=x['delay'],cap=x['cap'],poll=1);return s
    if n in (325,327):s=ORIGINAL_SETTINGS(Q.REG['EN319:0007'])
    else:
        k=x['dc_k'] if n==326 else 2
        parent='EN315:0003' if k==1.5 else 'EN315:0005';s=ORIGINAL_SETTINGS(Q.REG[parent])
    r=dict(id=c.id,family=n,x=dict(x),control=c.control)
    if n==325:r['exit31']=dict(W=x['stall'],u=x['uncertainty'])
    elif n==326:
        if x['exit']=='FIRST_TRUE':r['exit31']=dict(W=4,u=0)
        if x['cost']:r['cost31']=True
    elif n==327:
        s['initial_cap']=x['initial'];r['exit31']=dict(W=4,u=0)
        if not x['add_cap']:s.pop('r25',None)
        else:s['r29']['add29']=dict(arm=.5,cushion=None,strike='SAME',cap=x['add_cap'])
    elif n==328:
        s['initial_cap']=x['initial'];r.update(exit31=dict(W=4,u=0),contract31=x['contract'],selected_cost31=True)
        if c.control=='ONE_LOT':s['one_lot27']=True
    s['r31']=r;return s

def planmap(t,c,s):
    if c.family==0:
        parent=Q.REG['EN319:0007'] if c.control=='MATCHED_NATIVE' else Q.REG[c.control]
        return Q.S.planmap(t,parent,s)
    if c.family in (325,327):return Q.S.planmap(t,Q.REG['EN319:0007'],s)
    if c.family in (326,328):
        k=c.x['dc_k'] if c.family==326 else 2
        ev=Q.S.events(t,315,dict(reversal_sigma=k,extension_sigma=0))[0];pm=Q.S.plans(t,ev,'DC31')
        if s['r31'].get('cost31'):pm=Q.V.OLD.S.gate(t,pm,1.5)
        return pm
    raise KeyError(c.id)

def signature(c):return json.dumps(settings(c),sort_keys=True,separators=(',',':'),default=str)
def cohorts(c):return ('NIFTY','SENSEX')

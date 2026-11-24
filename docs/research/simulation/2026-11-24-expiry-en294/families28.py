"""Prospective five-family registry (28 cells) plus all affected EN292 corrections."""
from dataclasses import dataclass,asdict
from itertools import product
from copy import deepcopy
import json
import round28 as V
AXES={294:dict(anchor=['ASK','ADVERSE_INDICATIVE'],chase=[0,.005,.01]),
295:dict(h=[1.5,2],reserve=['NONE','UNTIL1430']),296:dict(horizon=[1,2,3],missing=['PASS','REFUSE']),
297:dict(gate=['OFF','ON'],profit=['NATIVE','HALF_2X','ALL_2X']),298:dict(arm=[.125,.25,.5],proof=['GAIN_ONLY','INDEX_PROGRESS'])}
CENTRAL={294:dict(anchor='ADVERSE_INDICATIVE',chase=.005),295:dict(h=1.5,reserve='UNTIL1430'),
296:dict(horizon=2,missing='PASS'),297:dict(gate='ON',profit='HALF_2X'),298:dict(arm=.25,proof='GAIN_ONLY')}
@dataclass(frozen=True)
class Config:
    id:str
    family:int
    x:dict
    control:str=''
    kind:str='CELL'
def cells(n):
    a=AXES[n];return [(f'EN{n}:{i:04d}',dict(zip(a,v))) for i,v in enumerate(product(*a.values()),1)]
def registry():
    out=[]
    for n in AXES:
        for cid,x in cells(n):
            out.append(Config(cid,n,x))
            if n==298:
                for ctl in ['NO_ADD','UPFRONT_PLUS1']:out.append(Config(cid+':'+ctl,n,x,ctl,'CONTROL'))
    for c in V.F27.registry():
        if c.family==292:out.append(Config(c.id+':LEASE_V2',292,c.x,c.control,'CORRECTION'))
    out.extend(Config('REF28:'+n,0,{},n,'REFERENCE') for n in ['L','T','P','S60L','COST','HALF','ALL','EARLY15','EARLY2'])
    return out
def from27(cid):return deepcopy(V.F27.settings(V.Q27.REG[cid]))
def settings(c):
    n,x,z=c.family,c.x,c.control
    if n==0:
        if z in ['L','T','P']:return from27('REF27:'+z)
        if z=='S60L':return V.V27.F26.s60('LEASE')
        if z=='COST':return from27('EN287:0004')
        if z=='HALF':return from27('EN291:0006')
        if z=='ALL':return from27('EN291:0004')
        return from27('EN281:0002' if z=='EARLY15' else 'EN281:0004')
    if n==292:
        s=V.F27.settings(V.F27.Config(c.id,292,x,z,'CONTROL' if z else 'CELL'));s['entry22']['exit']='LEASE';return s
    s=from27('REF27:L')
    if n==294:
        s.pop('limit26',None);s['r27']=dict(id=c.id,family=294,x=x,control=z,kind=c.kind)
    if n==297:
        pp={'NATIVE':'NATIVE','HALF_2X':'SELL_HALF_AT_2X','ALL_2X':'SELL_ALL_AT_2X'}[x['profit']]
        s=V.F27.settings(V.F27.Config(c.id,291,dict(profit_policy=pp,lease_cap_minutes=40)))
    if n==298 and z!='NO_ADD':
        ff=V.V27.V.F25
        cc=ff.Config(c.id,273,dict(arm=x['arm'],confirm=x['proof']),control='UPFRONT_PLUS1' if z=='UPFRONT_PLUS1' else '',base='TL60')
        s=ff.settings(cc);s['limit26']=dict(cap=.01,scope='ALL')
    s['r28']=asdict(c)
    return s
def comparator(c):return 'REF28:S60L' if c.family==292 else 'REF28:L'
def signature(c):return json.dumps(settings(c),sort_keys=True,separators=(',',':'),default=str)
def central(n):return next(c for c in registry() if c.family==n and c.kind=='CELL' and c.x==CENTRAL[n])

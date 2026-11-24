"""100 predeclared cells, controls and explicit references. No financial search here."""
from dataclasses import dataclass,asdict
from itertools import product
import json
import round24 as V
import families22 as F22
import families23 as F23

AXES={
246:dict(policy=['CURRENT_MATCH','STORED_MATCH','EXPLICIT_SWITCH'],ttl=[60,180]),
247:dict(W=[5,10,20],age=[120,300,None]),
248:dict(ratio=[.50,.75],accept=[5,15,30]),
249:dict(depth=[.25,.50,.75],reclaim=['BREAK_LEVEL','LOCAL_PIVOT']),
250:dict(distance=[.5,1.,1.5],accept=[5,15]),
251:dict(info=['INDEX_ONLY','INDEX_OPTIONS','INDEX_FUTURES'],age=[2,5,20]),
252:dict(W=[30,60,120],hurdle=[1,2]),
253:dict(confirm=[5,15,30],evidence=['JOINT','PREMIUM_ONLY']),
254:dict(arm=[.125,.25],stress=[500,1000,2000]),
255:dict(campaigns=[2,3,4],cap=[1250,2500]),
256:dict(start=[600,660,780],end=[870,900]),
257:dict(affected=['CALLS','PUTS','BOTH'],rep=['LEVEL','CHANGE']),
258:dict(cooldown=[30,60,120],proof=['NEW_EXTREMUM','OPPOSITE_ACCEPTANCE']),
259:dict(poll=[1,5,10,30],style=['CAPPED_MARKETABLE','REST_THEN_CROSS']),
260:dict(stream=[False,True],failure=[False,True],stress_add=[False,True])}
CENTRAL={246:dict(policy='STORED_MATCH',ttl=180),247:dict(W=10,age=300),248:dict(ratio=.75,accept=15),
249:dict(depth=.5,reclaim='LOCAL_PIVOT'),250:dict(distance=1.,accept=15),251:dict(info='INDEX_OPTIONS',age=5),
252:dict(W=60,hurdle=1),253:dict(confirm=15,evidence='JOINT'),254:dict(arm=.25,stress=1000),
255:dict(campaigns=3,cap=1250),256:dict(start=660,end=900),257:dict(affected='CALLS',rep='CHANGE'),
258:dict(cooldown=60,proof='NEW_EXTREMUM'),259:dict(poll=5,style='CAPPED_MARKETABLE'),
260:dict(stream=True,failure=True,stress_add=True)}
REFS=['P21','NO_ADD','NATIVE','TREND_EARLY55','TREND_EARLY60','TREND_LEASE60','STREAM60']
CONTROLS={246:['OLD_STATE','RAW_ONLY','EARLY'],247:['OPPOSITE','RANDOM','NO_CONTEXT','NO_AGE','EARLY','NATIVE_CONTEXT'],
248:['OPPOSITE','NO_COMPRESSION','FIRST','WAIT','EARLY'],249:['FIRST','WAIT15','WAIT60','NO_HOLD','EARLY'],
250:['CONTINUATION','BLIND_FADE','NO_CONFIRM','RANDOM','EARLY'],251:['RANDOM_THIN','COMMON_INPUTS','EARLY'],
252:['NO_OPTION','SINGLE','COMMON_REPRICE','LEAVE_TRADED_OUT','EARLY'],253:['OFF','INSTANT','TIME','NEW_ENTRIES'],
254:['FLAT','NO_ADD','SMALL','RANDOM_SIZE'],255:['UNRESERVED','PARENT_ONLY','NEW_ONLY'],
256:['AFTERNOON','RANDOM_MORNING','EARLY'],257:['NO_OI','OPPOSITE_OI','RANDOM_THIN','EARLY','FROZEN_OI'],
258:['NONE','BLIND_RETRY','BLIND_FLIP'],259:['FIXED_ONE'],260:[]}

@dataclass(frozen=True)
class Config:
    id:str
    family:int
    x:dict
    control:str=''
    kind:str='CELL'

def cells(n):
    ax=AXES[n];ks=list(ax)
    return [(f'EN{n}:{i:04d}',dict(zip(ks,x))) for i,x in enumerate(product(*(ax[k] for k in ks)),1)]

def find(n,x):return next(cid for cid,y in cells(n) if y==x)

def registry():
    out=[]
    for n in AXES:
        for cid,x in cells(n):
            out.append(Config(cid,n,x))
            for ctl in CONTROLS[n]:out.append(Config(cid+':'+ctl,n,x,ctl,'CONTROL'))
    out += [Config('REF24:'+r,0,{},r,'REFERENCE') for r in REFS]
    assert sum(c.kind=='CELL' for c in out)==100 and len({c.id for c in out})==len(out)
    return out

def settings(c):
    if c.family==0:
        if c.control in ('P21','NO_ADD','NATIVE'):return F23.settings(F23.Config('REF23:'+c.control,0,{},control=c.control,kind='REFERENCE'))
        b,exit_=(.55,'EARLY') if c.control=='TREND_EARLY55' else (.60,'LEASE' if c.control=='TREND_LEASE60' else 'EARLY')
        if c.control=='STREAM60':return F23.settings(F23.Config('EN243:0006',243,dict(b=.60,reserve='SLOT1430')))
        return F23.settings(F23.Config('x',241,dict(b=b,exit=exit_)))
    f,x,z=c.family,c.x,c.control
    s=F22.parent() if f in (254,255,260) else F22.no_add(F22.parent())
    s['pick22']='ORIGINAL'
    s['study24']=dict(family=f,x=x,control=z)
    s['campaign_limit24']=x['campaigns'] if f==255 else 3 if f==260 and x['stream'] else 2
    if f==258:s['cooldown24']=x['cooldown']/60
    if f==254:s['first_arm_R']=x['arm'];s['stress_add24']=dict(arm=x['arm'],allow=x['stress'],control=z)
    if f==253:s['failure24']=dict(confirm=x['confirm'],evidence=x['evidence'],control=z)
    if f==255 or f==260 and x['stream']:
        s['stream22']=dict(release=870,reserve=2500)
        s['stream_cap24']=x['cap'] if f==255 else 1250
        s['new_total24']=s['stream_cap24']
        s['parent_slot24']=True
        if z=='UNRESERVED':s['stream22']=dict(release=0,reserve=0);s['parent_slot24']=False
    if f==254 and z=='NO_ADD':s['add']=False
    if f==254 and z=='SMALL':s['add_cap']=1250
    if f==253 and z=='NEW_ENTRIES':s['add']=False
    if f==260:
        if x['failure']:s['failure24']=dict(confirm=15,evidence='JOINT',control='')
        if x['stress_add']:s['stress_add24']=dict(arm=.25,allow=1000,control='');s['first_arm_R']=.25
    return s

def signature(c):return json.dumps(settings(c),sort_keys=True,separators=(',',':'))
def bind(c):return asdict(c)
def comparator(c):
    if c.family==253:return 'REF24:NO_ADD'
    if c.family==254:return c.id+':FLAT'
    return 'REF24:P21' if c.family in (255,260) else 'REF24:TREND_LEASE60'

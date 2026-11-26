"""Finite after-learning contrasts;logical family separate from reused source."""
from dataclasses import dataclass,replace
from copy import deepcopy
from itertools import product
import round35 as R
P=R.P

@dataclass(frozen=True)
class Case:
    id:str
    family:int
    base:str
    x:dict
    kind:str='CELL'
    comparator:str=''


def registry():
    out=[]
    for n,(H,anchor) in enumerate(product((1,2,4),('SOURCE','FILL')),1):
        out.append(Case(f'EN360:{n:04}',360,'EN344:0004',dict(deadline=dict(H=H,anchor=anchor)),comparator='EN344:0004'))
    for n,base in enumerate(['EN345:0001','EN345:0002','EN345:0003','EN345:0004',
                             'CTL34:345:STATIC_LIMIT:0','CTL34:345:STATIC_LIMIT:1'],1):
        comp=f'EN361:{5 if P.REG[base].x["validity_seconds"]==5 else 6:04}' if n<=4 else f'CTL35:361:NORMAL:{n}'
        out.append(Case(f'EN361:{n:04}',361,base,dict(one_lot=True),comparator=comp))
        out.append(Case(f'CTL35:361:NORMAL:{n}',361,base,dict(one_lot=False),'CONTROL',base))
    for n,(arm,gb) in enumerate(product((.5,.75),(.15,.30)),1):
        for ctx in ('B','MG'):
            out.append(Case(f'EN362:{n:04}~{ctx}',362,'EN352:0003~'+ctx,
                dict(fast=dict(arm=arm,giveback=gb)),comparator=f'CTL35:362:NOGB:{arm}~{ctx}'))
    for arm,ctx in product((.5,.75),('B','MG')):
        out.append(Case(f'CTL35:362:NOGB:{arm}~{ctx}',362,'EN352:0003~'+ctx,
            dict(fast=dict(arm=arm,giveback=0.)),'CONTROL','EN352:0003~'+ctx))
    for n,(window,prior) in enumerate(product((20,40),(0,20)),1):
        out.append(Case(f'EN363:{n:04}',363,'EN344:0004',dict(deadline=dict(H=2,anchor='SOURCE'),
            calibration=dict(window=window,prior=prior,minimum=30)),comparator='EN360:0003'))
    for v in (0,1):out.append(Case(f'CTL35:363:FIXED:{v}',363,'EN344:0004',dict(
        deadline=dict(H=2,anchor='SOURCE'),calibration=dict(fixed=v)),'CONTROL','EN360:0003'))
    for n,(add,gb) in enumerate(product(('OFF','ON'),(.15,.30)),1):
        out.append(Case(f'EN364:{n:04}',364,'EN358:'+('0007' if add=='OFF' else '0008'),
            dict(aux_fast=dict(arm=.5,giveback=gb)),comparator='CTL35:364:NATIVE:'+add))
    for add in ('OFF','ON'):
        out.append(Case('CTL35:364:NATIVE:'+add,364,'EN358:'+('0007' if add=='OFF' else '0008'),
            {},'CONTROL','EN358:'+('0007' if add=='OFF' else '0008')))
    for n,(subject,base) in enumerate((('B','REF34:B'),('S15','REF34:S15'),('MG_NET','EN352:0003~MG')),1):
        out.append(Case(f'EN365:{n:04}',365,base,dict(subject=subject),comparator='CTL35:365:ABS:'+subject))
        out.append(Case('CTL35:365:ABS:'+subject,365,base,dict(subject=subject,clock='ABSOLUTE'),'CONTROL',base))
    refs=['REF34:B','REF34:MG','REF34:S15','REF34:C10','REF34:L','REF34:P21','EN344:0004',
          'EN352:0003~B','EN352:0003~MG','EN358:0007','EN358:0008',
          'EN345:0001','EN345:0002','EN345:0003','EN345:0004','CTL34:345:STATIC_LIMIT:0','CTL34:345:STATIC_LIMIT:1',
          'EN351:0001','EN349:0003']
    out += [Case(base,0,base,{},'REFERENCE') for base in refs]
    assert len({c.id for c in out})==len(out)
    assert sum(c.kind=='CELL' for c in out)==31
    return {c.id:c for c in out}


REG=registry()
def proxy(c):return P.REG[c.base] if c.kind=='REFERENCE' else replace(P.REG[c.base],id=c.id)


def settings(c,native=False):
    s=deepcopy(P.F.settings(proxy(c),native))
    if c.kind=='REFERENCE':return s
    s['r35']=dict(id=c.id,family=c.family,x=deepcopy(c.x),clock=c.x.get('clock','ELAPSED'),period=1,phase=0)
    if c.family==361 and c.x['one_lot']:s['initial_lots20']='ONE'
    return s


def minute_supported(c):return P.F.minute_supported(P.REG[c.base]) if c.kind=='REFERENCE' else c.family in (360,363)
def controllers(c):return P.F.controllers(P.REG[c.base]) if c.kind=='REFERENCE' else ('PRIMARY','LEGACY')


def diagnostic_grid():
    forecasts=[dict(id=f'EN359:A{n:04}',W=W,decay=decay,H=H)
        for n,(W,decay,H) in enumerate(product((10,30),('ZERO','MIN_NEGATIVE'),(1,2,4)),1)]
    bridge=[dict(id=f'EN359:B{n:04}',base=base,execution=mode)
        for n,(base,mode) in enumerate(product(('REF34:B','EN344:0004','EN351:0001','EN349:0003'),
                                              ('MINUTE','NATIVE1','NATIVE60')),1)]
    return dict(forecasts=forecasts,bridge=bridge)

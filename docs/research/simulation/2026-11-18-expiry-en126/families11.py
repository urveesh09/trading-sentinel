"""Explicit policy registry. Money is shared; comparators are not inferred from names."""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
import json
import round11  # noqa: F401
import lab8
from engine11 import rule11

HERE=Path(__file__).resolve().parent


@dataclass
class Config:
    id: str
    family: str
    settings: dict
    base: str='B0'
    kind: str='CELL'
    needs: tuple=('OI',)
    mechanism: str='REF:B0'
    deployable: str='REF:B0'
    external: str=''


def base_rule(base):
    if base in ('B0','B1','B2'):
        return rule11(lab8.ARMS['EN87' if base=='B0' else 'E03_env'],
            sig9='',setup8='',end=900 if base=='B2' else 870,
            put_mult=2. if base=='B2' else 1.,max_lots=3,
            max_intents=2,max_parents=2,room_mode='loss',day_budget=2500.)
    raise ValueError(base)


def config_rule(c):
    if hasattr(c,'_rule11'): return c._rule11
    r=base_rule(c.base); x=c.settings; f=c.family
    if f=='EN126':
        r=replace(r,chooser9='' if x['contract']=='LEGACY' else 'NEAREST',admit9=x['contract']!='LEGACY',
            target=x['target'],hold=x['hold'],split=False)
    elif f=='EN127':
        r=replace(r,target=x['target'],mode11='NET_RUNNER',p11=(x['net_peak_keep'],x['runner_age_cap']))
    elif f=='EN128':
        r=replace(r,chooser9='NEAREST',admit9=True,max_lots=1,split=False,target=1.,hold=x['checkpoint']+4,
            mode11='PROGRESS',p11=(x['checkpoint'],x['progress'],x['margin'],x.get('variant','NORMAL')))
    elif f=='EN129':
        r=replace(r,end=x['end'],put_mult=x.get('put_mult',2.),target=1.,hold=12,split=False,max_lots=x.get('lots',3))
    elif f=='EN130':
        r=replace(r,target=1.,hold=12,split=False,chooser9='ECON11',
            max_lots=1 if x['allocation']=='ONE_LOT' else 3,mode11='ECON',p11=(x['score'],x['horizon']))
    elif f=='EN132':
        r=replace(r,chooser9='NEAREST',admit9=False,max_lots=1,target=x['target'],hold=8,split=False)
    elif f=='EN133':
        r=replace(r,split=False,target=1.,hold=12)
    elif f=='EN134':
        r=replace(r,chooser9='NEAREST',admit9=True,max_lots=1,target=1.,hold=12,split=False,end=900)
    elif f=='EN135':
        r=replace(r,end=900)
    if x.get('override'):
        r=replace(r,**x['override'])
    c._rule11=r
    return r


def registry():
    out=[]
    for fam in json.loads((HERE/'families11-proposed.json').read_text()):
        f=fam['slot']
        for cell in fam['cells']:
            x=cell['settings']; base=x.get('base','B2' if f in ('EN129','EN130','EN131') else 'B0')
            if f=='EN132': base='B1'
            needs=() if base=='B1' else ('OI',)
            if f=='EN129':
                needs=('OI',) if x['calls']!='NONE' or x['puts']!='NONE' else ()
            comp='REF:B1' if f=='EN129' and not needs else 'REF:'+base
            out.append(Config(cell['id'],f,x,base,needs=needs,
                mechanism=comp,deployable=comp))
    for b in ('B0','B1','B2'):
        out.append(Config('REF:'+b,'REF',{},b,'REFERENCE',() if b=='B1' else ('OI',)))
    for b in ('E032_native','EN55_native'):
        out.append(Config('REF:'+b,'REF',{},'B1','REFERENCE',(),external=b))
    # Factorial controls. Same parameters, one declared axis changed.
    for c in list(out):
        f,x=c.family,c.settings
        def ctl(suffix,override=None,**extra):
            st=dict(x,**extra)
            if override: st['override']=dict(st.get('override',{}),**override)
            out.append(replace(c,id=c.id+':'+suffix,kind='CONTROL',settings=st))
        if f=='EN126':
            ctl('native_runner',dict(split=True))
            ctl('one_lot',dict(max_lots=1))
            if x['contract']=='NEAREST_SAME_ROOM': ctl('matched_reserve',match_reserve11=True)
        elif f=='EN127':
            ctl('bank_all',dict(split=False,mode11='',p11=()))
            ctl('native_runner',dict(mode11='',p11=()))
            ctl('price_keep70',dict(mode11='PRICE_RUNNER',p11=(.7,x['runner_age_cap'])))
        elif f=='EN128':
            ctl('fixed_checkpoint',dict(mode11='',p11=(),hold=x['checkpoint']))
            ctl('fixed_extended',dict(mode11='',p11=()))
            ctl('no_net_check',variant='NO_NET_CHECK')
            ctl('random_assignment',variant='RANDOM')
        elif f=='EN129':
            ctl('no_put_preference',put_mult=1.)
            ctl('one_lot',lots=1)
        elif f=='EN130':
            for mode in ('LEGACY','NEAREST','MINFRIC','ABSOLUTE'):
                ctl(mode.lower(),selector_control=mode)
            ctl('matched_reserve',match_reserve11=True)
        elif f=='EN132':
            ctl('random_side',direction_control='RANDOM')
            ctl('opposite_side',direction_control='OPPOSITE')
            ctl('futures_only',signal_control='FUTURES_ONLY')
            for b in ('B0','B1'):
                ctl(b+'_clocks',signal_control=b)
        elif f=='EN133':
            ctl('bank_and_stop',reentry_control='NONE')
            ctl('immediate_reentry',reentry_control='IMMEDIATE')
            ctl('native_runner',reentry_control='NATIVE',override=dict(split=True))
        elif f=='EN134':
            ctl('no_reserve',reservation_control='NONE')
            ctl('greedy_union',reservation_control='GREEDY')
            ctl('late_only',reservation_control='LATE_ONLY')
            ctl('early_only',reservation_control='EARLY_ONLY')
        elif f=='EN135':
            for profile in ('B0','NEAR_B0','NEAR_B2','UNCONDITIONAL','PRIORITY'):
                ctl(profile.lower(),controller_control=profile)
    # All declared controls remain in trials, but identical specs can share a calculation.
    assert len({c.id for c in out})==len(out)
    assert sum(c.kind=='CELL' for c in out)==140
    return out


def binding(c):
    return asdict(c)


def eligible(c,u):
    if c.family=='EN131': return False
    return not (u=='SENSEX' and 'OI' in c.needs)

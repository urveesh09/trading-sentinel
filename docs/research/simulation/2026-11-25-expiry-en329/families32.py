"""Exact committed family grid and explicit research/control identities."""
from copy import deepcopy
from dataclasses import dataclass
import json
import round32 as V


@dataclass(frozen=True)
class Config:
    id: str
    family: int
    x: dict
    control: str = ''
    kind: str = 'CELL'


def registry():
    z = V.read(V.PROPOSAL / 'grids32.json')
    out = [Config(c['id'],int(f['family'][2:]),c['parameters']) for f in z['families'] for c in f['primary_cells']]
    out += [Config('REF32:'+p,0,{},p,'REFERENCE') for p in
            ('EN319:0007','REF30:EN313:0008','REF30:REF29:L','REF30:REF29:P','EN325:0003','EN327:0007','EN327:0009')]
    out.append(Config('CTL32:333:C10',333,dict(model='LINEAR30',cost_hurdle=1.5),'C10_ORIGINAL','CONTROL'))
    out.append(Config('CTL32:338:IDLE_RESERVE',338,dict(auxiliary='MICRO331',parent_loss_overlay='OFF'),'IDLE_RESERVE','CONTROL'))
    # Explicit nonfinancial/causal controls,not alternative primary parameter choices.
    out += [Config('CTL32:'+str(n)+':'+ctl,n,dict(x),ctl,'CONTROL') for n,x,ctls in
            [(330,dict(wait_seconds=2,confirmation='X_ONLY'),['WAIT_ONLY']),
             (331,dict(window_seconds=60,standardized_move=2.5),['X_ONLY','RANDOM_SIDE','B_EXIT','ONE_LOT']),
             (332,dict(excursion_sigma=1.,acceptance_seconds=10),['CONTINUE','RANDOM_SIDE','B_EXIT','ONE_LOT']),
             (334,dict(original_R0_loss=.20,persistence_seconds=5),['LOSS_ONLY']),
             (335,dict(cadence_seconds=15,persistence_seconds=60),['STALL_ONLY','HOLD_ONLY']),
             (336,dict(gain_trigger_R0=.50,marginal_gate='OFF'),['NO_ADD']),
             (337,dict(entry_window='09:45-11:00',C10='ON'),['AFTERNOON','RANDOM_SIDE','ONE_LOT'])]
            for ctl in ctls]
    return out


def base_settings(name='EN319:0007'):
    if name.startswith('EN325:') or name.startswith('EN327:'):
        return V.Q31.F.settings(V.Q31.REG[name])
    return V.Q30.F.settings(V.Q30.REG[name])


def settings(c):
    if c.kind == 'REFERENCE':return base_settings(c.control)
    s = deepcopy(base_settings());x=c.x
    s['r32'] = dict(family=c.family,x=dict(x),control=c.control)
    if c.family in (331,332,333,337):
        s.pop('r25',None);s['r29'].pop('add29',None)
        s['r30']['exit'] = 'NATIVE'
        if c.control!='C10_ORIGINAL':s['r29'].pop('gate29',None)
    if c.control == 'B_EXIT':s['r30']['exit']='FIRST_TRUE'
    if c.control == 'ONE_LOT':s['initial_lots20']='ONE'
    if c.family == 336:
        s['r29']['add29'] = dict(arm=x['gain_trigger_R0'],cap=2500,cushion=None,strike='SAME')
        if c.control=='NO_ADD':s.pop('r25',None);s['r29'].pop('add29',None)
    if c.family == 338:
        s['campaign_limit24']=4
    return s


def native_settings(c):
    s=settings(c)
    # Native adder is implemented with elapsed clocks in hooks32,not old index hooks.
    ad=bool(s.get('r25') or (s.get('r29') or {}).get('add29'))
    s.pop('r25',None)
    s.get('r29',{}).pop('add29',None)
    s['r32']=dict(s.get('r32',{}),family=c.family,x=dict(c.x),control=c.control,add=ad,native=True)
    s['study24']=dict(family=0,x=dict(poll=1))
    if c.family in (331,332,337,338):s['campaign_limit24']=6
    return s


def signature(s):return json.dumps(s,sort_keys=True,separators=(',',':'),default=str)


def minute_supported(c):return c.kind=='REFERENCE' or c.family in (333,336)

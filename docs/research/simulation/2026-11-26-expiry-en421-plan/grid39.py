"""Finite proposal generator/validator. Does not import trading code or read market prices."""
from pathlib import Path
import itertools
import json

HERE=Path(__file__).resolve().parent
SPECS=[
 (421,'Loss-based capital release','M',[('release',['LEGACY_TURNOVER','WHOLE_CAMPAIGN','FIFO_LOT']),('concurrency',[1,2])]),
 (422,'Higher-delta instrument and exit domain','M',[('contract',['ORIGINAL_OTM','ATM','ITM1']),('exit',['B_PREMIUM_LEASE','INDEX_BARRIER'])]),
 (423,'Modest-target first passage','M_MODEL',[('net_target_R',[.2,.5,1.]),('loss_domain',['PREMIUM35','INDEX_ATR1'])]),
 (424,'Range auction recovery','M_V',[('range_minutes',[30,60]),('pattern',['FAILED_RECLAIM','REPEATED_REJECTION','VWAP_REENTRY'])]),
 (425,'Opening auction repricing','M_MORNING',[('opening_minutes',[15,30]),('pattern',['ACCEPTED_ESCAPE','FAILED_DRIVE'])]),
 (426,'Midday inventory reset','M_V_MORNING',[('reference_end',['11:30','12:15']),('thesis',['RESUME','FAILURE'])]),
 (427,'Fresh trend legs','M',[('trigger',['HELD_PULLBACK','FAILED_OPPOSITE_PUSH']),('proof',['INDEX','JOINT'])]),
 (428,'Joint long convexity','M_MODEL',[('pair',['ATM_STRADDLE','OTM1_STRANGLE']),('forecast',['PHYSICAL_VARIANCE','SHOCK_MIXTURE'])]),
 (429,'Current versus next expiry','NEXT',[('expiry',['CURRENT','NEXT','PRIOR_ROUTER']),('source',['DIRECTIONAL','PAIR'])]),
 (430,'Competing shock cascades','M_MODEL',[('memory_minutes',[1,5,20]),('process',['SAME_SIDE','COMPETING'])]),
 (431,'Physical paths and feasible actions','M_MODEL',[('model',['ZERO_DRIFT_VOL','ORDERED_BLOCK','TWO_STATE_JUMP']),('horizon_minutes',[20,40])]),
 (432,'Dynamic executable flow','Q',[('input',['DYNAMIC_OFI','REPLENISHMENT_IMPACT']),('history_seconds',[10,30])]),
 (433,'Constituent information propagation','X',[('representation',['CONTRIBUTOR_RESIDUAL','SECTOR_PROPAGATION']),('context',['TREND_FORMATION','REVERSAL_FORMATION'])]),
 (434,'Received-event repricing','N',[('policy',['SURPRISE_ONLY','REACTION_ONLY','COMBINED','AVOIDANCE_CONTROL'])]),
 (435,'Integrated funded opportunity controller','SUPPORTED_PARENTS',[('policy',['STATE_CHART','FINITE_NET_VALUE','UNCERTAINTY_NET_VALUE']),('capital',['LEGACY_TURNOVER','GROSS_LOSS_RELEASE'])]),
]


def build():
    families=[]
    for n,name,tier,axes in SPECS:
        cells=[]
        for k,values in enumerate(itertools.product(*(v for _,v in axes)),1):
            cells.append(dict(id=f'EN{n}:{k:04}',parameters=dict(zip((a for a,_ in axes),values))))
        families.append(dict(id=f'EN{n}',name=name,evidence=tier,cells=cells))
    assert [f['id'] for f in families]==[f'EN{n}' for n in range(421,436)]
    assert sum(len(f['cells']) for f in families)==76
    ids=[c['id'] for f in families for c in f['cells']]
    assert len(set(ids))==76
    return dict(status='PROPOSAL_NOT_EXECUTABLE_FREEZE_NOT_SCORED',families=families,
                primary_cells=76,matched_controls_and_contexts_additional=True,
                wallet=30000,maximum_daily_loss=10000,short_options=False,borrowed_margin=False,
                reference='B; immutable f35a1e0f round38 lane',
                normal_FNO_change=False,production_change=False,
                specification=['FAMILIES39.md','CAPITAL39.md','PROTOCOL39.md'])


if __name__=='__main__':
    (HERE/'grid39.json').write_text(json.dumps(build(),indent=2)+'\n',encoding='utf-8',newline='\n')
    print('15 families / 76 finite primary cells; proposal only')

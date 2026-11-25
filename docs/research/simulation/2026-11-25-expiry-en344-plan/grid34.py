"""Planning registry only. No market data,strategy execution or provider access."""
from itertools import product
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SPECS=[
 (344,'Economic threshold entry',{'horizon_minutes':[1,2,4],'futures_agreement':['OFF','ON']},['EC2','UNGATED_DIRECTION','RANDOM_SIDE','ONE_LOT','B_L_C10'],['STANDALONE']),
 (345,'Frozen economic price ceiling',{'retain_net_edge':[.25,.50],'validity_seconds':[5,15]},['STATIC_1PCT_SAME_DEADLINE','EC2_ORIGINAL','LOCKED_ENDPOINTS'],['EC2']),
 (346,'Early versus confirmed placement',{'setup_ER10':[.45,.60],'placement':['EARLY_INSIDE','CONFIRMED_OUTSIDE']},['EC2','SAME_CUE_IMMEDIATE','OLD_BREAKOUT','RANDOM_SIDE'],['STANDALONE']),
 (347,'Economic reset continuation',{'pause_minutes':[3,5],'max_retracement':[.40,.60]},['EC2','RENEWED_NO_COST','OLD_SECOND_PUSH','RANDOM_SIDE'],['STANDALONE']),
 (348,'Accepted shock repair',{'shock_retracement':[.50,.75],'acceptance_minutes':[1,2]},['SHOCK_CONTINUE','REPAIR_NO_COST','RANDOM_SIDE','OLD_FADE'],['STANDALONE']),
 (349,'Distributed local expansion',{'variance_ratio':[1.5,2.0],'max_concentration':[.70,.90]},['NO_CONCENTRATION','NO_COST','EC2','RANDOM_SIDE'],['STANDALONE']),
 (350,'Directional versus common premium',{'change_window_minutes':[1,3],'dominance':[.5,1.]},['PAIR_ELIGIBLE_NO_CONDITION','DIRECTIONAL_ONLY','EC2','RANDOM_VETO'],['STANDALONE']),
 (351,'Model disagreement exposure',{'cost_hurdle':[1.,1.5],'disagreement_action':['SKIP','ONE_LOT']},['TEN_ONLY_COMMON_INPUT','THIRTY_ONLY_COMMON_INPUT','FIXED_ONE_LOT','FIXED_FULL','EC2'],['STANDALONE']),
 (352,'Winner arming states',{'arm':['PRICE_2X','NET_0.5R0','NET_1R0'],'persistence_seconds':[15,30]},['S15_MATCHED','NATIVE_EXIT','HOLD_ONLY'],['B','MG']),
 (353,'Stall plus observed giveback',{'giveback_fraction':[.15,.30],'persistence_seconds':[15,30]},['S15_MATCHED','GIVEBACK_ONLY','NATIVE_TRAIL'],['B','MG']),
 (354,'Persistent thesis damage',{'damage_sigma':[1.,2.],'persistence_minutes':[1,2]},['B','LOSS_ONLY','DAMAGE_NO_MODELS','EN334'],['B']),
 (355,'Fresh funded reload',{'reload_cap':[1250,2500],'reload_wait_minutes':[0,2]},['B','NATIVE_REENTRY','ONE_LOT_RELOAD'],['B']),
 (356,'Reserved independent source',{'auxiliary':['EC2','MG'],'availability':['RESERVED','ONLY_WHEN_PARENT_FLAT']},['B','IDLE_RESERVATION','SOURCE_STANDALONE','EN338'],['SHARED_BOOK']),
 (357,'Current information arbitration',{'arbitration':['FIRST_RECEIVED','MAX_NET','MAX_NET_PER_RISK','MIN_DISAGREEMENT']},['B','FIXED_PRIORITY_UNION','EACH_SOURCE','IDLE_RESERVATION','ONE_LOT'],['SHARED_BOOK']),
 (358,'Fixed source exit add factorial',{'auxiliary_MG':['OFF','ON'],'parent_exit':['B','S15'],'parent_A50_add':['OFF','ON']},['B','S15','MG','EN338','IDLE_RESERVATION','ONE_LOT','ALL_FACTORIAL_MARGINS'],['SHARED_BOOK'])
]


def make_grid():
    out=[]
    for n,name,axes,controls,contexts in SPECS:
        cells=[]
        for i,values in enumerate(product(*axes.values()),1):
            x=dict(zip(axes,values));minute=n not in (345,352,353,358) and not(n==356 and x['auxiliary']=='MG')
            cells.append(dict(id=f'EN{n}:{i:04}',parameters=x,minute_support='CONDITIONAL_INPUTS' if minute else 'UNAVAILABLE_TIME_RESOLUTION_OR_SOURCE',native_support='CONDITIONAL_PROXY'))
        out.append(dict(family=f'EN{n}',name=name,axes=axes,primary_cells=cells,contexts=contexts,controls=controls))
    return dict(status='PROPOSED_NOT_EXECUTABLE',round=34,families=out,total_primary_settings=sum(len(f['primary_cells']) for f in out),
        fixed_components=dict(EC2='EN344:0004',EARLY60='EN346:0003',REPAIR75_TWO='EN348:0004',
            B='R32:REF32:EN319:0007',MG='R33:EN342:0002',S15='R33:EN340:0001'),
        declared_aliases=[dict(cell='EN352:0001',context='B',reference='R33:EN340:0001'),
            dict(cell='EN358:0002',context='SHARED_BOOK',reference='R32:REF32:EN319:0007'),
            dict(cell='EN358:0004',context='SHARED_BOOK',reference='R33:EN340:0001'),
            dict(cell='EN358:0006',context='SHARED_BOOK',reference='EN356:0003')],
        invariants=dict(own_cash=30000,absolute_day_risk_ceiling=10000,protected_floor_initial=22000,
            initial_authorization_upper_bound=8000,initial_source_cap=2500,max_funded_source_campaigns=2,absolute_buy_ceiling=6,
            reload_wait_replaces_default_cooldown=True,crossing_same_contract_history=True,
            profits_recycle_day_risk=False,short_options=False,production_change=False),
        implementation_status='NOT_IMPLEMENTED',new_financial_scores=0,forward_registered=False)


if __name__=='__main__':
    z=make_grid();(HERE/'grids34.json').write_text(json.dumps(z,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(len(z['families']),'families',z['total_primary_settings'],'primary parameter settings;plan only')

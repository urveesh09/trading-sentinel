"""Reference-only corrections and additional verification, no candidate search."""
from collections import Counter
import json
import recover12 as Q
import evaluate12_v2 as V

def main():
    Q.verify_source();old=Q.Records(Q.read(Q.HERE/'ledger-index12.json'));ev1=Q.read(Q.HERE/'evaluation12.json');ev2=Q.read(Q.HERE/'evaluation12-v2.json')
    combined=Q.Records(dict(old.index,**ev2['corrected_index']))
    for c in Q.F.registry():
        if c.kind!='CELL' or c.id not in ev2['checks']:continue
        if c.family!='EN144':assert ev1['checks'][c.id]==ev2['checks'][c.id];continue
        r=combined[c.id+'|NIFTY'];base=old[c.deployable+'|NIFTY'];count=V.supported_changes(r['days']['adverse'],base['days']['adverse'],r['model_support'])
        a=ev2['checks'][c.id];assert count==a['supported_changed_decisions']
        assert a['checks']['support']==(a['own']['changed_parents']>=20 and count>=5)
        assert a['passed']==all(a['checks'].values())
    candidates=sorted([(min(v['own']['without_top2'],v['vs_S']['without_top2']),combined[k+'|NIFTY']['wallet']['adverse']['liq_dd'],k,combined[k+'|NIFTY']['hash']) for k,v in ev2['checks'].items() if v['passed']],key=lambda x:(-x[0],x[1],x[2]))
    chosen=[];seen=set()
    for _,_,cid,h in candidates:
        if h not in seen:chosen.append(cid);seen.add(h)
        if len(chosen)==2:break
    assert chosen==ev2['nominated']
    B,_=Q.D.load();corrected={}
    for key in old:
        if not key.startswith(('REF:E032_native|','REF:EN55_native|')):continue
        cid,u=key.split('|');r=next(c.rule() for c in Q.R.families10.registry() if c.id==cid)
        corrected[key]={sc:Q.R.lab10.wallet10(B[u],r,sc) for sc in ('ordinary','adverse')}
        for w in corrected[key].values():assert all(d['trades']==0 for d in w['days'] if d['scale']==0)
    # Exact parity with the archived correct round11 wallet contract.
    import quarterly11
    found=set()
    for key,value in quarterly11.objects(Q.round12.R11/'anatomy11.json'):
        if key not in corrected:continue
        for sc,w in corrected[key].items():
            for field in ('P','swept','wallet','liq_dd','halted','first_halt'):assert w[field]==value['wallet'][sc][field],(key,sc,field)
        found.add(key)
    assert found==set(corrected)
    Q.atomic(Q.HERE/'native-reference-wallets12.json',dict(status='CORRECTED_REFERENCE_ONLY',reason='run12 native reference wrapper ignores passed scaled budget; original raw view retained and invalid for native wallet interpretation',source='unchanged frozen lab10.wallet10',archived_round11_parity=True,configs=corrected))
    fee_events=0
    for key in old:
        r=old[key];u=key.split('|')[1];sp=Q.R.E.L4.spec_of(B[u][0])
        for days in r['days'].values():
            for d in days:
                for p in d['parents']:
                    for child in p.get('children',[p]):
                        for e in child['events']:
                            fee=Q.R.E.L4.fee(sp,e['price'],e['lots']*sp.lot,e['side']=='BUY')
                            assert abs(fee-e['fees'])<.011,(key,e,fee)
                            fee_events+=1
    Q.atomic(Q.HERE/'post-audit12.json',dict(status='PASS',final_nominees=chosen,controller_v2_counter_verified=True,native_wallets_corrected=len(corrected),native_archived_parity=True,fee_events_recomputed_with_shipped_fee_function=fee_events,source_sha256=Q.R.source_sha(__file__),candidate_policy_or_pnl_changes=False))
    print('POST AUDIT PASS',flush=True)

if __name__=='__main__':main()

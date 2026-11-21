"""Forensic diagnostics of frozen records. No candidate search or provider calls."""
from pathlib import Path
import sys,json,hashlib,inspect
from collections import Counter,defaultdict
import numpy as np
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'2026-11-20-expiry-en146'
sys.path.insert(0,str(PREV))
import run13 as R

def save(name,value):
    (HERE/name).write_text(json.dumps(R.clean(value),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def parent_summary(t,p):
    sp=R.E.L4.spec_of(t);buys=[e for e in p['events'] if e['side']=='BUY'];sells=[e for e in p['events'] if e['side']=='SELL']
    premium=sum(e['price']*e['lots']*sp.lot for e in buys);proceeds=sum(e['price']*e['lots']*sp.lot for e in sells)
    fees=sum(e['fees'] for e in p['events']);net=round(proceeds-premium-fees,2)
    assert abs(net-p['net'])<.04,(t.day,net,p['net'])
    weighted_entry=premium/(sum(e['lots'] for e in buys)*sp.lot)
    # Mark actual inventory after each completed bar; this is a retrospective
    # close proxy, not an executable max-price promise or counterfactual policy.
    held=[];ratios=[]
    for i in range(p['entry_i'],min(t.n,p.get('exit_i',t.n-1)+1)):
        flows=0.;qty=0
        for e in p['events']:
            if e['i']>i:continue
            cash=e['price']*e['lots']*sp.lot
            flows+=(-cash if e['side']=='BUY' else cash)-e['fees'];qty+=e['lots']*(1 if e['side']=='BUY' else -1)
        if qty:
            row=t.q[i,p['j']];bid=R.E.bid_at(t,i,p['j'])
            if bid is None:continue
            flows+=bid*qty*sp.lot-R.E.L4.fee(sp,bid,qty*sp.lot,False)
            ratios.append(bid/weighted_entry)
        held.append((flows,i))
    peak,pi=max(held,default=(p['net'],p.get('exit_i',p['entry_i'])))
    return dict(day=t.day,strike=p['strike'],direction=p['d'],lots=p['lots'],entry=p['entry'],premium=round(premium,2),proceeds=round(proceeds,2),fees=round(fees,2),net=p['net'],cashout_multiple=round(proceeds/premium,4),net_roi=round(p['net']/premium,4),held_close_peak=round(peak,2),held_peak_i=pi,held_peak_multiple=round(max(ratios,default=proceeds/premium),4),giveback=round(max(0,peak-p['net']),2),last_reason=sells[-1].get('reason','NONE') if sells else 'UNRESOLVED',entry_i=p['entry_i'],exit_i=p.get('exit_i'),unresolved=p.get('unresolved',False),events=p['events'])

def book_summary(tapes,record,scenario):
    days=record['days'][scenario];rows=[];reasons=defaultdict(lambda:dict(trades=0,net=0.,fees=0.))
    for d in days:
        for p in d['parents']:
            a=parent_summary(tapes[d['day']],p);rows.append(a)
            z=reasons[a['last_reason']];z['trades']+=1;z['net']+=a['net'];z['fees']+=a['fees']
    net=round(sum(d['net'] for d in days),2);fees=round(sum(a['fees'] for a in rows),2)
    wins=[a['net'] for a in rows if a['net']>0];loss=[a['net'] for a in rows if a['net']<0]
    return dict(sessions=len(days),trades=len(rows),winners=len(wins),net=net,gross=round(net+fees,2),fees=fees,winning_net=round(sum(wins),2),losing_net=round(sum(loss),2),profit_factor=round(sum(wins)/-sum(loss),4) if loss else None,worst_day=min(d['net'] for d in days),worst_parent=min((a['net'] for a in rows),default=0),unresolved=sum(a['unresolved'] for a in rows),cashout_multiples={str(k):sum(a['cashout_multiple']>=k for a in rows) for k in (2,3,5,10)},held_close_multiples={str(k):sum(a['held_peak_multiple']>=k for a in rows) for k in (2,3,5,10)},top5=sorted(rows,key=lambda a:a['net'],reverse=True)[:5],giveback_top5=sorted(rows,key=lambda a:a['giveback'],reverse=True)[:5],exit_reasons={k:{f:round(v,2) for f,v in z.items()} for k,z in reasons.items()},parents=rows)

def opportunity(t,budget):
    """Oracle bound: known future next-bar-OPEN proxies, whole lot and volume.
    Not a strategy, all strikes already archived, no gap/coverage imputation.
    Entry13:00–14:59, liquidation through15:14; at least one bar apart.
    """
    sp=R.E.L4.spec_of(t);best=None;multi={k:False for k in (3,5,10)}
    for j in range(len(t.strikes)):
        future=None
        for i in range(t.n-1,-1,-1):
            if t.minute[i]>914:continue
            if t.minute[i]<780:break
            if future is not None and t.minute[i]<900:
                n,ask=R.E.L4.executable(sp,t,i,j,'BUY','ordinary',1)
                if n and R.E.L4.reserve(sp,ask,1)<=budget:
                    bid,exit_i=future;net=round((bid-ask)*sp.lot-R.E.L4.fee(sp,ask,sp.lot,True)-R.E.L4.fee(sp,bid,sp.lot,False),2)
                    for k in multi:multi[k]|=bid>=k*ask
                    if best is None or net>best['net']:best=dict(day=t.day,j=j,strike=float(t.strikes[j]),direction=int(t.kinds[j]),entry_i=i,exit_i=exit_i,ask=ask,bid=bid,net=net,multiple=round(bid/ask,4))
            n,bid=R.E.L4.executable(sp,t,i,j,'SELL','ordinary',1)
            if n and (future is None or bid>future[0]):future=(bid,i)
    return dict(day=t.day,budget=budget,best=best,multiples={str(k):v for k,v in multi.items()})

def main():
    R.verify_freeze();ev=R.read(PREV/'evaluation13.json');records=R.Records(dict(R.read(PREV/'ledger-index13.json'),**ev['corrected_index']));B,_=R.D.load();tables={u:{t.day:t for t in book} for u,book in B.items()}
    refs={};keys=[k for k in records if k.startswith('REF:')]+[c+'|NIFTY' for c in ('EN152:0003','EN159:0002','EN148:0010')]
    for k in keys:
        refs[k]={sc:book_summary(tables[k.split('|')[1]],records[k],sc) for sc in ('ordinary','adverse')}
    gates=Counter();classification=Counter();zero=[];one=[];reg={c.id:c for c in R.F.registry()}
    for cid,row in ev['checks'].items():
        gates.update(k for k,v in row['checks'].items() if not v)
        v=records[cid+'|NIFTY'];p=row['paired'];classification['scored_cells']+=1
        classification['positive_adverse_wallet']+=v['wallet']['adverse']['P']>0
        classification['positive_paired_difference']+=p['sum']>0
        classification['unchanged_economics']+=p['changed_parents']==0
        classification['support_pass']+=row['checks']['support'];classification['all_pass']+=row['passed']
        if p['changed_parents']==0:zero.append(cid)
        if p['changed_parents']==1:one.append(cid)
    oracle={}
    for u in ('NIFTY','SENSEX'):
        oracle[u]=[opportunity(t,2500.) for t in B[u]]
        print('opportunity',u,len(oracle[u]),flush=True)
    sources={str(p.relative_to(HERE.parent.parent.parent.parent)) if p.is_relative_to(HERE.parent.parent.parent.parent) else str(p):R.source_sha(p) for p in R.sources().values()}
    save('audit-results.json',dict(scope='frozen studied-history forensic diagnostics; not current Production performance',references=refs,classifications=dict(classification),failed_gates=dict(gates),unchanged_cells=zero,one_changed_parent_cells=one,oracle=oracle,oracle_limits='hindsight upper bound on ordinary bar OPEN fill proxy; archived universe, future volume proxy, no broker/queue execution; not a tradeable forecast',source_bindings=sources,source_audit_sha=R.source_sha(__file__)))
    print('AUDIT COMPLETE',dict(classification),flush=True)

if __name__=='__main__':main()

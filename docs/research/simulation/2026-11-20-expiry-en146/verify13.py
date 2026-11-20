"""Independent cashflow/sizing/wallet/selection checks and fresh-policy reruns."""
from collections import Counter,defaultdict
import math
import run13 as R

def pair(a,b):
    prior={d['day']:d for d in b};diff=[];years=defaultdict(float);changed=days=mechanism=0
    for d in a:
        z=prior[d['day']];v=round(d['net']-z['net'],2);diff.append(v);years[d['day'][:4]]+=v
        aa=Counter(R.economic(p) for p in d['parents']);bb=Counter(R.economic(p) for p in z['parents'])
        n=max(sum((aa-bb).values()),sum((bb-aa).values()));changed+=n;days+=bool(n)
        mechanism+=sum(bool(p['mechanism13']) for p in d['parents'] if R.economic(p) not in bb)
    return dict(sum=round(sum(diff),2),without_top2=round(sum(diff)-sum(sorted(diff,reverse=True)[:2]),2),changed_parents=changed,changed_days=days,mechanism=mechanism,years={k:round(v,2) for k,v in years.items()},diff=diff)

def derive_checks(records,reg):
    checks={};passing=[]
    for c in reg:
        key=c.id+'|NIFTY'
        if c.kind!='CELL' or key not in records:continue
        a=records[key];b=records[c.comparator+'|NIFTY'];p=pair(a['days']['adverse'],b['days']['adverse']);recent=pair(a['days']['adverse'][-40:],b['days']['adverse'][-40:]);delay=pair(a['entry_plus1'],b['entry_plus1'])
        activity=p['changed_days'] if c.family in ('EN146','EN148','EN157','EN158','EN159','EN160') else p['mechanism']
        flags=dict(support=p['changed_parents']>=20 and activity>=5,positive_wallet=a['wallet']['adverse']['P']>0,
            no_halt=all(w['halted']==0 for w in a['wallet'].values()),paired=p['sum']>0 and p['without_top2']>=0,
            wallet_improvement=a['wallet']['adverse']['P']>b['wallet']['adverse']['P'],recent=recent['sum']>=0 and recent['changed_days']>=5,
            years=sum(v>0 for v in p['years'].values())>=3,drawdown=a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd'],delay=delay['sum']>0)
        if c.family=='EN155':
            controls=[records[c.id+':mask'+m+'|NIFTY'] for m in ('001','010','100')]
            flags['beats_components']=all(a['wallet']['adverse']['P']>v['wallet']['adverse']['P'] and pair(a['days']['adverse'],v['days']['adverse'])['sum']>0 for v in controls)
        if c.family=='EN148':flags['beats_static_risk']=all(a['wallet']['adverse']['P']>records[c.id+':static'+str(f)+'|NIFTY']['wallet']['adverse']['P'] for f in (.25,.5,.75,1.))
        checks[c.id]=dict(checks=flags,passed=all(flags.values()),paired=p,recent=recent,delay=delay)
        if all(flags.values()):passing.append((p['without_top2'],a['wallet']['adverse']['liq_dd'],c.id,R.economic_hash(a)))
    passing.sort(key=lambda x:(-x[0],x[1],x[2]));seen=set();nom=[]
    for _,_,cid,h in passing:
        if h not in seen:nom.append(cid);seen.add(h)
        if len(nom)==2:break
    return checks,nom

def main():
    R.verify_freeze();index=R.read(R.HERE/'ledger-index13.json');records=R.Records(index);out=R.read(R.HERE/'results13.json');reg=R.F.registry();by={c.id:c for c in reg};B,_=R.D.load()
    assert len(out['trials'])==len(reg)*len(B)
    parents=events=0
    for key in records:
        r=records[key];cid,u=key.split('|');c=by[cid];sp=R.E.L4.spec_of(B[u][0])
        for sc,days in r['days'].items():
            assert R.R12.metrics(days)==r['metrics'][sc]
            for d in days:
                assert round(sum(p['net'] for p in d['parents']),2)==d['net']
                for p in d['parents']:
                    buys=[e for e in p['events'] if e['side']=='BUY'];sells=[e for e in p['events'] if e['side']=='SELL']
                    assert buys and sum(e['lots'] for e in sells)<=p['lots'] and len(sells)<=p['lots']
                    assert all(e['i']>e['decision_i'] for e in sells)
                    fees=round(sum(e['fees'] for e in p['events']),2);assert abs(fees-p['fees'])<.011
                    net=round(sum(e['price']*e['lots']*sp.lot for e in sells)-sum(e['price']*e['lots']*sp.lot for e in buys)-fees-p.get('assumed_writeoff',0),2)
                    assert abs(net-p['net'])<.035,(key,net,p['net']);assert p['reserve']<=p['room']+.025
                    for e in p['events']:
                        assert abs(R.E.L4.fee(sp,e['price'],e['lots']*sp.lot,e['side']=='BUY')-e['fees'])<.011
                        events+=1
                    parents+=1
        for w in r['wallet'].values():
            P=W=peak=0.
            for d in w['days']:
                D=peak-P;base=0. if D>=4000 else .25 if D>=3000 else .5 if D>=1500 else 1.
                expected=base
                if c.family=='EN148':
                    mode=c.settings.get('risk_control','')
                    if mode=='STATIC':expected=base*c.settings['fraction']
                    elif mode!='STEPS':expected=min(base,max(0.,1-D/4000)**c.settings['power'])
                assert abs(d['scale']-expected)<1e-10,(key,d)
                if base==0:assert d['trades']==0,(key,d)
                P=round(P+d['net'],2);peak=max(peak,P);W=round(max(W,.5*max(P,0.)),2)
                assert P==d['P'] and W==d['W']
            assert w['P']==P and w['swept']==W and w['wallet']==round(30000+P-W,2)
    checks,nom=derive_checks(records,reg);assert checks==out['checks'] and nom==out['nominated']
    sampled=[]
    for family in range(146,161):
        keys=[k for k in records if by[k.split('|')[0]].kind=='CELL' and by[k.split('|')[0]].family=='EN'+str(family) and k.endswith('|NIFTY')]
        choices=list(dict.fromkeys(keys[i] for i in (0,len(keys)//2,len(keys)-1))) if keys else []
        ctl=next((k for k in records if by[k.split('|')[0]].family=='EN'+str(family) and by[k.split('|')[0]].kind=='CONTROL' and k.endswith('|NIFTY')),None)
        if ctl:choices.append(ctl)
        sampled+=choices
    sampled += [k for k in records if k.startswith('REF:')]
    for key in sampled:
        cid,u=key.split('|');fresh=R.score_one(B[u],by[cid]);saved=records[key]
        assert R.clean(fresh)==saved,key
        print('verified',key,flush=True)
    assert R.sha(R.HERE/'anatomy13.json.gz')==R.read(R.HERE/'archive13.json')['sha256']
    R.atomic(R.HERE/'verification13.json',dict(status='PASS',ledgers=len(records),parent_identities=parents,event_fees=events,fresh_sampled_reruns=sampled,independent_nomination=True,nominated=nom,source_sha256=R.source_sha(__file__),limits='same-simulator reruns and inherited bar proxies, not broker fill or forward profitability proof'))
    print('VERIFICATION PASS',flush=True)

if __name__=='__main__':main()

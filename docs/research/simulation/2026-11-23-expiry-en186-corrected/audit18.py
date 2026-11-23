"""Separate screen/allowance reconstruction and canonical alias replay audit."""
from collections import Counter,defaultdict
import math
import run18 as Q

def signatures(d):
    pids={p['pid']:(g['cid'],p['j']) for g in d['groups'] for p in g['positions']};rows=defaultdict(list)
    for e in d['bank']['events']:
        campaign,j=pids[e['pid']];rows[campaign].append((e['i'],e['side'],j,e['lots'],e['price'],e['fees']))
    return {cid:tuple(v) for cid,v in rows.items()}

def independent_pair(a,b):
    assert [v['day'] for v in a]==[v['day'] for v in b]
    dif=[];changed=active=0;years=set();active_days=set();active_years=set()
    for x,y in zip(a,b):
        dif.append(int(round(x['net']*100))-int(round(y['net']*100)));xs=signatures(x);ys=signatures(y)
        left=Counter(xs.values());right=Counter(ys.values());n=max(sum((left-right).values()),sum((right-left).values()));changed+=n
        if n:years.add(x['day'][:4])
        available=list(ys.values());eligible=[]
        for cid,s in xs.items():
            if s in available:available.remove(s);continue
            gs=[g for g in x['groups'] if g['cid']==cid];actions={e['kind'] for g in gs for e in g['mechanisms']}
            if any(v in actions for v in ('ADD_FILLED','BANK_FILLED','DAMAGE_TRIM','NET_LEASE_ARM','KEEP_INSTEAD_BANK')) or any(v.startswith('EXIT_NET_') for v in actions) or any(p['origin']=='REPLACEMENT17' for g in gs for p in g['positions']):eligible.append(cid)
        active+=len(eligible)
        if eligible:active_days.add(x['day']);active_years.add(x['day'][:4])
    total=sum(dif)
    return dict(sum=round(total/100,2),without_best=round((total-max([0,*dif]))/100,2),changed=changed,years=len(years),states=active,days=len(active_days),state_years=len(active_years),diffs=dif)

def allowance(s,cash,dd):
    ctrl=s['controller'];k=4 if ctrl=='PROPORTIONAL_4X' else 1
    mult=1. if ctrl=='LIQUID_FLOOR20000' else 0. if dd>=4000*k else .25 if dd>=3000*k else .5 if dd>=1500*k else 1.
    cents=min(int(round(s['day_ceiling']*mult*100)),cash)
    if s['cash_ceiling']=='ONE_THIRD_FREE':cents=min(cents,cash//3)
    if ctrl=='LIQUID_FLOOR20000':cents=min(cents,max(0,cash-2000000))
    return max(0,cents),mult

def audit():
    Q.verify_freeze();reg=Q.F.registry();cells=[c for c in reg if c.kind=='CELL'];records=Q.Records(Q.read(Q.HERE/'ledger-index18.json'));out=Q.read(Q.HERE/'results18.json');passing=[];checked=wallets=0
    for c in reg:
        s=Q.F.settings(c)
        scopes=('NIFTY','SENSEX','SENSEX_TRANSPORT','BOTH') if c.family==195 else ('NIFTY','SENSEX','SENSEX_TRANSPORT')
        for u in scopes:
            a=records[c.id+'|'+u]
            for sc,w in a['wallet'].items():
                cash=3000000;P=peak=vault=0;carry=False
                for row in w['days']:
                    assert row['result']['bank']['opening']==cash
                    budget,scale=allowance(s,cash,(peak-P)/100)
                    if carry:budget=0
                    assert budget==int(round(row['budget']*100)) and scale==row['scale']
                    before_vault=vault;P+=int(round(row['result']['net']*100));peak=max(peak,P);vault=max(vault,math.floor(s['sweep']*max(P,0)))
                    cash=3000000+P-vault;carry=carry or bool(row['result']['unresolved'])
                    assert cash==row['result']['bank']['cash']-(vault-before_vault)
                    assert (P,vault)==(int(round(row['P']*100)),int(round(row['W']*100)))
                assert P==int(round(w['P']*100)) and vault==int(round(w['swept']*100)) and cash==int(round(w['wallet']*100));wallets+=1
            if c.kind!='CELL':continue
            key=c.id+'|'+u;z=out['checks'][key];b=records[c.comparator+'|'+u];p=independent_pair(a['days']['adverse'],b['days']['adverse'])
            management=c.family in (187,188,189,191,193,196,200)
            support=p['states']>=10 and p['days']>=10 and p['state_years']>=2 if management else p['changed']>=20 and p['years']>=2
            money=dict(support=support,positive=all(a['wallet'][sc]['P']>0 for sc in ('ordinary','adverse')),
                no_halt=all(a['wallet'][sc]['halted']==0 for sc in ('ordinary','adverse')),
                resolved=all(a['metrics'][sc]['unresolved']==0 and all(v['result']['unresolved']==0 for v in a['wallet'][sc]['days']) for sc in ('ordinary','adverse')),
                paired=p['sum']>0,wallet=a['wallet']['adverse']['P']>b['wallet']['adverse']['P'],
                drawdown=a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd']+.005,
                recent=sum(p['diffs'][-40:])>=0,delay=independent_pair(a['entry_plus1'],b['entry_plus1'])['sum']>0,
                without_best=sum(round(v['net']*100) for v in a['days']['adverse'])-max([0,*[round(v['net']*100) for v in a['days']['adverse']]])>0,
                paired_without_best=p['without_best']>0)
            static={187:'UPFRONT',188:'SELL_ALL',192:'ALL_CORE',193:'LARGER_INITIAL',194:'FIXED_HIGH',196:'FIXED_ADD'}.get(c.family)
            if static:
                v=records[c.id+':'+static+'|'+u];d=independent_pair(a['days']['adverse'],v['days']['adverse'])
                money['static_sizing']=d['sum']>0 and a['wallet']['adverse']['P']>v['wallet']['adverse']['P'] and a['wallet']['adverse']['liq_dd']<=v['wallet']['adverse']['liq_dd']+.005
            neighbors=[]
            for n in cells:
                if n.family!=c.family:continue
                diff=[k for k in c.x if c.x[k]!=n.x[k]]
                if len(diff)!=1:continue
                levels={v.x[diff[0]] for v in cells if v.family==c.family}
                if all(isinstance(v,(int,float)) for v in levels):
                    levels=sorted(levels)
                    if abs(levels.index(c.x[diff[0]])-levels.index(n.x[diff[0]]))!=1:continue
                neighbors.append(independent_pair(records[n.id+'|'+u]['days']['adverse'],records[n.comparator+'|'+u]['days']['adverse'])['sum'])
            money['neighbours']=bool(neighbors) and sum(x>0 for x in neighbors)*3>=2*len(neighbors)
            assert money==z['checks'] and all(money.values())==z['passed'],key
            assert p['changed']==z['paired']['changed_parents'] and p['states']==z['paired']['management_states']
            assert (z['role']=='PRIMARY')==(u in ('NIFTY','SENSEX'));checked+=1
            if all(money.values()) and c.family!=186 and u in ('NIFTY','SENSEX'):
                path=tuple((d['day'],tuple(signatures(d).values())) for d in a['days']['adverse'])
                passing.append((-p['without_best'],a['wallet']['adverse']['liq_dd'],key,path))
    passing.sort(key=lambda x:x[:3]);selected=[];seen=set()
    for row in passing:
        if row[3] in seen:continue
        selected.append(row[2]);seen.add(row[3])
        if len(selected)==2:break
    assert selected==out['nominated']
    Q.atomic(Q.HERE/'independent-screens18.json',dict(status='PASS',candidate_cohorts=checked,wallet_allowances_checked=wallets,nominated=selected,source_sha=Q.source_sha(__file__)))
    print('INDEPENDENT SCREEN AUDIT PASS',checked,wallets,flush=True)

def aliases():
    Q.verify_freeze();books,_=Q.load();out=Q.read(Q.HERE/'results18.json');by={c.id:c for c in Q.F.registry()};records=Q.Records(Q.read(Q.HERE/'ledger-index18.json'));groups=defaultdict(list)
    for trial in out['trials']:
        if trial['status']!='ALIAS':continue
        cid,u=trial['key'].split('|')
        if u=='SENSEX_TRANSPORT':continue
        c=by[cid];groups[c.family,c.control,u].append(trial['key'])
    samples=list(dict.fromkeys(k for vs in groups.values() for k in (vs[0],vs[-1])))
    for key in samples:
        cid,u=key.split('|');assert Q.clean(Q.score_one(books[u],by[cid]))==records[key],key;print('alias reproduced',key,flush=True)
    Q.atomic(Q.HERE/'alias-verification18.json',dict(status='PASS',groups=len(groups),fresh_reruns=samples,source_sha=Q.source_sha(__file__)));print('ALIAS AUDIT PASS',len(samples),flush=True)

if __name__=='__main__':
    import sys
    {'screens':audit,'aliases':aliases}[sys.argv[1]]()

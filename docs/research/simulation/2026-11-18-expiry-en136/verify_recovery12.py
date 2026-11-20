"""Independent event arithmetic/population checks and fresh frozen-policy reruns."""
import hashlib,json
from collections import Counter,defaultdict
import recover12 as Q
R,F,D,L=Q.R,Q.F,Q.D,Q.L

def check_parent(p,lot):
    if 'children' in p:
        for ch in p['children']:check_parent(ch,lot)
        assert round(sum(ch['net'] for ch in p['children']),2)==p['net']
        assert sum(ch['lots'] for ch in p['children'])<=3
        return
    buys=[e for e in p['events'] if e['side']=='BUY'];sells=[e for e in p['events'] if e['side']=='SELL']
    assert buys and sum(e['lots'] for e in sells)<=sum(e['lots'] for e in buys)
    assert all(e['lots']>=1 and int(e['lots'])==e['lots'] for e in p['events'])
    for e in sells:
        if 'fill_second' in e:assert e['fill_second']>=e['decision_second']
        else:assert e['i']>e['decision_i']
    fees=round(sum(e['fees'] for e in p['events']),2)
    assert abs(fees-p['fees'])<.011
    expected=round(sum(e['price']*e['lots']*lot for e in sells)-sum(e['price']*e['lots']*lot for e in buys)-fees-p.get('assumed_writeoff',0.),2)
    assert abs(expected-p['net'])<.035,(expected,p['net'])
    assert p['reserve']<=p['room']+.025
    assert len(sells)<=p['lots']

def arithmetic(records):
    parents=0
    for key in records:
        r=records[key];lot=65 if key.endswith('|NIFTY') else 20
        assert R.ledger_hash(r['days'])==r['hash']
        for sc,days in r['days'].items():
            assert R.metrics(days)==r['metrics'][sc]
            for d in days:
                assert round(sum(p['net'] for p in d['parents']),2)==d['net']
                assert abs(sum(p['fees'] for p in d['parents'])-d['fees'])<.035
                for p in d['parents']:check_parent(p,lot);parents+=1
        for w in r['wallet'].values():
            net=swept=peak=0.
            for d in w['days']:
                assert d['scale']==R.E.lab9.scale_of(peak-net)
                net=round(net+d['net'],2);peak=max(peak,net);swept=round(max(swept,.5*max(net,0.)),2)
                assert d['P']==net and d['W']==swept
            assert w['P']==net and w['swept']==swept and w['wallet']==round(30000+net-swept,2)
    return parents

def independent_pair(a,b):
    bb={d['day']:d for d in b};v=[];years=defaultdict(float);changed=days=mechanism=0
    def sig(p):return json.dumps({k:z for k,z in p.items() if k not in ('mechanism','first_exit')},sort_keys=True)
    for d in a:
        z=bb[d['day']];delta=round(d['net']-z['net'],2);v.append(delta);years[d['day'][:4]]+=delta
        aa=Counter(sig(p) for p in d['parents']);cc=Counter(sig(p) for p in z['parents'])
        n=max(sum((aa-cc).values()),sum((cc-aa).values()));changed+=n;days+=bool(n)
        mechanism+=sum(bool(p.get('mechanism')) for p in d['parents'] if sig(p) not in cc)
    return dict(sum=round(sum(v),2),without_top2=round(sum(v)-sum(sorted(v,reverse=True)[:2]),2),changed_parents=changed,changed_days=days,mechanism=mechanism,years={k:round(z,2) for k,z in years.items()},diff=v)

def verify_checks(records,original,evaluation):
    pre=Q.read(Q.HERE/'preflight12.json');passing=[]
    for c in F.registry():
        if c.kind!='CELL' or c.id not in evaluation['checks']:continue
        r=records[c.id+'|NIFTY'];dates=set(r['dates']);base=original[c.deployable+'|NIFTY'];s=original['REF:S|NIFTY']
        sub=lambda ds:[d for d in ds if d['day'] in dates]
        pa=independent_pair(r['days']['adverse'],sub(base['days']['adverse']));ps=independent_pair(r['days']['adverse'],sub(s['days']['adverse']))
        ed=independent_pair(r['entry_plus1'],sub(base['entry_plus1']))
        recent=independent_pair(r['days']['adverse'][-40:],sub(base['days']['adverse'])[-40:])
        saved=evaluation['checks'][c.id]
        assert pa==saved['own'] and ps==saved['vs_S'] and ed==saved['entry_delay'],c.id
        w=r['wallet']['adverse'];ownw=r.get('comparators',{}).get(c.deployable,base['wallet']['adverse'])
        activation=pa['changed_days'] if c.family in ('EN136','EN139','EN145') else pa['mechanism']
        blocks=[sum(pa['diff'][i:i+20]) for i in range(0,len(pa['diff'])-19,20)]
        trained=c.family in ('EN141','EN144')
        chk=dict(support=pa['changed_parents']>=20 and activation>=5,positive_wallet=w['P']>0,
            no_halt=all(not a['halted'] for a in r['wallet'].values()),paired=all(a['sum']>0 and a['without_top2']>=0 for a in (pa,ps)),
            recent=recent['sum']>=0 and recent['changed_days']>=5,
            years=(len(blocks)>=3 and sum(x>=0 for x in blocks)>=2 and sum(blocks)>0 and r.get('supported_postfit',False)) if trained else sum(x>0 for x in pa['years'].values())>=3,
            drawdown=w['liq_dd']<=ownw['liq_dd'],delay=ed['sum']>0,controller=True,geometry=Q.geometry_eligible(c,pre))
        if c.family=='EN144':
            fixed={b:independent_pair(r['days']['adverse'],sub(original['REF:'+b+'|NIFTY']['days']['adverse'])) for b in ('S','T')}
            assert fixed==saved['vs_fixed']
            chk['controller']=r.get('supported_postfit',False) and all(x['sum']>0 for x in fixed.values()) and all(w['P']>r['comparators']['REF:'+b]['P'] for b in ('S','T'))
        assert chk==saved['checks'] and all(chk.values())==saved['passed'],c.id
        if all(chk.values()):passing.append((min(pa['without_top2'],ps['without_top2']),w['liq_dd'],c.id,r['hash']))
    passing.sort(key=lambda x:(-x[0],x[1],x[2]));chosen=[];seen=set()
    for _,_,cid,h in passing:
        if h not in seen:chosen.append(cid);seen.add(h)
        if len(chosen)==2:break
    assert chosen==evaluation['nominated']

def main():
    Q.verify_source();state=Q.read(Q.CACHE/'state.json');original=Q.Records(state['index'])
    assert len(state['done'])==len(F.registry())*2==len(set(state['done']))
    parents=arithmetic(original)
    result=Q.read(Q.HERE/'results12.json')
    rawchecks,rawn=R.nomination(original,F.registry())
    assert R.clean(rawchecks)==result['checks'] and rawn==result['nominated']
    ev=Q.read(Q.HERE/'evaluation12.json');corrected=Q.Records(ev['corrected_index']);parents+=arithmetic(corrected)
    combined=Q.Records(dict(state['index'],**ev['corrected_index']));verify_checks(combined,original,ev)
    archive=Q.read(Q.HERE/'archive12.json');assert D.sha(Q.HERE/archive['file'])==archive['sha256']
    B,_=D.load();by={c.id:c for c in F.registry()};models={};chosen=[]
    for family in range(136,146):
        keys=[k for k in original if by[k.split('|')[0]].family=='EN'+str(family) and by[k.split('|')[0]].kind=='CELL']
        chosen+=list(dict.fromkeys(keys[i] for i in (0,len(keys)//2,len(keys)-1))) if keys else []
        ctl=next((k for k in original if by[k.split('|')[0]].family=='EN'+str(family) and by[k.split('|')[0]].kind=='CONTROL'),None)
        if ctl:chosen.append(ctl)
    chosen += [k for k in original if k.startswith('REF:')]
    for key in chosen:
        cid,u=key.split('|');c=by[cid];ms=Q.model_for(B,c,models)
        book=Q.trained_book(B,c,ms) if ms is not None else R.build_book(B,c,u)
        fresh=R.score_config(book,c,ms);saved=original[key]
        for field in ('days','metrics','wallet','entry_plus1','sell_plus1','seconds_delay','hash'):
            assert R.clean(fresh[field])==saved[field],(key,field)
        print('verified',key,flush=True)
    postfit=[]
    for key in list(corrected)[::max(1,len(corrected)//3)][:3]:
        c=by[key.split('|')[0]];ms=Q.model_for(B,c,models);book=Q.trained_book(B,c,ms,'supported');r=R.score_config(book,c,ms)
        for field in ('days','metrics','wallet','entry_plus1','sell_plus1','seconds_delay','hash'):assert R.clean(r[field])==corrected[key][field],(key,field)
        assert not book or book[0].day==Q.read(Q.HERE/'preflight12.json')['model_feasibility'][c.id.split(':',2)[0]+':'+c.id.split(':')[1]]['first_supported']
        postfit.append(key)
    transport=Q.read(Q.HERE/'transport12.json');assert transport['expected_dates']==Q.expected_transport(D.metadata())
    counted={d['day'] for d in transport['excluded']}|{d['day'] for d in transport['controls']['native']['days']}
    assert counted==set(transport['expected_dates'])
    for v in transport['controls'].values():assert R.metrics(v['days'])==v['metrics']
    Q.atomic(Q.HERE/'verification-recovery12.json',dict(status='PASS',original_ledgers=len(original),postfit_ledgers=len(corrected),parent_identities=parents,
        original_sampled_reruns=chosen,postfit_sampled_reruns=postfit,nominees=ev['nominated'],selection_independently_rederived=True,
        source_hash=R.source_sha(__file__),limits='OHLC execution proxies; same-simulator reruns are not a second fill model; interrupted execution disclosed'))
    print('VERIFICATION PASS',flush=True)

if __name__=='__main__':main()

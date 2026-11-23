"""Independent cash/inventory, clocks, fees, wallet and low-mark audit."""
from decimal import Decimal,ROUND_HALF_EVEN
from collections import Counter
import run15 as R
import verify_marks14 as MARK

def parent(p,t,sp):
    cash=0.;qty=0;fees=0.;sells=0
    for e in p['events']:
        lots=e['lots'];assert isinstance(lots,int) and lots>0
        amount=e['price']*lots*sp.lot;buy=e['side']=='BUY';qty+=lots if buy else -lots
        assert qty>=0
        cash+=(-amount if buy else amount)-e['fees'];fees+=e['fees'];sells+=not buy
        rate=sp.buy_rate if buy else sp.sell_rate
        expected=float((Decimal(str(sp.order))+Decimal(str(e['price']))*lots*sp.lot*Decimal(str(rate))).quantize(Decimal('.01'),rounding=ROUND_HALF_EVEN))
        assert abs(expected-e['fees'])<.01001
        assert e['i']>e['decision_i']
        assert t.minute[e['i']]-1>=t.minute[e['decision_i']]
    assert abs(cash-p['net'])<.04 and abs(fees-p['fees'])<.011
    assert qty==p.get('open',0) and (not qty or p.get('unresolved'))
    assert sells<=p['lots'] and p['reserve']<=p['room']+.025
    assert p['entry_minute15']==float(t.minute[p['entry_i']]-1)
    for m in p.get('mechanisms15',[]):assert m['i']>=p['entry_i']
    return len(p['events'])

def independent_flags(a,b,z):
    # Independently derive financial gates directly from day receipts, not pair().
    aa=a['days']['adverse'];bb=b['days']['adverse'];assert [d['day'] for d in aa]==[d['day'] for d in bb]
    dif=[round(x['net']-y['net'],2) for x,y in zip(aa,bb)];delay=sum(round(x['net']-y['net'],2) for x,y in zip(a['entry_plus1'],b['entry_plus1']))
    f=z['checks'];eps=.005
    assert f['paired']==(sum(dif)>eps)
    assert f['paired_without_best']==(sum(dif)-max([0.,*dif])>eps)
    assert f['without_best']==(sum(d['net'] for d in aa)-max([0.,*[d['net'] for d in aa]])>eps)
    assert f['recent']==(sum(dif[-40:])>=-eps)
    assert f['delay']==(delay>eps)
    assert f['wallet']==(a['wallet']['adverse']['P']>b['wallet']['adverse']['P'])
    assert f['drawdown']==(a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd']+.005)
    assert f['positive']==all(a['wallet'][s]['P']>0 for s in ('ordinary','adverse'))
    assert f['no_halt']==all(not a['wallet'][s]['halted'] for s in ('ordinary','adverse'))
    return 10

def main():
    R.verify_freeze();books,_=R.D.load();reg=R.F.registry();R.S.prepare_nulls(books,reg);by={c.id:c for c in reg};tapes={u:{t.day:t for t in b} for u,b in books.items()}
    records=R.Records(R.read(R.HERE/'ledger-index15.json'));parents=events=paths=marks=0
    for key in records:
        cid,u=key.split('|');c=by[cid];a=records[key];sp=R.E.L4.spec_of(books[u][0])
        for sc,ds in a['days'].items():
            assert R.R.O.R12.metrics(ds)==a['metrics'][sc]
            for d in ds:
                assert abs(sum(p['net'] for p in d['parents'])-d['net'])<.03 and d['net']>=-2500.05
                for p in d['parents']:events+=parent(p,tapes[u][d['day']],sp);parents+=1
        for sc,w in a['wallet'].items():
            total=peak=swept=dd=0.
            for d in w['days']:
                gap=peak-total;scale=0 if gap>=4000 else .25 if gap>=3000 else .5 if gap>=1500 else 1.
                assert scale==d['scale']
                if not scale:assert d['trades']==0
                for p in d['parents']:events+=parent(p,tapes[u][d['day']],sp);parents+=1
                mark=MARK.worst(tapes[u][d['day']],d['parents'],sp);dd=max(dd,peak-total-min(0,mark));total=round(total+d['net'],2);peak=max(peak,total);swept=round(max(swept,.5*max(total,0)),2)
                assert (total,swept)==(d['P'],d['W']);marks+=1
            assert total==w['P'] and swept==w['swept'] and round(30000+total-swept,2)==w['wallet']
            assert abs(round(dd,2)-w['liq_dd'])<.025,(key,sc,dd,w['liq_dd']);paths+=1
    out=R.read(R.HERE/'results15.json');checks,noms=__import__('evaluate15').evaluate(records,reg);assert checks==out['checks'] and noms==out['nominated'];gates=0
    for key,z in checks.items():
        if 'checks' in z:gates+=independent_flags(records[key],records[z['comparator']],z)
    samples=[]
    for f in range(171,181):
        cs=[c for c in reg if c.kind=='CELL' and c.family=='EN'+str(f)]
        for u,b in books.items():
            if not cs or R.F.gate(cs[0],u):continue
            if u=='SENSEX_TRANSPORT':continue
            for c in (cs[0],cs[len(cs)//2],cs[-1]):samples.append(c.id+'|'+u)
    samples.extend(k for k in records if k.startswith('REF:'))
    samples.extend(out['nominated'])
    for f in range(171,181):
        valid=[key for key,z in checks.items() if key.startswith('EN'+str(f)+':') and z.get('role')=='PRIMARY' and key in records]
        if valid:samples.append(max(valid,key=lambda k:records[k]['wallet']['adverse']['P']))
    samples=list(dict.fromkeys(samples))
    for key in samples:
        cid,u=key.split('|');assert R.clean(R.score_one(books[u],by[cid]))==records[key],key;print('reproduced',key,flush=True)
    assert R.sha(R.HERE/'ledgers15.json.gz')==R.read(R.HERE/'archive15.json')['sha256']
    R.atomic(R.HERE/'verification15.json',dict(status='PASS',ledgers=len(records),parent_cashflows=parents,fee_events=events,wallet_paths=paths,day_marks=marks,independent_financial_gates=gates,fresh_reruns=samples,nominated=noms,source_sha=R.source_sha(__file__)))
    print('VERIFICATION15 PASS',len(records),paths,marks,flush=True)

if __name__=='__main__':main()

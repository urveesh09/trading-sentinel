"""Separate absolute ledger and chronological union-wallet verification."""
import run16 as R
import verify15 as CHECK

def main():
    R.verify_freeze();books,_=R.load();reg=R.F.registry();R.S.prepare_nulls(books,reg);by={c.id:c for c in reg};records=R.Records(R.read(R.HERE/'ledger-index16.json'));parents=events=paths=marks=0
    for key in records:
        cid,u=key.split('|');c=by[cid];a=records[key];book=R.book_for(books,u,c);tapes={t.day:t for t in book};assert len(book)==len(tapes)
        for sc,ds in a['days'].items():
            assert [d['day'] for d in ds]==[t.day for t in book];assert R.R.O.R12.metrics(ds)==a['metrics'][sc]
            for d in ds:
                t=tapes[d['day']];sp=R.E.L4.spec_of(t);assert d['net']>=-2500.05 and abs(sum(p['net'] for p in d['parents'])-d['net'])<.03
                assert len({p['underlying16'] for p in d['parents']})<=1
                for p in d['parents']:
                    assert p['underlying16']==t.und;events+=CHECK.parent(p,t,sp);parents+=1
        for sc,w in a['wallet'].items():
            total=peak=swept=dd=0.
            for d in w['days']:
                t=tapes[d['day']];sp=R.E.L4.spec_of(t);gap=peak-total;scale=0 if gap>=4000 else .25 if gap>=3000 else .5 if gap>=1500 else 1.
                assert scale==d['scale'];assert d['net']>=-min(30000+total-swept,2500*scale)-.05
                if not scale:assert not d['trades']
                for p in d['parents']:events+=CHECK.parent(p,t,sp);parents+=1
                low=CHECK.MARK.worst(t,d['parents'],sp);dd=max(dd,peak-total-min(0,low));total=round(total+d['net'],2);peak=max(peak,total);swept=round(max(swept,.5*max(total,0)),2)
                assert (total,swept)==(d['P'],d['W']);marks+=1
            assert total==w['P'] and swept==w['swept'] and round(30000+total-swept,2)==w['wallet'] and abs(round(dd,2)-w['liq_dd'])<.025;paths+=1
    out=R.read(R.HERE/'results16.json');checks,noms=__import__('evaluate16').evaluate(records,reg);assert checks==out['checks'] and noms==out['nominated'];gates=0
    for key,z in checks.items():
        if 'checks' in z:gates+=CHECK.independent_flags(records[key],records[z['comparator']],z)
    samples=[]
    for f in range(181,186):
        cs=[c for c in reg if c.kind=='CELL' and c.family=='EN'+str(f)]
        for u in books:
            if R.F.gate(cs[0],u) or u=='SENSEX_TRANSPORT':continue
            samples.extend(c.id+'|'+u for c in (cs[0],cs[len(cs)//2],cs[-1]))
    samples.extend(k for k in records if k.startswith('REF:'));samples.extend(out['nominated'])
    for f in range(181,186):
        keys=[k for k,z in checks.items() if k.startswith('EN'+str(f)+':') and z['role']=='PRIMARY' and k in records]
        if keys:samples.append(max(keys,key=lambda k:records[k]['wallet']['adverse']['P']))
    samples=list(dict.fromkeys(samples))
    for key in samples:
        cid,u=key.split('|');assert R.clean(R.score_one(books[u],by[cid]))==records[key],key;print('reproduced',key,flush=True)
    assert R.sha(R.HERE/'ledgers16.json.gz')==R.read(R.HERE/'archive16.json')['sha256']
    R.atomic(R.HERE/'verification16.json',dict(status='PASS',ledgers=len(records),parent_cashflows=parents,fee_events=events,wallet_paths=paths,day_marks=marks,independent_financial_gates=gates,fresh_reruns=samples,nominated=noms,restricted_union_book=True,source_sha=R.source_sha(__file__)))
    print('VERIFICATION16 PASS',len(records),paths,marks,flush=True)

if __name__=='__main__':main()

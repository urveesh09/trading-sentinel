"""Registered runner-clock diagnostic correction; preserve all original15 ledgers."""
import run16 as R
import manage15 as LEGACY
import manage16 as FIX
import verify15 as CHECK
import evaluate15 as EVAL

def main():
    R.verify_freeze();A=R.A;A.verify_freeze();books,_=A.D.load();reg=A.F.registry();by={c.id:c for c in reg}
    raw=A.Records(A.read(A.HERE/'ledger-index15.json'));cases=runner_events=0
    for key in raw:
        cid,u=key.split('|')
        if by[cid].kind=='REFERENCE':continue
        a=raw[key]
        for ds in [*a['days'].values(),a['entry_plus1'],a['sell_plus1']]:
            for d in ds:
                for p in d['parents']:
                    assert not any(e.get('reason') in ('TARGET_BASE','PUT_RUNNER') for e in p['events']),key
        for w in a['wallet'].values():
            for d in w['days']:
                for p in d['parents']:assert not any(e.get('reason') in ('TARGET_BASE','PUT_RUNNER') for e in p['events']),key
        cases+=1
    assert all(c.comparator not in ('REF:N','REF:B1') for c in reg if c.kind=='CELL')
    corrected={};checks=[];saved=LEGACY.native
    try:
        LEGACY.native=FIX.native
        for cid in ('REF:N','REF:B1'):
            for u,book in books.items():
                key=cid+'|'+u
                if key not in raw:continue
                a=A.clean(A.score_one(book,by[cid]));corrected[key]=a
                sp=A.E.L4.spec_of(book[0]);tapes={t.day:t for t in book}
                for ds in a['days'].values():
                    for d in ds:
                        for p in d['parents']:CHECK.parent(p,tapes[d['day']],sp)
                for sc,w in a['wallet'].items():
                    total=peak=dd=swept=0.
                    for d in w['days']:
                        for p in d['parents']:CHECK.parent(p,tapes[d['day']],sp)
                        mark=CHECK.MARK.worst(tapes[d['day']],d['parents'],sp);dd=max(dd,peak-total-min(0,mark));total=round(total+d['net'],2);peak=max(peak,total);swept=round(max(swept,.5*max(total,0)),2)
                    assert total==w['P'] and abs(round(dd,2)-w['liq_dd'])<.025 and swept==w['swept']
                checks.append(dict(key=key,original=raw[key]['metrics'],corrected=a['metrics'],original_wallet={s:{k:v for k,v in z.items() if k!='days'} for s,z in raw[key]['wallet'].items()},corrected_wallet={s:{k:v for k,v in z.items() if k!='days'} for s,z in a['wallet'].items()}))
                print('corrected reference',key,flush=True)
    finally:LEGACY.native=saved
    class View:
        def __contains__(self,k):return k in raw
        def __getitem__(self,k):return corrected.get(k) if k in corrected else raw[k]
    prior=A.read(A.HERE/'results15.json');ev,noms=EVAL.evaluate(View(),reg);assert ev==prior['checks'] and noms==prior['nominated']
    R.atomic(R.HERE/'corrected-references15.json.gz',corrected)
    R.atomic(R.HERE/'reference-audit16.json',dict(status='PASS',original15_preserved=True,nonreference_records_checked=cases,candidate_partial_runner_events=runner_events,candidate_financial_results_and_nominations_unchanged=True,corrected_keys=list(corrected),comparisons=checks,source_sha=R.source_sha(__file__)))
    print('REFERENCE AUDIT PASS',cases,len(corrected),flush=True)

if __name__=='__main__':main()

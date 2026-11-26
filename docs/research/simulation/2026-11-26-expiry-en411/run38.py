"""Counts, immutable freeze, scores and earlier-only integration. No live services."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
import hashlib
import importlib.metadata
import json
import shutil
import sys
import time

import round38 as Q
from round38 import HERE, ROOT, R, REG, LOCAL, PREV

FILES=('PLAN.md','round38.py','run38.py','test38.py','verify38.py','report38.py')


def digest(x):
    return hashlib.sha256(json.dumps(Q.clean(x),sort_keys=True,separators=(',',':')).encode()).hexdigest()


def path_for(cid,u):
    return LOCAL/'ledgers'/(hashlib.sha256(f'{cid}|{u}'.encode()).hexdigest()[:24]+'.json.gz')


def original_reference(u):
    i=R.read(Q.P.HERE/'ledger-index34.json')
    key=f'REF34:B|MINUTE|{u}|PRIMARY'
    p=Q.P.CACHE/i[key]['file']
    assert Q.sha(p)==i[key]['sha256']
    return R.read(p)


def read_case(cid,u):
    return R.read(path_for(cid,u))


def preflight():
    assert not (HERE/'freeze.json').exists()
    Q.Run.verify_freeze()
    audit={}
    for name in ('book-results.json','portfolio-results.json','ledger-index.json','volume-results.json','morning-results.json','residual-results.json'):
        z=R.read(PREV/name); n=0
        folder={'book-results.json':'book','portfolio-results.json':'portfolio-v2','ledger-index.json':'ledgers',
                'volume-results.json':'volume','morning-results.json':'morning','residual-results.json':'residual'}[name]
        for v in z.values():
            if isinstance(v,dict) and 'file' in v and 'sha256' in v:
                p=PREV/'_local'/folder/v['file']
                assert Q.sha(p)==v['sha256'],str(p)
                n+=1
        audit[name]=dict(sha256=Q.sha(PREV/name),verified_files=n)
    parity={}
    for u,book in Q.Run.books().items():
        ref=original_reference(u)
        count=0
        for arm in ('ordinary','adverse'):
            for t,prior in zip(book,ref['days'][arm],strict=True):
                full,row=Q.replay(t,REG['B'],arm,budget=R.OLD29.budget0(Q.settings(REG['B'])))
                assert Q.clean(Q.R.OLD29.P18.trim(full))==prior,(u,t.day,arm)
                count+=1
            wallet_rows, stats=Q.simulate(book,REG['B'],arm,'PRIMARY')
            prior_wallet=ref['wallet'][arm]
            assert (stats['net'],stats['cash'],stats['vault'],stats['marked_drawdown'])==(prior_wallet['P'],prior_wallet['wallet'],prior_wallet['swept'],prior_wallet['liq_dd'])
            for actual, old in zip(wallet_rows,prior_wallet['days'],strict=True):
                assert (actual['day'],actual['net'],actual['opening'],actual['cash'],actual['budget'])==(old['day'],old['result']['net'],old['result']['bank']['opening'],old['result']['bank']['cash'],round(old['budget']*100))
                count+=1
        parity[u]=count
    free=shutil.disk_usage(HERE).free
    assert free>12*2**30
    tests=R.read(HERE/'tests.json')
    assert tests['status']=='PASS'
    assert tests['sources']=={n:Q.sha(HERE/n) for n in tests['sources']}
    R.atomic(HERE/'preflight.json',dict(status='PASS',ancestor_ledger_hashes=audit,full_record_reference_parity=parity,
        evidence=Q.Run.evidence(),free_bytes=free,local_storage_limit=2*2**30,
        no_new_strategy_score_inspected=True,tests=Q.sha(HERE/'tests.json')))
    R.atomic(HERE/'freeze.json',dict(source={n:Q.sha(HERE/n) for n in FILES},
        receipts={n:Q.sha(HERE/n) for n in ('tests.json','preflight.json')},
        ancestors=Q.Run.ancestor_sources(),registry={k:asdict(c) for k,c in REG.items()},
        head=Q.git('rev-parse','HEAD'),python=sys.version,
        packages={n:importlib.metadata.version(n) for n in ('numpy','pandas','scipy','scikit-learn')},
        exposure='All dates previously studied. Executable freeze precedes this new score. No fresh evidence or promotion.'))
    print('PASS counts/hash/parity preflight; executable freeze ready',parity,flush=True)


def guard():
    z=R.read(HERE/'freeze.json')
    for n,h in (z['source']|z['receipts']).items():
        assert Q.sha(HERE/n)==h,n
    for n,h in z['ancestors'].items():
        assert Q.sha(ROOT/n)==h,n
    assert z['registry']==Q.clean({k:asdict(c) for k,c in REG.items()})
    assert z['python']==sys.version
    assert not Q.git('status','--porcelain','--',*(str(HERE/n) for n in (*FILES,'freeze.json','tests.json','preflight.json')))
    assert Q.Run.evidence()==R.read(HERE/'preflight.json')['evidence']
    return z


def select_prior(c,u,book):
    window=60 if c.x['profile']=='PRIOR60' else 120
    candidates=[k for k,v in REG.items() if 411<=v.family<=419]
    base=read_case('B',u)
    books={k:read_case(k,u) for k in candidates}
    out=[]; logs=[]
    for n,t in enumerate(book):
        start=max(0,n-window); rank=[]
        for k,z in books.items():
            delta={a:[round(z['independent'][a][j]['net']-base['independent'][a][j]['net'],2) for j in range(start,n)]
                   for a in ('ordinary','adverse')}
            changed=len({j for a in delta for j,v in enumerate(delta[a]) if v!=0})
            if changed<4:
                continue
            scores=[]
            for a,values in delta.items():
                negative=[min(v,0) for v in values]
                score=sum(values)/max(1,len(values))-.5*abs(sum(negative))/max(1,len(values))
                scores.append(score)
            value=min(scores)
            if value>0:
                rank.append((-value,k,changed))
        rank.sort()
        chosen=rank[0][1] if rank else 'B'
        out.append(chosen)
        logs.append(dict(day=t.day,prior_start=book[start].day if n else None,prior_end=book[n-1].day if n else None,
                         chosen=chosen,eligible=len(rank),score=-rank[0][0] if rank else None,
                         changed_dates=rank[0][2] if rank else 0))
    return out,logs


def worker(args):
    cid,u=args; c=REG[cid]; book=Q.Run.books()[u]
    dest=path_for(cid,u)
    assert not dest.exists(),str(dest)
    reference=read_case('B',u)['independent'] if cid!='B' else None
    choices,choice_log=(select_prior(c,u,book) if c.family==420 and c.x['profile'].startswith('PRIOR') else (None,[]))
    z=dict(id=cid,underlying=u,independent={},wallets={},selection=choice_log)
    summary={}
    for arm in Q.ARMS:
        days,stats=Q.simulate(book,c,arm,reference=reference,selections=choices)
        z['independent'][arm]=days
        summary[arm]=dict(independent=stats,wallets={})
        if arm in ('ordinary','adverse','initial_plus1'):
            z['wallets'][arm]={}
            for ctl in Q.CTLS:
                rows,s=Q.simulate(book,c,arm,ctl,reference,choices)
                z['wallets'][arm][ctl]=rows
                summary[arm]['wallets'][ctl]=s
    R.atomic(dest,Q.clean(z))
    # Atomic per-job completion, enabling inspection/recovery without replacing scores.
    receipt=dict(id=cid,underlying=u,file=dest.name,sha256=Q.sha(dest),summary=summary)
    R.atomic(dest.with_suffix('.receipt.json'),Q.clean(receipt))
    return f'{cid}|{u}',receipt


def score(workers):
    guard()
    assert not (HERE/'ledger-index.json').exists()
    (LOCAL/'ledgers').mkdir(parents=True,exist_ok=False)
    index={}
    for u in Q.Run.books():
        k,z=worker(('B',u)); index[k]=z
    jobs=[(k,u) for k,v in REG.items() if v.family!=420 and k!='B' for u in Q.Run.books()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for k,z in pool.map(worker,jobs,chunksize=1):
            index[k]=z
            print('Completed',k,flush=True)
    jobs=[(k,u) for k,v in REG.items() if v.family==420 for u in Q.Run.books()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for k,z in pool.map(worker,jobs,chunksize=1):
            index[k]=z
            print('Completed',k,flush=True)
    guard()
    used=sum(p.stat().st_size for p in LOCAL.rglob('*') if p.is_file())
    assert used<2*2**30
    R.atomic(HERE/'ledger-index.json',Q.clean(index))
    print('Score complete',len(index),'books;',used,'local bytes',flush=True)


if __name__=='__main__':
    command=sys.argv[1]
    if command=='preflight': preflight()
    elif command=='score': score(int(sys.argv[2]) if len(sys.argv)>2 else 3)
    else: raise ValueError(command)

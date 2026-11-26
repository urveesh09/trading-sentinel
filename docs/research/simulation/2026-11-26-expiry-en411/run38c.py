"""Final versioned score lane: no old source, index or raw evidence overwritten."""
from concurrent.futures import ProcessPoolExecutor
import sys
import round38c as V
from round38c import Q,Run

FILES=('round38c.py','run38c.py','test38c.py','verify38c.py','report38c.py','RECOVERY_V3.md')


def preflight():
    V.BASE_GUARD()
    assert not (Q.HERE/'freeze-v3.json').exists()
    t=Q.read(Q.HERE/'tests-v3.json')
    assert t['status']=='PASS' and t['sources']=={n:Q.sha(Q.HERE/n) for n in t['sources']}
    Q.atomic(Q.HERE/'freeze-v3.json',dict(parent=Q.sha(Q.HERE/'freeze-v2.json'),
        files={n:Q.sha(Q.HERE/n) for n in (*FILES,'tests-v3.json')},head=Q.git('rev-parse','HEAD'),
        correction='EN412 fee sizing uses effective entry limit and current planned capacity; parameters unchanged.'))
    print('V3 freeze ready: exact-quantity correction only',flush=True)


def score(workers):
    V.guard()
    assert not (Q.HERE/'ledger-index-v3.json').exists()
    (Q.LOCAL/'ledgers').mkdir(parents=True,exist_ok=False)
    index={}
    for u in Q.Run.books():
        k,z=Run.worker(('B',u));index[k]=z
    jobs=[(k,u) for k,c in Q.REG.items() if c.family!=420 and k!='B' for u in Q.Run.books()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for k,z in pool.map(Run.worker,jobs,chunksize=1):index[k]=z;print('Completed V3',k,flush=True)
    jobs=[(k,u) for k,c in Q.REG.items() if c.family==420 for u in Q.Run.books()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for k,z in pool.map(Run.worker,jobs,chunksize=1):index[k]=z;print('Completed V3',k,flush=True)
    V.guard()
    # Byte identity is mandatory for every unaffected accepted V2 profile.
    old=V.BASE_READ(Q.HERE/'ledger-index.json')
    unchanged=[]
    for key,z in index.items():
        cid=key.split('|')[0]
        if Q.REG[cid].family not in (412,420):
            assert z['sha256']==old[key]['sha256'],key
            unchanged.append(key)
    Q.atomic(Q.HERE/'ledger-index-v3.json',Q.clean(index))
    Q.atomic(Q.HERE/'v3-unchanged-parity.json',dict(status='PASS',byte_identical_unaffected=unchanged))
    print('V3 completed',len(index),'books;',len(unchanged),'unaffected ledgers byte-identical',flush=True)


if __name__=='__main__':
    if sys.argv[1]=='preflight':preflight()
    elif sys.argv[1]=='score':score(int(sys.argv[2]) if len(sys.argv)>2 else 3)
    else:raise ValueError(sys.argv[1])

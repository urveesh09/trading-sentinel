"""Versioned recovery driver: preflight then commit then unchanged finite score."""
from dataclasses import asdict
import sys
import round38b as V
from round38b import Q,Run

FILES=('round38b.py','run38b.py','test38b.py','verify38b.py','report38b.py','RECOVERY_V2.md')


def preflight():
    V.BASE_GUARD()
    assert not (Q.HERE/'freeze-v2.json').exists()
    tests=Q.read(Q.HERE/'tests-v2.json')
    assert tests['status']=='PASS' and tests['sources']=={n:Q.sha(Q.HERE/n) for n in tests['sources']}
    counts={}; parity={}
    central=Q.Case('CTL:EXPLICIT_B',411,dict(gate=.6,chase=.01))
    for u,book in Q.Run.books().items():
        counts[u]={}
        for gate in (.55,.60,.65):
            c=Q.Case('CTL:COUNT:'+str(gate),411,dict(gate=gate,chase=.01))
            shape=[[(i,p['d']) for i,p in V.source(t,c).items()] for t in book]
            counts[u][str(gate)]=dict(events=sum(map(len,shape)),shape_hash=Run.digest(shape))
        assert counts[u]['0.55']['shape_hash']!=counts[u]['0.65']['shape_hash']
        n=0
        for t in book:
            for arm in ('ordinary','adverse'):
                a,_=V.BASE_REPLAY(t,Q.REG['B'],arm)
                b,_=Q.replay(t,central,arm)
                assert Q.clean(Q.R.OLD29.P18.trim(a))==Q.clean(Q.R.OLD29.P18.trim(b)),(u,t.day,arm)
                n+=1
        parity[u]=n
    Q.atomic(Q.HERE/'preflight-v2.json',dict(status='PASS',source_event_counts=counts,central_explicit_parity=parity,
                                           no_new_profit_summaries_inspected=True))
    Q.atomic(Q.HERE/'freeze-v2.json',dict(parent=Q.sha(Q.HERE/'freeze.json'),files={n:Q.sha(Q.HERE/n) for n in (*FILES,'tests-v2.json','preflight-v2.json')},
         head=Q.git('rev-parse','HEAD'),registry={k:asdict(c) for k,c in Q.REG.items()}))
    print('V2 source binding and central parity PASS',counts,parity,flush=True)


if __name__=='__main__':
    if sys.argv[1]=='preflight':preflight()
    elif sys.argv[1]=='score':Run.score(int(sys.argv[2]) if len(sys.argv)>2 else 3)
    else:raise ValueError(sys.argv[1])

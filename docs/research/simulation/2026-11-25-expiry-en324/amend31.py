"""Register serialization-only amendment and reuse of unread valid minute artifacts.
Never opens financial totals: filenames/hashes and frozen settings determine eligibility.
"""
from pathlib import Path
import run31 as Q

def main():
    assert not (Q.HERE/'freeze31b.json').exists()
    old=Q.Q.read(Q.HERE/'freeze31.json');assert Q.Q.read(Q.HERE/'archive-test31.json')['status']=='PASS'
    changed=[n for n,h in old['source'].items() if Q.Q.sha(Q.HERE/n)!=h]
    assert sorted(changed)==['IMPL31.md','run31.py','stress31.py'],changed
    assert old['effective']==Q.Q.clean({c.id:Q.F.settings(c) for c in Q.REG.values()})
    reused={}
    for c in Q.REG.values():
        if c.family==324:continue
        for u in Q.F.cohorts(c):
            k=Q.key(c.id,u);name=__import__('hashlib').sha256(k.encode()).hexdigest()[:24]+'.json.gz';p=Q.HERE/'_local/score31'/name
            assert p.is_file();reused[k]=dict(file=name,sha256=Q.Q.sha(p))
    assert len(reused)==106
    assert {p.name for p in (Q.HERE/'_local/score31').glob('*.json.gz')}=={v['file'] for v in reused.values()}
    Q.Q.atomic(Q.HERE/'reuse31.json',reused)
    z=dict(old);z.update(source={n:Q.Q.sha(Q.HERE/n) for n in Q.FILES},first_freeze=Q.Q.sha(Q.HERE/'freeze31.json'),
       reused=Q.Q.sha(Q.HERE/'reuse31.json'),prior_head=Q.Q.git('rev-parse','HEAD'),
       correction='Quote Rule11 serialization only via immutable P18.trim; no strategy/parameter/input change.106 minute ledgers computed once under306ddc38 are preserved byte-for-byte;six quote files never serialized. No follow-up profit totals inspected before this amendment.')
    z['receipts']=dict(old['receipts'],**{'archive-test31.json':Q.Q.sha(Q.HERE/'archive-test31.json')})
    Q.Q.atomic(Q.HERE/'freeze31b.json',z);print('AMENDMENT31b',len(reused),'minute files preserved; quote archive codec corrected')

if __name__=='__main__':main()

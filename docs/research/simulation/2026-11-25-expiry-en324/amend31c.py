"""Bind a worker-namespace-only recovery; no strategy changes or monetary selection."""
import run31 as Q
def main():
    assert not (Q.HERE/'freeze31c.json').exists();old=Q.Q.read(Q.HERE/'freeze31b.json')
    changed=[n for n,h in old['source'].items() if Q.Q.sha(Q.HERE/n)!=h]
    assert sorted(changed)==['IMPL31.md','run31.py','test_quote_archive31.py'],changed
    assert old['effective']==Q.Q.clean({c.id:Q.F.settings(c) for c in Q.REG.values()})
    test=Q.Q.read(Q.HERE/'archive-test31.json');assert test['status']=='PASS' and test['actual_worker']
    reused=Q.Q.read(Q.HERE/'reuse31.json')
    for v in reused.values():
        for d in ('score31','score31b'):assert Q.Q.sha(Q.HERE/'_local'/d/v['file'])==v['sha256']
    z=dict(old);z.update(source={n:Q.Q.sha(Q.HERE/n) for n in Q.FILES},previous_amendment=Q.Q.sha(Q.HERE/'freeze31b.json'),
        receipts=dict(old['receipts'],**{'archive-test31.json':Q.Q.sha(Q.HERE/'archive-test31.json')}),
        correction='31c fixes quote writer module alias and tests actual worker; all106 original minute files reused unchanged. No strategy setting/input changed or follow-up financial total inspected.',prior_head=Q.Q.git('rev-parse','HEAD'))
    z['source']['amend31c.py']=Q.Q.sha(Q.HERE/'amend31c.py')
    Q.Q.atomic(Q.HERE/'freeze31c.json',z);print('AMENDMENT31c actual-worker test passed;106 minute files unchanged in both original folders')
if __name__=='__main__':main()

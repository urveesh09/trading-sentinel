"""Known-reference identity,causal event clock and nonstarving policy polling."""
import run34 as Q
import polling34b as P
from verify24 import finance

t=Q.R.DATA.load('NIFTY','2026-11-09');c=Q.REG['EN352:0001~B'];original=Q.day(t,c)
with P.polling(1,0):actual=Q.day(t,c)
assert Q.R.clean(actual)==Q.R.clean(original)
for period,phase in ((5,2),(15,7)):
    # A phase can correctly reject the entry. Resume an actually funded known
    # baseline state to test management instead of requiring a convenient fill.
    cut=original['bank']['events'][0]['i']+1;s=Q.F.settings(c,True)
    partial=Q.engine_run(t,c,s,stop_at=cut);assert not partial['complete']
    with P.polling(period,phase):stressed=Q.engine_run(t,c,s,state=partial['state'])
    assert all((int(t.seconds24[e['i']])-phase)%period==0 for e in stressed['bank']['events'] if e['i']>=cut)
    served=[e for e in stressed['trace'] if e['event']=='POLICY_POLL34' and 780<t.minute[e['i']]<914]
    assert len(served)>5,'Phase must not suppress all management'
    finance(t,stressed)
Q.R.atomic(Q.HERE/'polling-test34b.json',dict(status='PASS',tests=3,
    scope='Known S15 identity,5/15sec shifted polling clock and management/finance;no new portfolio score',
    source_sha256=Q.R.sha(Q.HERE/'polling34b.py')))
print('POLL34B MECHANICS PASS')

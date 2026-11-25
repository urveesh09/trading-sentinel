"""Known-reference supplemental polling mechanics;no new book performance."""
import run34 as Q
import polling34 as P
from verify24 import finance

t=Q.R.DATA.load('NIFTY','2026-11-09');c=Q.REG['REF34:B'];original=Q.day(t,c)
with P.polling(1,0):actual=Q.day(t,c)
assert Q.R.clean(actual)==Q.R.clean(original)
with P.polling(5,2):stressed=Q.day(t,c)
assert all((int(t.seconds24[e['i']])-2)%5==0 for e in stressed['bank']['events'])
finance(t,stressed)
Q.R.atomic(Q.HERE/'polling-test34.json',dict(status='PASS',tests=2,
    scope='Known-reference identity and event-clock/finance;no new portfolio score',
    failed_shell_attempt='Retained _local/polling-test34.log:quoting syntax error before execution'))
print('POLL MECHANICS PASS')

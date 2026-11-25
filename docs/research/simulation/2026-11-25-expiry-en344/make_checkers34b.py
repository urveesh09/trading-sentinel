"""Preserve failed frozen checkers;version narrowly demonstrated checking defects."""
import run34 as Q

Q.verify_freeze();out=[]
patches={
    'verify34.py':[
        ("H=c.x.get('horizon_minutes',2)","H=2 if c.control=='RANDOM_SIDE' else c.x.get('horizon_minutes',2)"),
        ("verification34.json","verification34b.json")],
    'source_audit34.py':[
        ("minute={(t.und,t.day):t for u,b in Q.R.Q32.minute_books().items() if u in ('NIFTY','SENSEX')}",
         "minute={(t.und,t.day):t for u,b in Q.R.Q32.minute_books().items() if u in ('NIFTY','SENSEX') for t in b}"),
        ('source-post34.json','source-post34b.json')]}
for name,changes in patches.items():
    text=(Q.HERE/name).read_text(encoding='utf-8')
    for old,new in changes:
        assert text.count(old)==1,(name,old);text=text.replace(old,new)
    new=name.replace('34.py','34b.py');p=Q.HERE/new;assert not p.exists()
    p.write_text('# Version34b checker-only recovery;original source/logs retained.\n'+text,encoding='utf-8',newline='\n')
    out.append(dict(original=name,original_sha256=Q.R.sha(Q.HERE/name),version=new,sha256=Q.R.sha(p),replacements=changes))
Q.R.atomic(Q.HERE/'checker-recovery34b.json',dict(status='PASS',patches=out,financial_strategy_rescores=0,
    original_failures=['_local/verify34-original-control.log','_local/source-post34-attempt1.log'],
    scope='No primary strategy,order,fill,fee,source state or financial result changed'))
print('CHECKER34B generated')

"""Additional synthetic-only pipeline smoke after freeze; no historical return inspected."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import test11 as T,run11 as R,families11 as F

reg=F.registry(); count=0
for family in ('EN'+str(n) for n in range(126,136) if n!=131):
    c=next(c for c in reg if c.family==family and c.kind=='CELL'); t=T.tape()
    for w in (3,5):
        for h in (2,3):
            for flag in (False,True): t.events132[w,h,flag]=(t.sig11['B1'],{226:8})
    row=R.score_config([t],c)
    assert all(s in row['metrics'] for s in R.SC)
    assert row['entry_plus1'] is not None and row['sell_plus1'] is not None
    count+=1


def days(net,parents):
    out=[]
    for year in (2023,2024,2025,2026):
        for day in range(1,11):
            date=f'{year}-01-{day:02d}'
            p=dict(day=date,m=780,d=1,j=0,events=[dict(i=226,side='BUY')],net=net)
            out.append(dict(day=date,net=net,parents=[p] if parents else []))
    return out


def record(net,hash_,has_parents=True):
    ds=days(net,has_parents)
    return dict(days={'ordinary':ds,'adverse':ds},entry_plus1=ds,hash=hash_,
        wallet={sc:dict(P=net*40,liq_dd=0.,halted=0) for sc in ('ordinary','adverse')})


records={'REF:B0|NIFTY':record(0.,'base',False)}
configs=[]
for name,h in (('SYN_A','same'),('SYN_B','same'),('SYN_C','distinct')):
    configs.append(F.Config(name,'EN126',{},deployable='REF:B0'))
    records[name+'|NIFTY']=record(5.,h)
_,nominated=R.nomination(records,configs)
assert nominated==['SYN_A','SYN_C'],nominated
out=dict(status='PASS',synthetic_pipeline_families=count,duplicate_nomination_test=True,
    phase='Post-freeze independent synthetic verification',historical_profit_inspected=False)
t=T.tape(); t.q[:,:,:4]=10.; t.q[232:,:,:4]=21.
lot=T.T.L4.spec_of(t).lot; t.q[233:235,:,4]=lot*5
c=F.Config('PARTIAL','EN127',dict(target=1.,net_peak_keep=.5,runner_age_cap=4))
full=T.E.run_day(t,c); state=T.E.run_day(t,c,stop_at=234)['state']
assert state['sell'] is not None and state['sell']['qty']==1
resumed=T.E.run_day(t,c,state=json.loads(T.dumps(state)))
assert T.dumps(full)==T.dumps(resumed)
p=full['positions'][0]; assert p['lots']==3
assert len([e for e in p['events'] if e['side']=='SELL'])==3
out['partial_target_restart_and_fee_identity']=True
out['test_source_sha256']=__import__('hashlib').sha256(Path(__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
R.write('pipeline-smoke11.json',out); print(json.dumps(out))

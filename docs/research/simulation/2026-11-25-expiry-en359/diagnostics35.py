"""EN359 label accuracy and same-input resolution;no diagnostic is a candidate."""
from collections import defaultdict
import hashlib,math
import numpy as np
import run35 as Q
import labels35 as L
from verify24 import finance as native_finance
import verify29 as V29


def forecasts():
    data=L.getdata();out=[];rng=np.random.default_rng(359)
    for spec in Q.F.diagnostic_grid()['forecasts']:
        groups=defaultdict(list);key=f"{spec['W']}|{spec['decay']}|{spec['H']}"
        for row in data['rows']:groups[row['lane'],row['cohort']].append(row)
        for (lane,u),rows in groups.items():
            valid=[(r,r['predictions'][key],r['labels'][str(spec['H'])]) for r in rows]
            valid=[(r,p,y) for r,p,y in valid if p is not None and y is not None]
            byday=defaultdict(list)
            for r,p,y in valid:byday[r['day']].append((p-y['move'])**2-y['move']**2)
            values=np.array([np.mean(v) for v in byday.values()]);p=np.array([p for _,p,y in valid]);y=np.array([y['move'] for _,p,y in valid])
            interval=None
            if len(values):interval=np.quantile(values[rng.integers(0,len(values),size=(10000,len(values)))].mean(1),[.025,.975]).tolist()
            out.append(dict(**spec,lane=lane,cohort=u,source_cues=len(rows),known=len(valid),unknown=len(rows)-len(valid),
                dates=len(byday),mean_forecast=float(p.mean()) if len(p) else None,mean_actual=float(y.mean()) if len(y) else None,
                rmse_forecast=float(np.sqrt(np.mean((p-y)**2))) if len(p) else None,
                rmse_zero=float(np.sqrt(np.mean(y*y))) if len(p) else None,
                calibration_slope=float(p@y/(p@p)) if len(p) and p@p>0 else None,
                positive_cost_mark_share=float(np.mean([v['mark_net']>0 for _,_,v in valid])) if valid else None,
                date_bootstrap_mse_difference=interval,qualified=False,
                scope='Future bid endpoint labels,not executable fills or a capital-constrained book'))
    Q.R.atomic(Q.HERE/'forecast-diagnostic35.json',dict(rows=out,formal_significance=False,qualified=False))


def bridge():
    parent=Q.R.read(Q.R.P34/'ledger-index34.json');ix={};n=0
    for spec in Q.F.diagnostic_grid()['bridge']:
        c=Q.REG[spec['base']];rows={}
        for u,b in Q.R.P.native_books():
            key='|'.join((c.id,'SECOND',u,'PRIMARY'));item=parent[key];old=Q.R.read(Q.R.P.CACHE/item['file'])
            days=[]
            for t in b:
                for sc in ('ordinary','adverse'):
                    origin='NEW35'
                    if spec['execution']=='NATIVE1':
                        d=next(d for d in old['days'][sc] if (d['und'],d['day'])==(t.und,t.day));origin='MAIN34_REUSED'
                    elif spec['execution']=='NATIVE60' and sc=='adverse':
                        d=next(d for d in old['arrival_60'] if (d['und'],d['day'])==(t.und,t.day));origin='MAIN34_REUSED'
                    else:
                        tape=t.minute_tape24 if spec['execution']=='MINUTE' else t
                        d=Q.day(tape,c,sc,**(dict(arrival_seconds=60) if spec['execution']=='NATIVE60' else {}))
                    tape=t.minute_tape24 if spec['execution']=='MINUTE' else t
                    if spec['execution']=='MINUTE':V29.finance(tape,d);V29.VF.finance(tape,d)
                    else:native_finance(tape,d)
                    days.append(dict(model=sc,origin=origin,parent_sha256=item['sha256'] if origin!='NEW35' else None,result=d));n+=1
            rows[u]=days
        name=hashlib.sha256(spec['id'].encode()).hexdigest()[:24]+'.json.gz';p=Q.HERE/'_local/bridge35'/name
        Q.R.atomic(p,Q.R.clean(rows));ix[spec['id']]=dict(file=name,sha256=Q.R.sha(p),specification=spec)
        print('bridge35',spec['id'],flush=True)
    Q.R.atomic(Q.HERE/'bridge-index35.json',ix)
    return n


def main():
    Q.verify_freeze();assert (Q.HERE/'completed35.json').exists();assert not (Q.HERE/'diagnostics-started35.json').exists()
    Q.R.atomic(Q.HERE/'diagnostics-started35.json',dict(source=Q.R.sha(Q.HERE/'diagnostics35.py')))
    forecasts();n=bridge()
    Q.R.atomic(Q.HERE/'diagnostics35.json',dict(status='PASS',forecast_cells=12,bridge_cells=12,bridge_day_models=n,
        source_freeze=Q.R.sha(Q.HERE/'freeze35.json'),qualified=False))
    print('DIAGNOSTICS35 PASS',n,'bridge day/model rows')


if __name__=='__main__':main()

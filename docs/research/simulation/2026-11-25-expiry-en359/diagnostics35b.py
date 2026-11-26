"""Additive minute-bridge adapter recovery;preserves frozen diagnostics35."""
from copy import copy
import hashlib
import numpy as np
import run35 as Q
from verify24 import finance as native_finance
import verify29 as V29


def minute_adapter(t):
    """Supply only mandatory legacy opening metadata;do not manufacture signals."""
    import data13
    m=copy(t.minute_tape24)
    m.noise13=np.full(m.n,np.nan)
    for i in range(31,m.n):m.noise13[i]=data13.sigma(m.f[i-31:i,3],30)
    m.cache13={}
    return m


def prepare():
    Q.verify_freeze();assert not (Q.HERE/'diagnostic-recovery-freeze35.json').exists()
    ix={}
    for spec in Q.F.diagnostic_grid()['bridge']:
        name=hashlib.sha256(spec['id'].encode()).hexdigest()[:24]+'.json.gz';p=Q.HERE/'_local/bridge35'/name
        if p.exists():ix[spec['id']]=dict(file=name,sha256=Q.R.sha(p),specification=spec)
    assert len(ix)==3 and set(ix)=={'EN359:B0001','EN359:B0002','EN359:B0003'}
    # Independent adapter test:prices,volume,features and clock untouched;noise
    # at each row depends strictly on previous futures rows,never future rows.
    for u,b in Q.R.P.native_books():
        for t in b:
            m=minute_adapter(t);raw=t.minute_tape24
            for name in ('x','f','q','minute','strikes','kinds'):assert np.array_equal(getattr(m,name),getattr(raw,name),equal_nan=True)
            assert m.cache13=={} and not hasattr(raw,'noise13')
            for i in range(31,m.n):
                z=m.f[i-31:i,3];want=np.median(abs(np.diff(z)))/.67449 if np.isfinite(z).all() else np.nan
                assert np.isclose(m.noise13[i],want,equal_nan=True)
    Q.R.atomic(Q.HERE/'diagnostic-recovery-freeze35.json',dict(status='PASS',source=Q.R.sha(Q.HERE/'diagnostics35b.py'),
        original_forecast=Q.R.sha(Q.HERE/'forecast-diagnostic35.json'),adopted=ix,
        defect='Aggregated native minute Tape lacked mandatory noise13/cache13 opening metadata. New adapter adds strictly lagged noise metadata only;no rules/prices/signals changed.',
        original_process=Q.R.sha(Q.HERE/'_local/diagnostics35-process.json'),primary_strategy_rescores=0))
    print('DIAGNOSTIC RECOVERY35 FROZEN;3 complete bridge specifications retained')


def main():
    Q.verify_freeze();freeze=Q.R.read(Q.HERE/'diagnostic-recovery-freeze35.json')
    assert freeze['source']==Q.R.sha(Q.HERE/'diagnostics35b.py')
    assert freeze['original_forecast']==Q.R.sha(Q.HERE/'forecast-diagnostic35.json')
    parent=Q.R.read(Q.R.P34/'ledger-index34.json');ix={};n=0
    for spec in Q.F.diagnostic_grid()['bridge']:
        c=Q.REG[spec['base']];name=hashlib.sha256(spec['id'].encode()).hexdigest()[:24]+'.json.gz';path=Q.HERE/'_local/bridge35'/name
        if spec['id'] in freeze['adopted']:
            assert Q.R.sha(path)==freeze['adopted'][spec['id']]['sha256'];rows=Q.R.read(path);origin='ORIGINAL_COMPLETE_RETAINED'
        elif path.exists():
            cp=Q.R.read(Q.HERE/'_local/bridge-checkpoint35b.json');assert cp[spec['id']]['sha256']==Q.R.sha(path)
            assert cp[spec['id']]['specification']==spec;rows=Q.R.read(path);origin='RECOVERY_COMPLETE_RETAINED'
        else:
            rows={};origin='RECOVERY_NEW_UNSCORED_SPEC'
            for u,b in Q.R.P.native_books():
                item=parent['|'.join((c.id,'SECOND',u,'PRIMARY'))];old=Q.R.read(Q.R.P.CACHE/item['file']);days=[]
                for t in b:
                    for sc in ('ordinary','adverse'):
                        source='NEW35B'
                        if spec['execution']=='NATIVE1':
                            d=next(d for d in old['days'][sc] if (d['und'],d['day'])==(t.und,t.day));source='MAIN34_REUSED'
                        elif spec['execution']=='NATIVE60' and sc=='adverse':
                            d=next(d for d in old['arrival_60'] if (d['und'],d['day'])==(t.und,t.day));source='MAIN34_REUSED'
                        else:
                            tape=minute_adapter(t) if spec['execution']=='MINUTE' else t
                            d=Q.day(tape,c,sc,**(dict(arrival_seconds=60) if spec['execution']=='NATIVE60' else {}))
                        days.append(dict(model=sc,origin=source,parent_sha256=item['sha256'] if source!='NEW35B' else None,result=d))
                rows[u]=days
            Q.R.atomic(path,Q.R.clean(rows))
        for u,ds in rows.items():
            for rec in ds:
                d=rec['result'];t=Q.R.P.R.DATA.load(d['und'],d['day'])
                if spec['execution']=='MINUTE':V29.finance(t.minute_tape24,d);V29.VF.finance(t.minute_tape24,d)
                else:native_finance(t,d)
                n+=1
        ix[spec['id']]=dict(file=name,sha256=Q.R.sha(path),specification=spec,recovery_origin=origin)
        Q.R.atomic(Q.HERE/'_local/bridge-checkpoint35b.json',ix);print('bridge35b',spec['id'],origin,flush=True)
    Q.R.atomic(Q.HERE/'bridge-index35.json',ix)
    Q.R.atomic(Q.HERE/'diagnostics35.json',dict(status='PASS',forecast_cells=12,bridge_cells=12,bridge_day_models=n,
        source_freeze=Q.R.sha(Q.HERE/'freeze35.json'),recovery_freeze=Q.R.sha(Q.HERE/'diagnostic-recovery-freeze35.json'),
        original_complete_bridge_specs_retained=3,qualified=False,primary_strategy_rescores=0))
    print('DIAGNOSTICS35B PASS',n)


if __name__=='__main__':
    import sys
    {'prepare':prepare,'main':main}[sys.argv[1]]()

"""Correct EN148 independent-day budget dispatch, preserving original results."""
from copy import deepcopy
import gzip,json,hashlib
import run13 as R

def independent_budget(c):return R.E.allowance(c,30000.,0.)[0]

def verify_source():
    R.verify_freeze();f=R.read(R.HERE/'risk-audit-freeze13.json')
    for name,h in f['files'].items():assert R.source_sha(R.HERE/name)==h,name

def main():
    verify_source();assert (R.HERE/'results13.json').exists()
    marker=R.HERE/'risk-audit13-started.json'
    if not marker.exists():R.atomic(marker,dict(head=R.git('rev-parse','HEAD'),purpose='independent budget dispatch only; unchanged policy'))
    original=R.Records(R.read(R.HERE/'ledger-index13.json'));indexpath=R.CACHE/'risk-index.json';index=R.read(indexpath) if indexpath.exists() else {}
    B,_=R.D.load();reg=R.F.registry()
    for c in reg:
        if c.family!='EN148':continue
        key=c.id+'|NIFTY'
        if key in index:continue
        old=original[key];budget=independent_budget(c)
        if budget==2500:r=old
        else:
            book=B['NIFTY'];r=deepcopy(old)
            r['days']={sc:[R.trimmed(t,R.run_day(t,c,sc,budget=budget)) for t in book] for sc in R.SC}
            r['metrics']={sc:R.R12.metrics(ds) for sc,ds in r['days'].items()}
            r['entry_plus1']=[R.trimmed(t,R.run_day(t,c,'adverse',budget=budget,entry_delay=1)) for t in book]
            r['sell_plus1']=[R.trimmed(t,R.run_day(t,c,'adverse',budget=budget,sell_delay=1)) for t in book]
            r['hash']=hashlib.sha256(json.dumps(R.clean(r['days']),sort_keys=True).encode()).hexdigest()
        assert r['wallet']==old['wallet']
        name='risk-'+hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz';R.atomic(R.CACHE/name,r)
        index[key]=dict(file=name,sha256=R.sha(R.CACHE/name));R.atomic(indexpath,index)
    combined=R.Records(dict(original.index,**index));checks,nom=R.checks(combined,reg)
    R.atomic(R.HERE/'evaluation13.json',dict(view='EN148_INDEPENDENT_BUDGET_DISPATCH_CORRECTED',corrected_index=index,checks=checks,nominated=nom,
        candidate_rules_changed=False,uniform_independent_gate_retained=True))
    tmp=R.HERE/'risk-corrected13.partial'
    with tmp.open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as z:
            z.write(b'{')
            for i,key in enumerate(index):
                if i:z.write(b',')
                z.write(json.dumps(key).encode()+b':'+json.dumps(R.clean(combined[key]),sort_keys=True,separators=(',',':')).encode())
            z.write(b'}')
    tmp.replace(R.HERE/'risk-corrected13.json.gz');R.emit('risk_correction_complete',ledgers=len(index),nominated=nom)

if __name__=='__main__':main()

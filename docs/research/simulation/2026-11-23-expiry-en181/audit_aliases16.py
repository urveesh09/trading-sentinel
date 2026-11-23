"""Fresh full receipts for canonical aliases, beyond nominal-cell sampling."""
from collections import defaultdict
import run16 as X

def audit(module,version):
    if version==15:books,_=module.D.load()
    else:books,_=module.load()
    reg=module.F.registry();module.S.prepare_nulls(books,reg);by={c.id:c for c in reg};out=module.read(module.HERE/f'results{version}.json');records=module.Records(module.read(module.HERE/f'ledger-index{version}.json'));groups=defaultdict(list)
    for trial in out['trials']:
        if trial['status']!='ALIAS':continue
        cid,u=trial['key'].split('|');c=by[cid]
        if u=='SENSEX_TRANSPORT':continue
        groups[c.family,c.settings.get('control',''),u].append(trial['key'])
    samples=[]
    for group,keys in groups.items():samples.extend([keys[0],keys[-1]])
    samples=list(dict.fromkeys(samples))
    for key in samples:
        cid,u=key.split('|');assert module.clean(module.score_one(books[u],by[cid]))==records[key],key;print('alias verified',version,key,flush=True)
    return dict(status='PASS',families_control_cohort_groups=len(groups),fresh_alias_records=samples)

def main():
    X.verify_freeze();a=audit(X.A,15);b=audit(X,16);X.atomic(X.HERE/'verification-aliases16.json',dict(status='PASS',round15=a,round16=b,source_sha=X.source_sha(__file__)));print('ALIAS AUDIT PASS',len(a['fresh_alias_records']),len(b['fresh_alias_records']),flush=True)

if __name__=='__main__':main()

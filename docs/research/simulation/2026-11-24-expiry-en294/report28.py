"""All-cell, all-date report; corrected EN292 versus proper matched LEASE reference."""
import run28 as Q
import families28 as F
import report27 as R
def main():
    Q.verify_freeze();ix=Q.read(Q.HERE/'ledger-index28.json');rows={};days={}
    def get(k):
        x=ix[k];p=Q.CACHE/x['file'];assert Q.sha(p)==x['sha256'];return Q.read(p)
    for k in ix:
        cid,scope,und,controller=k.split('|');c=Q.REG[cid];r=get(k);a=R.stats(r);z=dict(config=cid,family=c.family,kind=c.kind,cohort=und,parameters=c.x,control=c.control,stats=a)
        if c.family:
            b=get(F.comparator(c)+'|MINUTE|'+und+'|LEGACY');B=R.stats(b);ds=[]
            for x,y in zip(r['days']['adverse'],b['days']['adverse']):
                delta=round(x['net']-y['net'],2)
                if delta or Q.Q.shapes(x)!=Q.Q.shapes(y):ds.append(dict(day=x['day'],cell=x['net'],base=y['net'],delta=delta))
            z.update(base=B,paired=round(a['net']-B['net'],2),changed_dates=len(ds),label='EXPOSED_DEVELOPMENT_ONLY');days[k]=ds
        rows[k]=z
    Q.atomic(Q.HERE/'results28.json',dict(status='PASS',rows=rows,qualification='NONE; already-exposed development. No source promotion.'))
    Q.atomic(Q.HERE/'anatomy28.json',days)
    lines=['# Round28 complete results','','INR after modeled fees, normalized units, exposed minute evidence. No promotion.','',
    '| Configuration / cohort | Net | Paired | 2026 | Without best two | Continuous net | DD |','|---|---:|---:|---:|---:|---:|---:|']
    for k,z in sorted(rows.items()):
        a=z['stats'];lines.append('| '+k.replace('|',' / ')+f" | {a['net']:.2f} | {z.get('paired',0):.2f} | {a['y2026']:.2f} | {a['without_top2']:.2f} | {a['wallet_P']:.2f} | {a['dd']:.2f} |")
    (Q.HERE/'RESULTS28.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    lines=['# Round28 all changed dates','','Corrections are labeled LEASE_V2; old EARLY ledgers remain unchanged.','']
    for k,ds in sorted(days.items()):
        lines+=['## '+k.replace('|',' / '),'','| Day | Candidate | Matched control | Difference |','|---|---:|---:|---:|']
        lines +=[f"| {d['day']} | {d['cell']:.2f} | {d['base']:.2f} | {d['delta']:.2f} |" for d in ds];lines+=['']
    (Q.HERE/'ANATOMY28.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('reported28',len(rows))
if __name__=='__main__':main()

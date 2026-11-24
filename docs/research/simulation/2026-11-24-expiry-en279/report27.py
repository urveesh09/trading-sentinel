"""Post-score full tables and anatomy; no parameter selection or promotion."""
import json
import numpy as np
import run27 as Q
import families27 as F

def stats(r):
    ds=r['days']['adverse'];vals=[d['net'] for d in ds];top=sorted(vals,reverse=True);w=r['wallet']['adverse'];years={}
    for d in ds:years[d['day'][:4]]=round(years.get(d['day'][:4],0)+d['net'],2)
    return dict(net=round(sum(vals),2),ordinary=round(sum(d['net'] for d in r['days']['ordinary']),2),catastrophe=round(sum(d['net'] for d in r['days']['catastrophe']),2),
        by_year=years,y2026=years.get('2026',0),campaigns=sum(len(d['groups']) for d in ds),traded=sum(bool(d['groups']) for d in ds),
        without_top1=round(sum(vals)-sum(max(0,z) for z in top[:1]),2),without_top2=round(sum(vals)-sum(max(0,z) for z in top[:2]),2),
        wallet_P=w['P'],spendable=w['wallet'],vault=w['swept'],dd=w['liq_dd'],halted=w['halted'],worst=min(vals),
        entry_plus1=round(sum(d['net'] for d in r['entry_plus1']),2),sell_plus1=round(sum(d['net'] for d in r['sell_plus1']),2),
        fees=round(sum(e['fees'] for d in ds for e in d['bank']['events'])/100,2))

def main():
    Q.verify_freeze();ix=Q.read(Q.HERE/'ledger-index27.json');rows={};days={};mem={};matrices={}
    def get(k):
        x=ix[k];p=Q.CACHE/x['file'];assert Q.sha(p)==x['sha256'];return Q.read(p)
    for k in ix:
        cid,scope,und,*rest=k.split('|');c=Q.REG[cid];r=get(k);a=stats(r);row=dict(config=cid,family=c.family,kind=c.kind,scope=scope,cohort=und,stats=a,parameters=c.x,control=c.control)
        if c.family and scope=='MINUTE':
            kb=F.comparator(c)+'|MINUTE|'+und+'|LEGACY'
            if kb in ix:
                b=get(kb);sb=stats(b);D=[round(z['net']-y['net'],2) for z,y in zip(r['days']['adverse'],b['days']['adverse'])]
                changed=[dict(day=z['day'],cell=z['net'],base=y['net'],delta=d) for z,y,d in zip(r['days']['adverse'],b['days']['adverse'],D) if d or Q.shapes(z)!=Q.shapes(y)]
                row.update(paired=round(sum(D),2),base=sb,changed_dates=len(changed),paired_without_top2=round(sum(D)-sum(max(0,z) for z in sorted(D,reverse=True)[:2]),2))
                flags=dict(total=a['net']>sb['net'],wallet=a['wallet_P']>sb['wallet_P'],dd=a['dd']<=sb['dd']+.005,y2026=a['y2026']>=sb['y2026'],
                    support=len(changed)>=20,without_top2=row['paired_without_top2']>0,entry_delay=a['entry_plus1']>sb['entry_plus1'],
                    sell_delay=a['sell_plus1']>sb['sell_plus1'],bad_fill=a['catastrophe']>sb['catastrophe'])
                label='INERT' if not changed else 'DEVELOPMENT_LEAD' if all(flags.values()) else 'REJECT'
                if c.family==279:label='EXECUTION_DIAGNOSTIC'
                if c.family in (292,293):label='CAPITAL_OR_ACCESS_EXPERIMENT'
                row.update(flags=flags,label=label);days[k]=changed
                if c.kind=='CELL' and und=='NIFTY' and rest==['LEGACY']:matrices[cid]=D
        rows[k]=row
    Q.atomic(Q.HERE/'results27.json',dict(status='PASS',rows=rows,qualification='NONE: exposed development; primary screen descriptive only. No pooled post-search p-value claimed.'))
    Q.atomic(Q.HERE/'anatomy27.json',days)
    headers=['# Round 27 results — complete development grid','','INR after modeled fees. Exposed dates; minute/second scopes and normalized contracts stay distinct.','',
             '| Configuration | Scope/cohort | Net | Paired | 2026 | Without best two | Continuous net | DD | Label |','|---|---|---:|---:|---:|---:|---:|---:|---|']
    for k,z in sorted(rows.items()):
        a=z['stats'];headers.append(f"| {z['config']} | {z['scope']}/{z['cohort']}/{k.split('|')[-1]} | {a['net']:.2f} | {z.get('paired',0):.2f} | {a['y2026']:.2f} | {a['without_top2']:.2f} | {a['wallet_P']:.2f} | {a['dd']:.2f} | {z.get('label','REFERENCE_OR_NATIVE_DESCRIPTIVE')} |")
    (Q.HERE/'RESULTS27.md').write_text('\n'.join(headers)+'\n',encoding='utf-8')
    anatomy=['# Round 27 changed-day anatomy','','Every changed date, including losses. No cherry-picked winner list.','']
    for k,ds in sorted(days.items()):
        anatomy+=['## '+k.replace('|',' / '),'','| Day | Candidate | Control | Difference |','|---|---:|---:|---:|']
        anatomy += [f"| {d['day']} | {d['cell']:.2f} | {d['base']:.2f} | {d['delta']:.2f} |" for d in ds];anatomy+=['']
    (Q.HERE/'ANATOMY27.md').write_text('\n'.join(anatomy)+'\n',encoding='utf-8')
    # Exact aliases are reported by actual ledger values; labels remain development-only.
    comps=['# Round 27 component/control ledger','','| Cell | Control | NIFTY net difference |','|---|---|---:|']
    for c in Q.REG.values():
        if c.kind!='CONTROL':continue
        base=c.id.split(':',2)[:2];cid=':'.join(base);a=rows.get(cid+'|MINUTE|NIFTY|LEGACY');b=rows.get(c.id+'|MINUTE|NIFTY|LEGACY')
        if a and b:comps.append(f"| {cid} | {c.control} | {a['stats']['net']-b['stats']['net']:.2f} |")
    (Q.HERE/'COMPONENTS27.md').write_text('\n'.join(comps)+'\n',encoding='utf-8')
    years=['# Round 27 year-by-year net','','| Configuration/cohort | 2023 | 2024 | 2025 | 2026 |','|---|---:|---:|---:|---:|']
    for k,z in sorted(rows.items()):
        if z['scope']!='MINUTE' or not k.endswith('|LEGACY'):continue
        y=z['stats']['by_year'];years.append('| '+k.replace('|',' / ')+' | '+' | '.join(f'{y.get(n,0):.2f}' for n in ['2023','2024','2025','2026'])+' |')
    (Q.HERE/'YEAR27.md').write_text('\n'.join(years)+'\n',encoding='utf-8')
    print('Reported',len(rows),'ledgers',flush=True)
if __name__=='__main__':main()

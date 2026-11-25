"""Publish every financial row, year, changed date and source/activity qualification."""
from collections import defaultdict
import run30 as Q
import families30 as F
import evaluate29 as OLD

def write(name,text):
    (Q.HERE/name).write_text(text,encoding='utf-8',newline='\n')

def one(k,item):
    cid,u=k.rsplit('|',1);c=Q.REG[cid];r=Q.read(Q.CACHE/item['file'])
    return dict(config=cid,family=c.family,kind=c.kind,control=c.control,underlying=u,
                independent={sc:OLD.summary(ds) for sc,ds in r['days'].items()},
                continuous={sc:OLD.path(w) for sc,w in dict(r['wallet'],**r.get('wallet29',{})).items()},
                delays={v:round(sum(d['net'] for d in r[v]),2) for v in ('entry_plus1','sell_plus1','initial_plus1','add_plus1')})

def main():
    Q.verify_freeze();ix=Q.read(Q.HERE/'ledger-index30.json');rows=[one(k,v) for k,v in ix.items()];by={(r['config'],r['underlying']):r for r in rows}
    anatomy=[]
    for k,item in ix.items():
        cid,u=k.rsplit('|',1);c=Q.REG[cid]
        if c.kind=='REFERENCE':continue
        ref=F.comparator(c);key=Q.keyname(ref,u)
        if key not in ix:continue
        a=Q.read(Q.CACHE/item['file']);b=Q.read(Q.CACHE/ix[key]['file'])
        z=dict(config=cid,underlying=u,comparator=ref)
        for sc in ('ordinary','adverse'):
            z[sc]=OLD.anatomy(a['days'][sc],b['days'][sc])
        anatomy.append(z)
    Q.atomic(Q.HERE/'summary30.json',dict(rows=rows));Q.atomic(Q.HERE/'attribution30.json',anatomy)
    text=['# Round30 complete tables','', 'All money is modeled INR after fees, exposed history, normalized lots. No significance or forward qualification follows from these tables. All cells and controls are shown.','',
          '| Cell | Index | Adv | Ord | Cat | Cont adv / ord | 2026 cont adv / ord | DD adv | Funded dates / campaigns / won | Entry+1 | w/o best2 |',
          '|---|---|---:|---:|---:|---|---|---:|---|---:|---:|']
    years=['# Round30 year and controller paths','','| Cell | Index | Model | Independent year net | Continuous net | 2026 continuous | First halt | Zero-budget2026 |','|---|---|---|---|---:|---:|---|---:|']
    for r in rows:
        a,o,cat=[r['independent'][s] for s in ('adverse','ordinary','catastrophe')];ca=r['continuous']['adverse'];co=r['continuous']['ordinary']
        text.append(f"| {r['config']} | {r['underlying']} | {a['net']:.2f} | {o['net']:.2f} | {cat['net']:.2f} | {ca['P']:.2f} / {co['P']:.2f} | {ca['y2026']:.2f} / {co['y2026']:.2f} | {ca['dd']:.2f} | {a['funded_days']} / {a['campaigns']} / {a['won']} | {r['delays']['entry_plus1']:.2f} | {a['without_top2']:.2f} |")
        for sc,d in r['independent'].items():
            w=r['continuous'].get(sc,{})
            years.append(f"| {r['config']} | {r['underlying']} | {sc} | {d['by_year']} | {w.get('P','UNAVAILABLE')} | {w.get('y2026','UNAVAILABLE')} | {w.get('first_halt')} | {w.get('zero_budget_2026','UNAVAILABLE')} |")
    text+=['','## Unavailable cells','',str(Q.read(Q.HERE/'unavailable30.json'))]
    write('RESULTS30.md','\n'.join(text)+'\n');write('YEAR30.md','\n'.join(years)+'\n')
    lines=['# Round30 changed-date anatomy','','Full machine-readable changes, saved losers, removed winners, new campaigns, size/exit changes: attribution30.json. These are realized counterfactual differences, not available prediction labels.','']
    for z in anatomy:
        if not z['adverse']['days'] and not z['ordinary']['days']:continue
        lines+=['## '+z['config']+' '+z['underlying']+' versus '+z['comparator'],'']
        for sc in ('adverse','ordinary'):
            lines+=['### '+sc,'', '| Date | Change | Cell | Comparator | Items |','|---|---:|---:|---:|---|']
            for d in z[sc]['days']:lines.append(f"| {d['day']} | {d['diff']} | {d['cell']} | {d['comparator']} | {d['items']} |")
        lines.append('')
    write('ANATOMY30.md','\n'.join(lines)+'\n');print('REPORT30',len(rows),'rows',len(anatomy),'comparisons')

if __name__=='__main__':main()

"""All-cell/year and changed-date reports, plus one-day quote results separately."""
import run31 as Q
import evaluate29 as ST

def main():
    Q.verify_freeze();ix=Q.Q.read(Q.HERE/'ledger-index31.json');rows=[];quotes=[];anatomy=[]
    for k,item in ix.items():
        cid,u=k.rsplit('|',1);c=Q.REG[cid];z=Q.Q.read(Q.CACHE/item['file'])
        if c.family==324:
            quotes.append(dict(config=cid,parameters=c.x,date=z['day'],net=z['net'],campaigns=len(z['groups']),fees=sum(e['fees'] for e in z['bank']['events'])/100,
                               fills=len(z['quote31']['fills']),marked_worst=z['marked_worst'],unresolved=z['unresolved'],max_committed=z['bank']['max_committed']/100))
            continue
        r=dict(config=cid,family=c.family,kind=c.kind,underlying=u,
               independent={sc:ST.summary(ds) for sc,ds in z['days'].items()},continuous={sc:ST.path(w) for sc,w in z['wallet'].items()},
               delays={sc:round(sum(d['net'] for d in z[sc]),2) for sc in ('entry_plus1','sell_plus1','initial_plus1','add_plus1')})
        rows.append(r)
        if c.kind=='CELL':
            ref='REF31:EN319:0007' if c.family in (325,327) else 'REF31:EN315:0003' if c.family==326 and c.x['dc_k']==1.5 else 'REF31:EN315:0005'
            p=Q.Q.read(Q.CACHE/ix[Q.key(ref,u)]['file'])
            anatomy.append(dict(config=cid,underlying=u,comparator=ref,adverse=ST.anatomy(z['days']['adverse'],p['days']['adverse']),ordinary=ST.anatomy(z['days']['ordinary'],p['days']['ordinary'])))
    Q.Q.atomic(Q.HERE/'summary31.json',dict(rows=rows,quote=quotes));Q.Q.atomic(Q.HERE/'attribution31.json',anatomy)
    lines=['# Round31 all cells and controls','', 'Exposed history,modeled INR net of fees,normalized minute contracts. Quote day is separate and not added to multi-year minute results. No qualification claim.','',
           '| Cell | Index | Adv | Ord | Cat | Cont adv / ord | 2026 cont adv / ord | DD adv / ord | Dates / campaigns / won | Entry+1 | w/o best2 adv / ord |',
           '|---|---|---:|---:|---:|---|---|---|---|---:|---|']
    years=['# Round31 year/controller tables','','| Cell | Index | Model | Years independent | Continuous | 2026 continuous | First halt |','|---|---|---|---|---:|---:|---|']
    for r in rows:
        a,o,ca,co=[r[k][s] for k,s in [('independent','adverse'),('independent','ordinary'),('continuous','adverse'),('continuous','ordinary')]]
        lines.append(f"| {r['config']} | {r['underlying']} | {a['net']:.2f} | {o['net']:.2f} | {r['independent']['catastrophe']['net']:.2f} | {ca['P']:.2f} / {co['P']:.2f} | {ca['y2026']:.2f} / {co['y2026']:.2f} | {ca['dd']:.2f} / {co['dd']:.2f} | {a['funded_days']} / {a['campaigns']} / {a['won']} | {r['delays']['entry_plus1']:.2f} | {a['without_top2']:.2f} / {o['without_top2']:.2f} |")
        for sc,d in r['independent'].items():w=r['continuous'][sc];years.append(f"| {r['config']} | {r['underlying']} | {sc} | {d['by_year']} | {w['P']} | {w['y2026']} | {w['first_halt']} |")
    lines+=['','## One exported expiry: quote execution','','| Cell | Delay/cap | Net | Fees | Campaigns | Fills | Unresolved |','|---|---|---:|---:|---:|---:|---:|']
    for r in quotes:lines.append(f"| {r['config']} | {r['parameters']} | {r['net']} | {r['fees']} | {r['campaigns']} | {r['fills']} | {r['unresolved']} |")
    def write(n,t):(Q.HERE/n).write_text(t,encoding='utf-8',newline='\n')
    write('RESULTS31.md','\n'.join(lines)+'\n');write('YEAR31.md','\n'.join(years)+'\n')
    text=['# Round31 changed-campaign anatomy','','All saved losers,removed winners,new/resized/managed campaigns are in attribution31.json. Its inherited `resized` category includes common-campaign EXIT changes; compare quantities before interpreting.','']
    for z in anatomy:
        text+=['## '+z['config']+' '+z['underlying']+' versus '+z['comparator'],'']
        for sc in ('adverse','ordinary'):
            text+=['### '+sc,'','| Date | Change | Cell | Comparator | Items |','|---|---:|---:|---:|---|']
            for d in z[sc]['days']:text.append(f"| {d['day']} | {d['diff']} | {d['cell']} | {d['comparator']} | {d['items']} |")
    write('ANATOMY31.md','\n'.join(text)+'\n');print('REPORT31',len(rows),'minute rows',len(quotes),'one-day quote rows')

if __name__=='__main__':main()

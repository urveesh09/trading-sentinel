"""All-cell/date/year/components and matched-control/B screens. No strategy score."""
from collections import Counter
import numpy as np
import run35 as Q
import evaluate29 as EV


def groups(d):
    out={};lot={'NIFTY':65,'SENSEX':20}[d['und']]
    for g in d['groups']:
        key=(g['positions'][0]['decision_i'],g['d'],g.get('role34','P'));assert key not in out
        buys=[(p['j'],e['i'],e['price'],e['lots']) for p in g['positions'] for e in p['events'] if e['side']=='BUY']
        sells=[(p['j'],e['i'],e['price'],e['lots'],e.get('reason')) for p in g['positions'] for e in p['events'] if e['side']=='SELL']
        realized=sum(p['net'] for p in g['positions']);debit=sum(p['entry']*p['open']*lot for p in g['positions']);fees=sum(p['fees'] for p in g['positions'])
        out[key]=dict(net=round(realized-debit,2),realized_net=round(realized,2),unresolved_debit=round(debit,2),
            fees=round(fees,2),gross=round(realized-debit+fees,2),buys=buys,sells=sells,
            initial_lots=g['original_lots'],added_lots=sum(p['lots'] for p in g['positions'][1:]),R0=g['R'])
    assert abs(sum(g['net'] for g in out.values())-d['net'])<.011
    return out


def main():
    Q.verify_freeze();assert (Q.HERE/'completed35.json').exists();ix=Q.R.read(Q.HERE/'ledger-index35.json')
    rows=[];daily=[];components=[];differences=[];screens=[];lookup={};rng=np.random.default_rng(359365)
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');c=Q.REG[cid];z=Q.R.read(Q.CACHE/item['file'])
        r=dict(config=cid,family=c.family,kind=c.kind,x=c.x,lane=lane,index=u,controller=ctl,origin=item['origin'],
            independent={sc:EV.summary(ds) for sc,ds in z['days'].items()},
            continuous={sc:EV.path(w) for sc,w in z['wallet'].items()},
            delays={name:round(sum(d['net'] for d in ds),2) for name,ds in z.items() if name.startswith('arrival_') or name in ('entry_plus1','sell_plus1','initial_plus1','add_plus1')})
        rows.append(r);lookup[key]=r
        for sc,ds in z['days'].items():
            for d in ds:
                daily.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=d['day'],net=d['net'],campaigns=len(d['groups']),unresolved=d['unresolved']))
                for gk,g in groups(d).items():components.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=d['day'],key=gk,**g))
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');c=Q.REG[cid]
        if c.kind!='CELL':continue
        z=Q.R.read(Q.CACHE/item['file']);a=lookup[key]
        for name,refcid in [('MATCHED',c.comparator),('B_CONTEXT','REF34:B')]:
            ref='|'.join((refcid,lane,u,ctl))
            if ref not in ix:ref='|'.join((refcid,lane,u,'PRIMARY'))
            if ref not in ix:continue
            old=Q.R.read(Q.CACHE/ix[ref]['file']);b=lookup[ref];why=[];model_rows={};support={}
            for sc in ('ordinary','adverse'):
                aa={d['day']:d for d in z['days'][sc]};bb={d['day']:d for d in old['days'][sc]};assert aa.keys()==bb.keys()
                dates=sorted(aa);delta=np.array([aa[d]['net']-bb[d]['net'] for d in dates]);new=[];changed=[]
                for date in dates:
                    ca,cb=groups(aa[date]),groups(bb[date])
                    if ca!=cb:changed.append(date)
                    if ca and not cb:new.append(date)
                    for gk in ca.keys()|cb.keys():
                        x,y=ca.get(gk),cb.get(gk)
                        if x==y:continue
                        kind='NEW_WINNER' if y is None and x['net']>0 else 'NEW_LOSER' if y is None else 'REMOVED_WINNER' if x is None and y['net']>0 else 'SAVED_LOSER' if x is None else 'EXIT_ONLY' if x['buys']==y['buys'] else 'BUY_OR_SIZE_OR_ADMISSION'
                        differences.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=date,comparison=name,comparator=ref,key=gk,kind=kind,candidate=x,reference=y))
                interval=np.quantile(delta[rng.integers(0,len(dates),size=(10000,len(dates)))].sum(1),[.025,.975]).tolist()
                newnet=round(sum(aa[d]['net'] for d in new),2);w,wb=a['continuous'][sc],b['continuous'][sc]
                if w['P']<=wb['P']:why.append(sc+':CONTINUOUS_NOT_BETTER')
                if w['dd']>max(1.25*wb['dd'],500):why.append(sc+':DD')
                if a['independent'][sc]['without_top2']<=0:why.append(sc+':TAIL_CONCENTRATION')
                if len(changed)<10:why.append(sc+':LOW_CHANGED_SUPPORT')
                for year in sorted({d[:4] for d in dates}):
                    dd=[d for d in dates if d.startswith(year)];n=sum(bool(aa[d]['groups'] or bb[d]['groups']) for d in dd)
                    an=sum(aa[d]['net'] for d in dd);bn=sum(bb[d]['net'] for d in dd)
                    status='INCONCLUSIVE' if n<10 else 'PASS' if an>=0 and an-bn>=-max(500,.1*abs(bn)) else 'FAIL'
                    support[sc+'|'+year]=dict(funded_union=n,net=round(an,2),reference=round(bn,2),status=status)
                    if status!='PASS':why.append(sc+':YEAR_'+year+'_'+status)
                model_rows[sc]=dict(delta=round(float(delta.sum()),2),changed_dates=len(changed),new_funded_dates=len(new),
                    new_date_net=newnet,profitably_more_active=len(new)>=10 and newnet>0,bootstrap_delta_interval=interval)
            if lane!='MINUTE':why.append('NATIVE_OR_PARTIAL_SAMPLE')
            if c.family==365:why.append('TIMING_MECHANICS_NOT_NEW_ENTRY_EDGE')
            screens.append(dict(config=cid,lane=lane,index=u,controller=ctl,comparison=name,comparator=ref,models=model_rows,years=support,
                development_lead=not why,failed_or_inconclusive=why,live_qualified=False,formal_significance=False))
    for name,value in [('summary35.json',dict(rows=rows)),('daily35.json',daily),('components35.json',components),
                       ('attribution35.json',differences),('screens35.json',dict(rows=screens,live_qualified=False,formal_significance=False))]:Q.R.atomic(Q.HERE/name,value)
    lines=['# Every round35 book','','All dates exposed. Native NIFTY onlytwo request-complete dates;other native cohorts partial. Ordinary/adverse are conditional fill models.','',
        '| Book/lane/index/controller | Ordinary/adverse continuous | 2026ord/adv | DDord/adv | Funded datesord/adv | Withoutbest2ord/adv | Delay arms |',
        '|---|---:|---:|---:|---:|---:|---|'];years=['# Every round35 year','','| Book/model | Independentyears | Continuous P/2026 | First halt |','|---|---|---:|---|']
    for r in rows:
        label='/'.join(r[k] for k in ('config','lane','index','controller'));o,a=r['continuous']['ordinary'],r['continuous']['adverse'];io,ia=r['independent']['ordinary'],r['independent']['adverse']
        lines.append(f"| {label} | {o['P']}/{a['P']} | {o['y2026']}/{a['y2026']} | {o['dd']}/{a['dd']} | {io['funded_days']}/{ia['funded_days']} | {io['without_top2']}/{ia['without_top2']} | {r['delays']} |")
        for sc,v in r['independent'].items():w=r['continuous'][sc];years.append(f"| {label}/{sc} | {v['by_year']} | {w['P']}/{w['y2026']} | {w['first_halt']} |")
    for name,txt in [('RESULTS35.md',lines),('YEAR35.md',years)]: (Q.HERE/name).write_text('\n'.join(txt)+'\n',encoding='utf-8',newline='\n')
    lines=['# Every changed campaign35','','Keys include source clock,direction and role;simultaneous parent/auxiliary campaigns are never overwritten.','',
        '| Cell/lane/index/controller/model/date/comparison | Kind | Candidate net | Control net | Initial/add lots candidate/control |',
        '|---|---|---:|---:|---|']
    for r in differences:
        x,y=r['candidate'],r['reference'];label='/'.join(str(r[k]) for k in ('config','lane','index','controller','model','date','comparison'))
        lines.append(f"| {label} | {r['kind']} | {x['net'] if x else ''} | {y['net'] if y else ''} | {(x['initial_lots'],x['added_lots']) if x else ''}/{(y['initial_lots'],y['added_lots']) if y else ''} |")
    (Q.HERE/'ANATOMY35.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print('REPORT35',len(rows),'books',len(daily),'daily rows',len(differences),'component comparisons')


if __name__=='__main__':main()

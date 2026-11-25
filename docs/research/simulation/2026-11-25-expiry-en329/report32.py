"""All-cell money,year,coverage and campaign anatomy. Read only after completed score."""
import run32 as Q
import evaluate29 as EV


def main():
    Q.verify_freeze();assert Q.V.read(Q.HERE/'completed32.json')['status']=='PASS'
    ix=Q.V.read(Q.HERE/'ledger-index32.json');rows=[];anatomy=[];daily=[]
    for key,item in ix.items():
        cid,lane,u,controller=key.split('|');c=Q.REG[cid];z=Q.V.read(Q.CACHE/item['file'])
        r=dict(config=cid,family=c.family,kind=c.kind,lane=lane,index=u,controller=controller,
               coverage='NORMALIZED_MINUTE' if lane=='MINUTE' else 'TWO_COMPLETE_REQUEST_PROXY_SESSIONS' if u=='NIFTY' else 'PARTIAL_PROXY',
               independent={sc:EV.summary(ds) for sc,ds in z['days'].items()},continuous={sc:EV.path(w) for sc,w in z['wallet'].items()},
               delays={n:round(sum(d['net'] for d in ds),2) for n,ds in z.items() if n.startswith('arrival_') or n in ('entry_plus1','sell_plus1','initial_plus1','add_plus1')})
        rows.append(r)
        for sc,ds in z['days'].items():
            for d in ds:daily.append(dict(config=cid,lane=lane,index=d['und'],date=d['day'],controller=controller,model=sc,net=d['net'],campaigns=len(d['groups']),unresolved=d['unresolved']))
        reference='CTL32:333:C10' if c.family==333 else 'REF32:EN319:0007'
        if c.family==338 and u=='BOTH':reference='EN338:0001'
        ref=reference+'|'+lane+'|'+u+'|'+controller
        if ref not in ix:ref=reference+'|'+lane+'|'+u+'|PRIMARY'
        if c.kind=='CELL' and ref in ix:
            old=Q.V.read(Q.CACHE/ix[ref]['file'])
            anatomy.append(dict(config=cid,lane=lane,index=u,controller=controller,
                           adverse=EV.anatomy(z['days']['adverse'],old['days']['adverse']),ordinary=EV.anatomy(z['days']['ordinary'],old['days']['ordinary'])))
            if c.family==333 and c.x['model']!='LINEAR30':
                base='EN333:0001' if c.x['cost_hurdle']==1.5 else 'EN333:0002'
                matched=Q.V.read(Q.CACHE/ix[base+'|'+lane+'|'+u+'|'+controller]['file'])
                anatomy.append(dict(config=cid,lane=lane,index=u,controller=controller,comparison='MATCHED_LINEAR30',
                                    adverse=EV.anatomy(z['days']['adverse'],matched['days']['adverse']),ordinary=EV.anatomy(z['days']['ordinary'],matched['days']['ordinary'])))
    Q.V.atomic(Q.HERE/'summary32.json',dict(rows=rows));Q.V.atomic(Q.HERE/'daily32.json',daily);Q.V.atomic(Q.HERE/'attribution32.json',anatomy)
    lines=['# Round32 complete results','','All history is exposed development. SECOND is a conditional normalized candle/participation proxy,not depth or broker fills. NIFTY means only the two complete-request Nov3/9 experiments;NIFTY_PARTIAL is incomplete Oct27. SENSEX and BOTH are partial proxies. No fabricated older-year seconds.','',
           '| Cell | Lane/index/controller | Independent adv / ord | Continuous adv / ord | 2026 adv / ord | DD adv / ord | Adv dates / campaigns / wins | Without best2 adv / ord | Delays |','|---|---|---|---|---|---|---|---|---|']
    years=['# Round32 years and continuity','','| Cell/lane/index/controller | Model | Independent years | Continuous net | 2026 | First halt |','|---|---|---|---:|---:|---|']
    for r in rows:
        a,o=r['independent']['adverse'],r['independent']['ordinary'];ca,co=r['continuous']['adverse'],r['continuous']['ordinary']
        name=r['lane']+'/'+r['index']+'/'+r['controller']
        lines.append(f"| {r['config']} | {name} | {a['net']} /{o['net']} | {ca['P']} /{co['P']} | {ca['y2026']} /{co['y2026']} | {ca['dd']} /{co['dd']} | {a['funded_days']} /{a['campaigns']} /{a['won']} | {a['without_top2']} /{o['without_top2']} | {r['delays']} |")
        for sc,metrics in r['independent'].items():
            w=r['continuous'][sc];years.append(f"| {r['config']}/{name} | {sc} | {metrics['by_year']} | {w['P']} | {w['y2026']} | {w['first_halt']} |")
    for name,txt in [('RESULTS32.md',lines),('YEAR32.md',years)]:
        (Q.HERE/name).write_text('\n'.join(txt)+'\n',encoding='utf-8',newline='\n')
    lines=['# Changed-campaign anatomy32','','The inherited `resized` bucket includes exit changes;inspect actual lots. Every changed date is below and machine-readable in attribution32.json.','']
    for r in anatomy:
        lines+=['## '+r['config']+' '+r['lane']+'/'+r['index']+'/'+r['controller'],'']
        for sc in ('adverse','ordinary'):
            lines+=['### '+sc,'','| Date | Change | Cell | Comparator | Items |','|---|---:|---:|---:|---|']
            lines += [f"| {d['day']} | {d['diff']} | {d['cell']} | {d['comparator']} | {d['items']} |" for d in r[sc]['days']]
    (Q.HERE/'ANATOMY32.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print('REPORT32',len(rows),'books',len(daily),'day/model/controller rows')


if __name__=='__main__':main()

"""All-cell attribution,activity,years and components. Exposed development only."""
from collections import Counter
import numpy as np
import run34 as Q
import evaluate29 as EV


def comparator(c):
    if c.family==351:
        idx=0 if c.x['cost_hurdle']==1 else 1
        if c.x['disagreement_action']=='ONE_LOT':return 'EN351:0001' if idx==0 else 'EN351:0003'
        return 'CTL34:351:TEN_ONLY:'+str(idx)
    if c.family in (352,353):
        idx=1 if c.x['persistence_seconds']==15 else 2
        if c.family==352 and c.x['arm']=='PRICE_2X':
            if idx==1:return 'REF34:S15' if c.context=='B' else 'REF34:MG'
            idx=1
        return 'EN352:'+str(idx).zfill(4)+'~'+c.context
    if c.family==358:return 'EN358:0002'
    if c.family in (344,345,346,347,348,349,350,351):return 'EN344:0004'
    return 'REF34:B'


def main():
    Q.verify_freeze();assert Q.R.read(Q.HERE/'completed34.json')['status']=='PASS'
    ix=Q.R.read(Q.HERE/'ledger-index34.json');rows=[];anatomy=[];daily=[];components=[];screens=[];rng=np.random.default_rng(344358)
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');c=Q.REG[cid];z=Q.R.read(Q.CACHE/item['file'])
        r=dict(config=cid,family=c.family,context=c.context,kind=c.kind,lane=lane,index=u,controller=ctl,
            coverage='NORMALIZED_MINUTE' if lane=='MINUTE' else 'TWO_REQUEST_COMPLETE_PROXY' if u=='NIFTY' else 'PARTIAL_PROXY',
            independent={sc:EV.summary(ds) for sc,ds in z['days'].items()},continuous={sc:EV.path(w) for sc,w in z['wallet'].items()},
            delays={n:round(sum(d['net'] for d in ds),2) for n,ds in z.items() if n.startswith('arrival_') or n in ('entry_plus1','sell_plus1','initial_plus1','add_plus1')})
        rows.append(r)
        for sc,ds in z['days'].items():
            for d in ds:
                daily.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=d['day'],net=d['net'],campaigns=len(d['groups']),unresolved=d['unresolved']))
                for g in d['groups']:
                    pp=g['positions'];n=sum(p['net'] for p in pp);fees=sum(p['fees'] for p in pp)
                    components.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=d['day'],gid=g['id'],role=g.get('role34','P'),direction=g['d'],net=round(n,2),fees=round(fees,2),gross=round(n+fees,2),initial_lots=g['original_lots'],added_lots=sum(p['lots'] for p in pp[1:]),original_R0=g['R'],entry_minute=g['entry_minute'],exits=dict(Counter(e.get('reason') for p in pp for e in p['events'] if e['side']=='SELL'))))
        if c.kind!='CELL':continue
        ref='|'.join((comparator(c),lane,u,ctl))
        if ref not in ix:ref='|'.join((comparator(c),lane,u,'PRIMARY'))
        if ref not in ix:ref='|'.join(('REF34:B',lane,u,ctl if 'REF34:B|'+lane+'|'+u+'|'+ctl in ix else 'PRIMARY'))
        old=Q.R.read(Q.CACHE/ix[ref]['file']);a=dict(config=cid,lane=lane,index=u,controller=ctl,comparator=ref)
        for sc in ('ordinary','adverse'):
            a[sc]=EV.anatomy(z['days'][sc],old['days'][sc]);aa={d['day']:d for d in z['days'][sc]};bb={d['day']:d for d in old['days'][sc]};dates=sorted(aa)
            delta=np.array([aa[d]['net']-bb[d]['net'] for d in dates]);samples=rng.integers(0,len(dates),size=(10000,len(dates)),dtype=np.int32);bounds=np.quantile(delta[samples].sum(1),[.025,.975]).tolist()
            new=[d for d in dates if aa[d]['groups'] and not bb[d]['groups']]
            screens.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,comparator=ref,changed_dates=int(np.count_nonzero(abs(delta)>.005)),new_funded_dates=len(new),new_date_net=round(sum(aa[d]['net'] for d in new),2),bootstrap_delta_interval=bounds,net_without_best2=r['independent'][sc]['without_top2'],qualified=False,formal_significance=False))
        anatomy.append(a)
        if c.family in (344,345,346,347,348,349,350,351):
            bkey='|'.join(('REF34:B',lane,u,ctl))
            if bkey not in ix:bkey='|'.join(('REF34:B',lane,u,'PRIMARY'))
            base=Q.R.read(Q.CACHE/ix[bkey]['file']);ab=dict(config=cid,lane=lane,index=u,controller=ctl,comparator=bkey,comparison='B_CONTEXT')
            for sc in ('ordinary','adverse'):
                ab[sc]=EV.anatomy(z['days'][sc],base['days'][sc]);aa={d['day']:d for d in z['days'][sc]};bb={d['day']:d for d in base['days'][sc]};dates=sorted(aa)
                delta=np.array([aa[d]['net']-bb[d]['net'] for d in dates]);new=[d for d in dates if aa[d]['groups'] and not bb[d]['groups']]
                sampled=rng.integers(0,len(dates),size=(10000,len(dates)),dtype=np.int32)
                screens.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,comparison='B_CONTEXT',comparator=bkey,changed_dates=int(np.count_nonzero(abs(delta)>.005)),new_funded_dates=len(new),new_date_net=round(sum(aa[d]['net'] for d in new),2),bootstrap_delta_interval=np.quantile(delta[sampled].sum(1),[.025,.975]).tolist(),net_without_best2=r['independent'][sc]['without_top2'],qualified=False,formal_significance=False))
            anatomy.append(ab)
    for name,value in [('summary34.json',dict(rows=rows)),('attribution34.json',anatomy),('daily34.json',daily),('components34.json',components),('screens34.json',dict(rows=screens,formal_significance=False,qualified=False))]:Q.R.atomic(Q.HERE/name,value)
    lines=['# Complete round34 results','','All history exposed. Minute/native books differ;native NIFTY onlytwo request-complete proxy days,other native cohorts partial. No broker depth/master/receipt-time proof. No qualification.','',
        '| Cell/lane/index/controller | Adv/ord continuous | 2026adv/ord | DDadv/ord | Funded dates adv/ord | Campaigns adv/ord | Without best2 adv/ord | Delays |',
        '|---|---:|---:|---:|---:|---:|---:|---|']
    years=['# Round34 all years','','| Cell/lane/index/controller/model | Independent years | Continuous net/2026 | First halt |','|---|---|---|---|']
    for r in rows:
        name='/'.join(r[k] for k in ('config','lane','index','controller'));a,o=r['continuous']['adverse'],r['continuous']['ordinary'];ia,io=r['independent']['adverse'],r['independent']['ordinary']
        lines.append(f"| {name} | {a['P']}/{o['P']} | {a['y2026']}/{o['y2026']} | {a['dd']}/{o['dd']} | {ia['funded_days']}/{io['funded_days']} | {ia['campaigns']}/{io['campaigns']} | {ia['without_top2']}/{io['without_top2']} | {r['delays']} |")
        for sc,y in r['independent'].items():w=r['continuous'][sc];years.append(f"| {name}/{sc} | {y['by_year']} | {w['P']}/{w['y2026']} | {w['first_halt']} |")
    for name,txt in [('RESULTS34.md',lines),('YEAR34.md',years)]: (Q.HERE/name).write_text('\n'.join(txt)+'\n',encoding='utf-8',newline='\n')
    lines=['# Changed-campaign anatomy34','','Resized bucket may include exit-only changes;actual lots/components are saved separately.','']
    for a in anatomy:
        lines+=['## '+a['config']+'/'+a['lane']+'/'+a['index']+'/'+a['controller'],'','Comparator:'+a['comparator'],'']
        for sc in ('ordinary','adverse'):
            lines+=['### '+sc,'','| Date | Delta | Candidate | Control | Items |','|---|---:|---:|---:|---|']
            lines += [f"| {d['day']} | {d['diff']} | {d['cell']} | {d['comparator']} | {d['items']} |" for d in a[sc]['days']]
    (Q.HERE/'ANATOMY34.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print('REPORT34',len(rows),'books',len(daily),'daily model/controller rows')


if __name__=='__main__':main()

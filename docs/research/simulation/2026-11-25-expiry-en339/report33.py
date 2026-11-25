"""All outcomes,components and matched controls;no prospective inference."""
from collections import Counter
import run33 as R
import evaluate29 as EV


def comparator(c):
    return 'CTL32:333:C10' if c.family==339 else 'EN331:0001' if c.family==342 and c.x['window_seconds']==30 else 'EN331:0003' if c.family==342 else 'REF32:EN319:0007'


def locked_intents():
    """Isolated identical source/contract/limit/exit time;not a strategy ledger."""
    rows=[];c=R.REG['REF32:EN319:0007'];s=R.native_settings(c)
    for u,date in R.Q.native_keys():
        t=R.Q.DATA.load(u,date);pm=R.S.planmap(t,c,s);sp=R.V.L4.spec_of(t)
        with R.V.Q30.V.V.H28.install():
            with R.V.Q30.V.V.Q27.scope(t,s):
                for i,p in pm.items():
                    choice=R.H.entry(t,i,p,s,R.Q.E.entry_plan)
                    if choice is None:continue
                    j=choice['j'];limit=choice['limit'];reserve=R.V.R.reserve(sp,limit,1)
                    for model in ('ordinary','adverse'):
                        for arrival in (1,3,10):
                            bi=i+arrival+2;si=i+480+arrival+2
                            r=dict(index=u,date=date,source_i=i,j=j,direction=p['d'],model=model,arrival_seconds=arrival,limit=limit,
                                reserve=reserve/100,source_decision_second=int(t.seconds24[i]),buy_raw_second=int(t.raw_seconds24[bi]) if bi<t.n else None,
                                status='UNAVAILABLE',scope='One independent lot,full original limit,one arrival attempt,fixed source+8minute exit;no strategy slots/stops/adds. OHLC capacity proxy only.')
                            if si>=t.n or t.minute[i]+8>=914 or reserve>250000:r['status']='OUT_OF_WINDOW_OR_CAP';rows.append(r);continue
                            n,buy=R.V.I.execute(t,bi,j,'BUY',model,1,{},s.get('participation',.2),0)
                            if not n or buy>limit:r['status']='ENTRY_REFUSED';rows.append(r);continue
                            n,sell=R.V.I.execute(t,si,j,'SELL',model,1,{},s.get('participation',.2),0)
                            r.update(status='MODELED_ENDPOINTS' if n else 'EXIT_UNAVAILABLE',buy=buy,sell=sell if n else None)
                            if n:
                                q=sp.lot;fees=R.V.L4.fee(sp,buy,q,True)+R.V.L4.fee(sp,sell,q,False)
                                r.update(fees=round(fees,2),net=round((sell-buy)*q-fees,2))
                            rows.append(r)
    R.V.atomic(R.HERE/'locked-intents33.json',dict(rows=rows,not_a_portfolio_or_strategy=True))


def main():
    R.verify_freeze();assert R.V.read(R.HERE/'completed33.json')['status']=='PASS'
    ix=R.V.read(R.HERE/'ledger-index33.json');rows=[];anatomy=[];components=[];daily=[];pairing=[]
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');c=R.REG[cid];z=R.V.read(R.CACHE/item['file'])
        rows.append(dict(config=cid,family=c.family,kind='CELL' if cid in R.OWN else 'REFERENCE',lane=lane,index=u,controller=ctl,
            independent={sc:EV.summary(ds) for sc,ds in z['days'].items()},continuous={sc:EV.path(w) for sc,w in z['wallet'].items()},
            delays={n:round(sum(d['net'] for d in ds),2) for n,ds in z.items() if n.startswith('arrival_') or n in ('entry_plus1','sell_plus1','initial_plus1','add_plus1')}))
        for sc,ds in z['days'].items():
            for d in ds:
                daily.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=d['day'],net=d['net'],campaigns=len(d['groups']),unresolved=d['unresolved']))
                for g in d['groups']:
                    pp=g['positions'];fees=sum(p['fees'] for p in pp);net=sum(p['net'] for p in pp)
                    components.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=d['day'],gid=g['id'],
                        initial_lots=g['original_lots'],added_lots=sum(p['lots'] for p in pp[1:]),net=round(net,2),fees=round(fees,2),gross=round(net+fees,2),
                        exits=dict(Counter(e.get('reason') for p in pp for e in p['events'] if e['side']=='SELL'))))
        if cid not in R.OWN:continue
        ref=comparator(c)+'|'+lane+'|'+u+'|'+ctl
        if ref not in ix:ref=comparator(c)+'|'+lane+'|'+u+'|PRIMARY'
        old=R.V.read(R.CACHE/ix[ref]['file'])
        anatomy.append(dict(config=cid,lane=lane,index=u,controller=ctl,comparator=ref,
            adverse=EV.anatomy(z['days']['adverse'],old['days']['adverse']),ordinary=EV.anatomy(z['days']['ordinary'],old['days']['ordinary'])))
        if c.family==341:
            base=R.V.read(R.CACHE/ix['EN341:0001|'+lane+'|'+u+'|'+ctl]['file'])
            for sc in ('ordinary','adverse'):
                aa={(d['day'],g['positions'][0]['decision_i'],g['d']):g for d in z['days'][sc] for g in d['groups']}
                bb={(d['day'],g['positions'][0]['decision_i'],g['d']):g for d in base['days'][sc] for g in d['groups']}
                both=aa.keys()&bb.keys()
                pairing.append(dict(config=cid,index=u,model=sc,common=len(both),candidate_only=len(aa.keys()-bb.keys()),baseline_only=len(bb.keys()-aa.keys()),
                    common_net_delta=round(sum(sum(p['net'] for p in aa[k]['positions'])-sum(p['net'] for p in bb[k]['positions']) for k in both),2),
                    scope='Common source campaign keys;position-dependent exits/adds remain stateful,so this is not a pure locked-exit price effect.'))
    R.V.atomic(R.HERE/'summary33.json',dict(rows=rows));R.V.atomic(R.HERE/'attribution33.json',anatomy)
    R.V.atomic(R.HERE/'components33.json',components);R.V.atomic(R.HERE/'daily33.json',daily);R.V.atomic(R.HERE/'pairing33.json',pairing)
    lines=['# Complete results33','','Exposed development only;SECOND NIFTY is two complete-request proxy sessions,NIFTY_PARTIAL andSENSEX partial. No dated broker master or depth. No qualification.','',
           '| Cell/lane/index/controller | Adv/ordinary continuous | 2026 adv/ordinary | DD adv/ordinary | Campaigns adv/ordinary | Without best2 adv/ordinary | Delay net |',
           '|---|---:|---:|---:|---:|---:|---|']
    years=['# Years33','','| Cell/lane/index/controller/model | Fresh years | Continuous net/2026 | First halt |','|---|---|---|---|']
    for r in rows:
        a,o=r['continuous']['adverse'],r['continuous']['ordinary'];ia,io=r['independent']['adverse'],r['independent']['ordinary'];name='/'.join(str(r[k]) for k in ('config','lane','index','controller'))
        lines.append(f"| {name} | {a['P']}/{o['P']} | {a['y2026']}/{o['y2026']} | {a['dd']}/{o['dd']} | {ia['campaigns']}/{io['campaigns']} | {ia['without_top2']}/{io['without_top2']} | {r['delays']} |")
        for sc,y in r['independent'].items():w=r['continuous'][sc];years.append(f"| {name}/{sc} | {y['by_year']} | {w['P']}/{w['y2026']} | {w['first_halt']} |")
    for name,txt in [('RESULTS33.md',lines),('YEAR33.md',years)]:
        (R.HERE/name).write_text('\n'.join(txt)+'\n',encoding='utf-8',newline='\n')
    lines=['# Campaign anatomy33','','Generic resized label includes exit-only changes. Full components and fee events remain indexed.','']
    for r in anatomy:
        lines+=['## '+r['config']+'/'+r['lane']+'/'+r['index']+'/'+r['controller'],'','Comparator:'+r['comparator'],'']
        for sc in ('ordinary','adverse'):
            lines+=['### '+sc,'','| Date | Delta | Candidate | Control | Items |','|---|---:|---:|---:|---|']
            lines += [f"| {d['day']} | {d['diff']} | {d['cell']} | {d['comparator']} | {d['items']} |" for d in r[sc]['days']]
    (R.HERE/'ANATOMY33.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    locked_intents()
    print('REPORT33',len(rows),'books',len(daily),'daily rows')


if __name__=='__main__':main()

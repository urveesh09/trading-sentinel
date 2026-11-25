"""Reporting-only frozen-protocol screens and component distinctions;never scores."""
from collections import Counter
import run34 as Q
import report34 as P


def components(d):
    out={}
    for g in d['groups']:
        p=g['positions'][0]
        key=(p['decision_i'],g['d'],g.get('role34','P'))
        buys=[(p['j'],e['i'],e['price'],e['lots']) for p in g['positions'] for e in p['events'] if e['side']=='BUY']
        sells=[(p['j'],e['i'],e['price'],e['lots'],e.get('reason')) for p in g['positions'] for e in p['events'] if e['side']=='SELL']
        out[key]=dict(net=round(sum(p['net'] for p in g['positions']),2),buys=buys,sells=sells,
            quantity=sum(p['lots'] for p in g['positions']),contracts=[p['j'] for p in g['positions']])
    return out


def main():
    Q.verify_freeze();ix=Q.R.read(Q.HERE/'ledger-index34.json')
    summary=Q.R.read(Q.HERE/'summary34.json')['rows'];lookup={
        '|'.join(r[k] for k in ('config','lane','index','controller')):r for r in summary}
    screens=[];details=[];factorial=[]
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');c=Q.REG[cid]
        if c.kind!='CELL':continue
        ref='|'.join((P.comparator(c),lane,u,ctl))
        if ref not in ix:ref='|'.join((P.comparator(c),lane,u,'PRIMARY'))
        if ref not in ix:continue
        z=Q.R.read(Q.CACHE/item['file']);b=Q.R.read(Q.CACHE/ix[ref]['file']);r=lookup[key];br=lookup[ref]
        reasons=[];year_support={};counts={}
        for sc in ('ordinary','adverse'):
            aa={d['day']:d for d in z['days'][sc]};bb={d['day']:d for d in b['days'][sc]}
            assert aa.keys()==bb.keys();changed=[];new=[]
            for date,a in aa.items():
                base=bb[date];ca,cb=components(a),components(base)
                if ca!=cb:changed.append(date)
                if a['groups'] and not base['groups']:new.append(date)
                for k in ca.keys()|cb.keys():
                    x,y=ca.get(k),cb.get(k)
                    if x==y:continue
                    if y is None:kind='NEW_WINNER' if x['net']>0 else 'NEW_LOSER'
                    elif x is None:kind='REMOVED_WINNER' if y['net']>0 else 'SAVED_LOSER'
                    elif x['buys']==y['buys']:kind='EXIT_ONLY'
                    elif x['contracts']!=y['contracts']:kind='CONTRACT_OR_ADMISSION'
                    elif x['quantity']!=y['quantity']:kind='SIZE_OR_ADD'
                    else:kind='BUY_PRICE_OR_CLOCK'
                    details.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=date,
                        comparator=ref,kind=kind,key=k,candidate=x,control=y))
            w,bw=r['continuous'][sc],br['continuous'][sc]
            if w['P']<=bw['P']:reasons.append(sc+':CONTINUOUS_NOT_BETTER')
            if w['dd']>max(1.25*bw['dd'],500):reasons.append(sc+':DRAWDOWN')
            if r['independent'][sc]['without_top2']<=0:reasons.append(sc+':TAIL_CONCENTRATION')
            if len(changed)<10:reasons.append(sc+':FEWER_THAN10_CHANGED_DATES')
            for year in sorted({d[:4] for d in aa}):
                dates=[d for d in aa if d.startswith(year)]
                support=sum(bool(aa[d]['groups'] or bb[d]['groups']) for d in dates)
                net=sum(aa[d]['net'] for d in dates);base=sum(bb[d]['net'] for d in dates)
                status='INCONCLUSIVE' if support<10 else 'PASS' if net>=0 and net-base>=-max(500,.1*abs(base)) else 'FAIL'
                year_support[sc+'|'+year]=dict(funded_union=support,net=round(net,2),control=round(base,2),status=status)
                if status!='PASS':reasons.append(sc+':YEAR_'+year+'_'+status)
            newnet=round(sum(aa[d]['net'] for d in new),2)
            counts[sc]=dict(changed_dates=len(changed),new_funded_dates=len(new),new_date_net=newnet,
                profitably_more_active=len(new)>=10 and newnet>0)
        if lane!='MINUTE' or u not in ('NIFTY','SENSEX'):reasons.append('NATIVE_OR_PARTIAL_SAMPLE')
        screens.append(dict(config=cid,lane=lane,index=u,controller=ctl,comparator=ref,
            development_lead=not reasons,failed_or_inconclusive=reasons,activity=counts,years=year_support,
            live_qualified=False,formal_significance=False))
    # All eight EN358 cells are retained; effects use the complete fixed factorial.
    for u in ('NIFTY','NIFTY_PARTIAL','SENSEX'):
        for ctl in ('PRIMARY','LEGACY'):
            cells=[c for c in Q.REG.values() if c.family==358 and c.kind=='CELL']
            for sc in ('ordinary','adverse'):
                values={tuple(c.x[k] for k in ('auxiliary_MG','parent_exit','parent_A50_add')):
                    lookup['|'.join((c.id,'SECOND',u,ctl))]['continuous'][sc]['P'] for c in cells}
                effects={}
                for mask in range(1,8):
                    effects[str(mask)]=round(sum(v*((1 if k[0]=='ON' else -1) if mask&1 else 1)*
                        ((1 if k[1]=='S15' else -1) if mask&2 else 1)*
                        ((1 if k[2]=='ON' else -1) if mask&4 else 1) for k,v in values.items())/4,2)
                factorial.append(dict(index=u,controller=ctl,model=sc,
                    cells={str(k):v for k,v in values.items()},effects=effects,
                    convention='2*mean signed response;bits1aux,2exit,4add;not independent proof'))
    Q.R.atomic(Q.HERE/'development-screen34.json',dict(rows=screens,live_qualified=False))
    Q.R.atomic(Q.HERE/'component-differences34.json',details)
    Q.R.atomic(Q.HERE/'factorial34.json',factorial)
    print('DELIVERY34',len(screens),'screens',len(details),'component contrasts',len(factorial),'factorial rows')


if __name__=='__main__':main()

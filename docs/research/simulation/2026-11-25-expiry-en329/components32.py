"""Post-score descriptive component ledger. Does not alter or rerun strategies."""
from collections import Counter
import run32 as Q


def main():
    Q.verify_freeze()
    ix=Q.V.read(Q.HERE/'ledger-index32.json');rows=[];campaigns=[]
    counts=Q.V.read(Q.HERE/'phase0-32.json')['rows']
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');c=Q.REG[cid]
        if c.kind!='CELL':continue
        z=Q.V.read(Q.CACHE/item['file'])
        for sc,ds in z['days'].items():
            n=Counter();gross=fees=net=reserve=0.;dates=[]
            for d in ds:
                if lane=='SECOND':n['plans']+=counts[cid]['SECOND|'+d['und']+'|'+d['day']]['plans']
                n['expiry_dates']+=1;n['funded_dates']+=bool(d['groups']);n['zero_funded_dates']+=not bool(d['groups'])
                n['unresolved']+=d['unresolved'];n['modeled_assumed_writeoffs']+=bool(d['assumed_writeoff'])
                for e in d['trace']:n['trace:'+e['event']]+=1
                for g in d['groups']:
                    positions=g['positions'];pn=round(sum(p['net'] for p in positions),2)
                    pf=round(sum(p['fees'] for p in positions),2)
                    reasons=Counter(e.get('reason','') for p in positions for e in p['events'] if e['side']=='SELL')
                    n['campaigns']+=1;n['winning_campaigns']+=pn>0;n['added_campaigns']+=len(positions)>1
                    for reason,k in reasons.items():n['exit:'+reason]+=k
                    campaigns.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=d['day'],gid=g['id'],
                        direction=g['d'],net=pn,fees=pf,gross=round(pn+pf,2),original_R0=g['R'],
                        initial_lots=g['original_lots'],added_lots=sum(p['lots'] for p in positions[1:]),
                        entry_minute=g['entry_minute'],exits=dict(reasons),
                        exit_minutes=[float(p.get('exit_i',-1)) if lane=='MINUTE' else None for p in positions]))
                    net+=pn;fees+=pf
                reserve=max(reserve,d['bank'].get('committed',0)/100)
            # Assumed/unresolved valuation can differ from the sum of closed positions.
            filled_net=round(net,2);reported_net=round(sum(d['net'] for d in ds),2)
            rows.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,counts=dict(n),
                modeled_position_net=filled_net,fees=round(fees,2),modeled_gross=round(filled_net+fees,2),
                reported_net=reported_net,valuation_difference=round(reported_net-filled_net,2),
                note='SECOND plans are saved pre-money counts;MINUTE plan count is not reconstructed here. No broker/depth execution claim.'))
    Q.V.atomic(Q.HERE/'components32.json',dict(rows=rows,campaigns=campaigns))
    lines=['# Component ledger32','','All rows,including losing/zero/partial cohorts,are in components32.json. Counts are cumulative per configuration,not independent discoveries. Fees include the position events recorded by the frozen engine;modeled gross is net plus those charges. Exit-minute array in JSON is an index diagnostic,not wall time.','',
        '| Cell/lane/index/controller | Model | Funded/total dates | Campaigns/wins/adds | Position gross | Fees | Reported net | Exit event counts |',
        '|---|---|---:|---:|---:|---:|---:|---|']
    for r in rows:
        n=r['counts'];ex={k[5:]:v for k,v in n.items() if k.startswith('exit:')}
        lines.append(f"| {r['config']}/{r['lane']}/{r['index']}/{r['controller']} | {r['model']} | {n['funded_dates']}/{n['expiry_dates']} | {n.get('campaigns',0)}/{n.get('winning_campaigns',0)}/{n.get('added_campaigns',0)} | {r['modeled_gross']} | {r['fees']} | {r['reported_net']} | {ex} |")
    (Q.HERE/'COMPONENTS32.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print('COMPONENT32',len(rows),'panels',len(campaigns),'campaign records')


if __name__=='__main__':main()

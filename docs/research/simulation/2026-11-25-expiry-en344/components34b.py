"""Explicit unresolved-premium component reporting;frozen renderers retained."""
import run34 as Q


def group_value(g,lot):
    realized=sum(p['net'] for p in g['positions'])
    debit=sum(p['entry']*p['open']*lot for p in g['positions'])
    fees=sum(p['fees'] for p in g['positions'])
    return dict(realized_net=round(realized,2),unresolved_premium_debit=round(debit,2),
        net=round(realized-debit,2),fees=round(fees,2),gross=round(realized-debit+fees,2))


def main():
    Q.verify_freeze();ix=Q.R.read(Q.HERE/'ledger-index34.json');rows=[];days=[]
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');z=Q.R.read(Q.CACHE/item['file'])
        for sc,ds in z['days'].items():
            for d in ds:
                gs=[]
                for g in d['groups']:
                    r=dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=d['day'],
                        gid=g['id'],role=g.get('role34','P'),direction=g['d'],entry_minute=g['entry_minute'],
                        initial_lots=g['original_lots'],added_lots=sum(p['lots'] for p in g['positions'][1:]),
                        original_R0=g['R'],**group_value(g,{'NIFTY':65,'SENSEX':20}[d['und']]))
                    rows.append(r);gs.append(r)
                assert abs(sum(g['net'] for g in gs)-d['net'])<.011,(key,sc,d['day'],'campaign reconciliation')
                days.append(dict(config=cid,lane=lane,index=u,controller=ctl,model=sc,date=d['day'],
                    net=d['net'],realized_net=round(sum(g['realized_net'] for g in gs),2),
                    unresolved_premium_debit=round(sum(g['unresolved_premium_debit'] for g in gs),2)))
    Q.R.atomic(Q.HERE/'components34b.json',rows);Q.R.atomic(Q.HERE/'settlement-separation34.json',days)
    changed=sum(r['unresolved_premium_debit']>0 for r in rows)
    Q.R.atomic(Q.HERE/'component-report34b.json',dict(status='PASS',rows=len(rows),unresolved_components=changed,
        disclosure='Frozen report34/delivery34 component net uses realized p.net;34b separately shows unresolved premium debit and reconciles each day. Strategy/summary/cash engines unchanged;no financial rescore.',
        finance_convention='Unresolved premium is worst-case debit,not an exchange settlement or real sale'))
    print('COMPONENT34B PASS',len(rows),'campaigns',changed,'with unresolved premium')


if __name__=='__main__':main()

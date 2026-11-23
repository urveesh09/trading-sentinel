"""Full fixed-grid anatomy, cash/mark metrics and component comparisons."""
from collections import Counter
import run17 as Q
import evaluate17 as EV

def e(s):return s.replace('|',r'\|')

def main():
    Q.verify_freeze();out=Q.read(Q.HERE/'results17.json');reg=Q.F.registry();records=Q.Records(Q.read(Q.HERE/'ledger-index17.json'))
    lines=['# EN186–EN200 anatomy','','All history exposed. Normalized bar execution; no live qualification. Highest-wallet rows are descriptive, not selected winners.','',
        '|Family|Cohort|Highest adverse wallet cell|Continuous net|Marked DD|Own-parent independent gain|Status|',
        '|---|---|---|---:|---:|---:|---|'];table=['# Every cell/control/reference','','Amounts include declared fees. Independent and chronological results are different contracts.','',
        '|Cell/cohort|Independent adverse|Without best|Continuous ordinary|Continuous adverse|Marked adverse DD|Trades|Status|',
        '|---|---:|---:|---:|---:|---:|---:|---|'];components=['# Matched component ledger','','Same cash/risk contracts unless explicitly labelled. Additional size alone is not an entry edge.','',
        '|Cell/cohort|Control|Independent gain|Continuous gain|DD difference|Changed parents|',
        '|---|---|---:|---:|---:|---:|'];summary={};tails=[]
    for key in records:
        a=records[key];m=a['metrics']['adverse'];w=a['wallet']['adverse'];z=out['checks'].get(key,{})
        table.append(f"|{e(key)}|{m['net']:.2f}|{m['without_best']:.2f}|{a['wallet']['ordinary']['P']:.2f}|{w['P']:.2f}|{w['liq_dd']:.2f}|{m['trades']}|{z.get('status','CONTROL')}|")
        if z.get('role')=='PRIMARY':
            for d in a['days']['adverse']:
                for g in d['groups']:
                    for p in g['positions']:
                        sell=sum(z['price']*z['lots'] for z in p['events'] if z['side']=='SELL');buy=p['entry']*p['lots']
                        if not p['open'] and buy and sell/buy>=3:
                            tails.append(dict(key=key,day=d['day'],pid=p['pid'],entry=p['entry'],lots=p['lots'],gross_cash_multiple=sell/buy,net=p['net'],events=p['events']))
    for family in range(186,201):
        for u in ('NIFTY','SENSEX'):
            keys=[k for k,z in out['checks'].items() if k.startswith(f'EN{family}:') and k.endswith('|'+u)]
            key=max(keys,key=lambda k:records[k]['wallet']['adverse']['P']);a=records[key];w=a['wallet']['adverse'];z=out['checks'][key]
            lines.append(f"|EN{family}|{u}|{e(key)}|{w['P']:.2f}|{w['liq_dd']:.2f}|{z['paired']['sum']:.2f}|{z['status']}|")
            summary[f'EN{family}|{u}']=dict(key=key,metrics=a['metrics'],wallet={s:{k:v for k,v in z.items() if k!='days'} for s,z in a['wallet'].items()},checks=z,
                status_counts=dict(Counter(out['checks'][k]['status'] for k in keys)))
    for c in reg:
        if c.kind!='CELL':continue
        for u in ('NIFTY','SENSEX'):
            key=c.id+'|'+u;a=records[key]
            for n in reg:
                if n.kind!='CONTROL' or not n.id.startswith(c.id+':'):continue
                bk=n.id+'|'+u;b=records[bk];p=EV.pair(a['days']['adverse'],b['days']['adverse'])
                components.append(f"|{e(key)}|{e(n.id)}|{p['sum']:.2f}|{a['wallet']['adverse']['P']-b['wallet']['adverse']['P']:.2f}|{a['wallet']['adverse']['liq_dd']-b['wallet']['adverse']['liq_dd']:.2f}|{p['changed_parents']}|")
    for name,ls in (('ANATOMY17.md',lines),('ANATOMY17-tables.md',table),('COMPONENTS17.md',components)):(Q.HERE/name).write_text('\n'.join(ls)+'\n',encoding='utf-8')
    Q.atomic(Q.HERE/'summary17.json',summary);Q.atomic(Q.HERE/'tails17.json',tails);print('REPORT17 SAVED',out['nominated'])

if __name__=='__main__':main()

"""Complete fixed-grid reporting; no parameter selection or live registration."""
from collections import Counter
import run15 as R
import evaluate15 as EV

def tail(ds):
    out=[]
    for d in ds:
        for p in d['parents']:
            buy=sum(e['price']*e['lots'] for e in p['events'] if e['side']=='BUY');sell=sum(e['price']*e['lots'] for e in p['events'] if e['side']=='SELL')
            if not p.get('open') and buy and sell/buy>=3:out.append(dict(day=d['day'],direction=p['d'],strike=p['strike'],multiple=sell/buy,net=p['net'],events=p['events']))
    return out

def main():
    R.verify_freeze();reg=R.F.registry();records=R.Records(R.read(R.HERE/'ledger-index15.json'));out=R.read(R.HERE/'results15.json');checks=out['checks'];tables=['# Round15 all cells and references','','All history exposed; normalized minute-proxy execution, strict elapsed clock. Not qualification.','',
        '|Policy/cohort|Independent adverse|Continuous ordinary|Continuous adverse|Marked adverse DD|Without best|Trades|Status|','|---|---:|---:|---:|---:|---:|---:|---|'];tails={};summary={};lines=['# EN171–EN180 anatomy','','No live strategy/capital/registration changed. All dates previously studied.','',
        '|Family|Primary scope|Highest adverse wallet cell|Adverse net|Marked DD|Paired improvement|Status|','|---|---|---|---:|---:|---:|---|']
    for key in records:
        a=records[key];z=checks.get(key,{});m=a['metrics']['adverse'];tables.append(f"|{key}|{m['net']:.2f}|{a['wallet']['ordinary']['P']:.2f}|{a['wallet']['adverse']['P']:.2f}|{a['wallet']['adverse']['liq_dd']:.2f}|{m['without_best']:.2f}|{m['trades']}|{z.get('status','CONTROL')}|");tails[key]=tail(a['days']['adverse'])
    for f in range(171,181):
        keys=[k for k,z in checks.items() if k.startswith(f'EN{f}:') and z['role']=='PRIMARY' and k in records]
        if not keys:lines.append(f'|EN{f}|quote|required evidence unavailable|—|—|—|INCONCLUSIVE_QUOTE_COVERAGE|');continue
        for u in sorted({k.split('|')[1] for k in keys}):
            group=[k for k in keys if k.endswith('|'+u)];key=max(group,key=lambda k:records[k]['wallet']['adverse']['P']);a=records[key];z=checks[key];w=a['wallet']['adverse']
            lines.append(f"|EN{f}|{u}|{key}|{w['P']:.2f}|{w['liq_dd']:.2f}|{z['paired']['sum']:.2f}|{z['status']}|")
            summary[f'EN{f}|{u}']=dict(highest_wallet=key,record={k:v for k,v in a.items() if k not in ('days','entry_plus1','sell_plus1')},checks=z,status_counts=dict(Counter(checks[k]['status'] for k in group)))
    component=['# Round15 matched control ledger','','All differences adverse; continuous and fixed-funding changes separated.','',
        '|Cell/cohort|Control|Independent difference|Continuous difference|Marked DD difference|Changed parents|','|---|---|---:|---:|---:|---:|'];components={}
    for c in reg:
        if c.kind!='CELL':continue
        for u in ('NIFTY','SENSEX'):
            key=c.id+'|'+u
            if key not in records or not EV.primary(c,u):continue
            a=records[key];rows={}
            for b in reg:
                bk=b.id+'|'+u
                if b.kind!='CONTROL' or not b.id.startswith(c.id+':') or bk not in records:continue
                z=records[bk];p=EV.pair(a['days']['adverse'],z['days']['adverse']);w=round(a['wallet']['adverse']['P']-z['wallet']['adverse']['P'],2);dd=round(a['wallet']['adverse']['liq_dd']-z['wallet']['adverse']['liq_dd'],2)
                rows[b.id]=dict(paired=p,continuous_difference=w,marked_dd_difference=dd);component.append(f"|{key}|{b.id}|{p['sum']:.2f}|{w:.2f}|{dd:.2f}|{p['changed_parents']}|")
            components[key]=rows
    for name,content in [('ANATOMY15.md',lines),('ANATOMY15-tables.md',tables),('COMPONENTS15.md',component)]:
        (R.HERE/name).write_text('\n'.join(content)+'\n',encoding='utf-8')
    R.atomic(R.HERE/'summary15.json',summary);R.atomic(R.HERE/'tails15.json',tails);R.atomic(R.HERE/'components15.json',components)
    print('REPORT15 SAVED',out['nominated'])

if __name__=='__main__':main()

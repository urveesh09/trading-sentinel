"""All-cell anatomy/components and calendar aggregates; no strategy selection."""
from collections import defaultdict,Counter
import run13 as R

def main():
    out=R.read(R.HERE/'results13.json');records=R.Records(R.read(R.HERE/'ledger-index13.json'));reg=R.F.registry();by={c.id:c for c in reg}
    tables=['# Round13 all cells/controls','','Studied history, current-policy normalized lots, modelled fills. Not a live qualification.','',
        '| Policy | Cohort | Dates | Adverse independent net | Continuous P | DD | Without best2 profit days | Trades |','|---|---|---:|---:|---:|---:|---:|---:|']
    quarters={};components={};dupes=defaultdict(list)
    for key in records:
        r=records[key];m=r['metrics']['adverse'];w=r['wallet']['adverse'];cid,u=key.split('|')
        tables.append(f"|{cid}|{u}|{m['sessions']}|{m['net']:.2f}|{w['P']:.2f}|{w['liq_dd']:.2f}|{m['without_top2']:.2f}|{m['trades']}|")
        years=defaultdict(float);q=defaultdict(lambda:dict(net=0.,fees=0.,trades=0,writeoff=0.))
        for d in r['days']['adverse']:
            years[d['day'][:4]]+=d['net'];quarter=d['day'][:4]+'Q'+str((int(d['day'][5:7])-1)//3+1)
            for field in ('net','fees','trades'):q[quarter][field]+=d[field]
            q[quarter]['writeoff']+=d.get('assumed_writeoff',0)
        assert abs(sum(a['net'] for a in q.values())-m['net'])<.1
        quarters[key]=dict(years={y:round(v,2) for y,v in years.items()},quarters={k:{f:round(v,2) for f,v in a.items()} for k,a in q.items()})
        if by[cid].kind=='CELL':dupes[u+'|'+R.economic_hash(r)].append(cid)
    tables+=['','## Every source gate/alias','']+[f"- {t['key']}: {t['status']}" for t in out['trials'] if t['status']!='SCORED']
    (R.HERE/'ANATOMY13-tables.md').write_text('\n'.join(tables)+'\n',encoding='utf-8')
    main=['# Round13 anatomy — EN146–EN160','','Final nomination: '+(', '.join(out['nominated']) or '**NONE**')+'.','',
        '| Family | Strongest NIFTY adverse continuous cell | Independent net | Continuous P | DD | Failed checks |','|---|---|---:|---:|---:|---|']
    for fam in range(146,161):
        keys=[k for k in records if k.startswith('EN'+str(fam)+':') and k.endswith('|NIFTY') and by[k.split('|')[0]].kind=='CELL']
        if not keys:main.append(f'|EN{fam}|SOURCE_GATED|||||');continue
        key=max(keys,key=lambda k:records[k]['wallet']['adverse']['P']);cid=key.split('|')[0];r=records[key];m=r['metrics']['adverse'];w=r['wallet']['adverse'];failed=', '.join(k for k,v in out['checks'][cid]['checks'].items() if not v)
        main.append(f"|EN{fam}|{cid}|{m['net']:.2f}|{w['P']:.2f}|{w['liq_dd']:.2f}|{failed}|")
    main+=['','Continuous versus independent results must not be added. SENSEX_TRANSPORT is a separately funded exposed cohort, not portfolio diversification. No Production or registration change.']
    (R.HERE/'ANATOMY13.md').write_text('\n'.join(main)+'\n',encoding='utf-8')
    lines=['# Round13 matched economic components','','Reason strings/parent wrappers alone do not count as economic changes. Adverse independent sessions.','',
        '| Cell | Own paired net | Without best2 improvement days | Changed parents | Actual exit mechanisms | Recent paired net |','|---|---:|---:|---:|---:|---:|']
    for cid,v in out['checks'].items():
        p=v['paired'];lines.append(f"|{cid}|{p['sum']:.2f}|{p['without_top2']:.2f}|{p['changed_parents']}|{p['mechanism']}|{v['recent']['sum']:.2f}|")
    (R.HERE/'COMPONENTS13.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    R.atomic(R.HERE/'quarterly13.json',quarters);R.atomic(R.HERE/'components13.json',out['checks'])
    R.atomic(R.HERE/'economic-aliases13.json',{k:v for k,v in dupes.items() if len(v)>1})
    R.atomic(R.HERE/'report-summary13.json',dict(ledgers=len(records),nominated=out['nominated'],trial_statuses=dict(Counter(t['status'] for t in out['trials']))))
    print('reports reconciled')

if __name__=='__main__':main()

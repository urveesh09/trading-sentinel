"""Reconciled all-cell anatomy, components, tail cashouts and training support."""
from collections import defaultdict,Counter
import run14 as R

def tail(days):
    rows=[]
    for d in days:
        for p in d['parents']:
            buy=sum(e['price']*e['lots'] for e in p['events'] if e['side']=='BUY');sell=sum(e['price']*e['lots'] for e in p['events'] if e['side']=='SELL');ratio=sell/buy if buy else 0
            rows.append(dict(day=d['day'],net=p['net'],fees=p['fees'],cashout_multiple=round(ratio,4),funded=p.get('funded14',False),replacement=p.get('meta14',{}).get('replacement14',False),mechanism=p.get('mechanism14',False),last_reason=next((e.get('reason') for e in reversed(p['events']) if e['side']=='SELL'),'UNRESOLVED')))
    return dict(parents=len(rows),three_x=sum(r['cashout_multiple']>=3 for r in rows),five_x=sum(r['cashout_multiple']>=5 for r in rows),ten_x=sum(r['cashout_multiple']>=10 for r in rows),funded=sum(r['funded'] for r in rows),replacement=sum(r['replacement'] for r in rows),top5=sorted(rows,key=lambda r:r['net'],reverse=True)[:5],exit_net={k:round(sum(r['net'] for r in rows if r['last_reason']==k),2) for k in sorted({r['last_reason'] for r in rows})})

def main():
    out=R.read(R.HERE/'results14.json');rs=R.Records(R.read(R.HERE/'ledger-index14.json'));by={c.id:c for c in R.F.registry()}
    table=['# Round14 all cells and controls','','Studied history, bar-fill proxies. Full effective bindings in freeze14.json.','',
    '|Policy|Cohort|Adverse reset-day net|Ordinary continuous P|Adverse continuous P|Adverse DD|Reset-day trades|3x cashouts|5x cashouts|Status|','|---|---|---:|---:|---:|---:|---:|---:|---:|---|'];tails={};calendar={}
    for key in rs:
        r=rs[key];cid,u=key.split('|');c=by[cid];w=r['wallet']['adverse'];m=r['metrics']['adverse'];a=tail(r['days']['adverse']);tails[key]=a
        status=out['checks'].get(cid,{}).get('status','CONTROL_OR_EXTERNAL') if u=='NIFTY' else 'DESCRIPTIVE_OTHER_COHORT'
        table.append(f"|{cid}|{u}|{m['net']:.2f}|{r['wallet']['ordinary']['P']:.2f}|{w['P']:.2f}|{w['liq_dd']:.2f}|{m['trades']}|{a['three_x']}|{a['five_x']}|{status}|")
        years=defaultdict(float);quarters=defaultdict(float)
        for d in r['days']['adverse']:years[d['day'][:4]]+=d['net'];quarters[d['day'][:4]+'Q'+str((int(d['day'][5:7])-1)//3+1)]+=d['net']
        assert abs(sum(years.values())-m['net'])<.05
        calendar[key]=dict(years={k:round(v,2) for k,v in years.items()},quarters={k:round(v,2) for k,v in quarters.items()})
    table+=['','## Unavailable trials','']+[f"- {t['key']}: {t['status']}" for t in out['trials'] if t['status'] not in ('SCORED','ALIAS')]
    (R.HERE/'ANATOMY14-tables.md').write_text('\n'.join(table)+'\n',encoding='utf-8')
    lines=['# EN161–EN170 anatomy','','Development nominations: '+(', '.join(out['nominated']) or 'NONE')+'. All sessions already studied.','',
    '|Family|Highest adverse-wallet candidate|Adverse continuous P|Own-base paired net|Changed parents|Actual management changes|Status|','|---|---|---:|---:|---:|---:|---|']
    for f in range(161,171):
        cs=[c for c in by.values() if c.kind=='CELL' and c.family=='EN'+str(f)];c=max(cs,key=lambda c:rs[c.id+'|NIFTY']['wallet']['adverse']['P']);r=rs[c.id+'|NIFTY'];z=out['checks'][c.id]
        lines.append(f"|EN{f}|{c.id}|{r['wallet']['adverse']['P']:.2f}|{z['paired']['sum']:.2f}|{z['paired']['changed_parents']}|{z['mechanism14']}|{z['status']}|")
    (R.HERE/'ANATOMY14.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    comp=['# Matched components and failed screens','','Risk-only success is labelled RISK, not incremental entry alpha.','',
    '|Cell|Base|Paired adverse net|Without2 best improvement days|Recent40 paired|Delayed-entry paired|Failed primary checks|Passed as|','|---|---|---:|---:|---:|---:|---|---|']
    for cid,v in out['checks'].items():
        p=v['paired'];comp.append(f"|{cid}|{by[cid].comparator}|{p['sum']:.2f}|{p['without_top2']:.2f}|{v['recent']['sum']:.2f}|{v['delay']['sum']:.2f}|{', '.join(k for k,a in v['checks'].items() if not a)}|{v.get('passed_as') or ''}|")
    (R.HERE/'COMPONENTS14.md').write_text('\n'.join(comp)+'\n',encoding='utf-8');R.atomic(R.HERE/'tails14.json',tails);R.atomic(R.HERE/'calendar14.json',calendar)
    aliases=defaultdict(list)
    for k in rs:
        if by[k.split('|')[0]].kind=='CELL':aliases[k.split('|')[1]+'|'+R.O.economic_hash(rs[k])].append(k.split('|')[0])
    R.atomic(R.HERE/'economic-aliases14.json',{k:v for k,v in aliases.items() if len(v)>1});R.atomic(R.HERE/'summary14.json',dict(nominated=out['nominated'],statuses=dict(Counter(v['status'] for v in out['checks'].values())),trials=dict(Counter(t['status'] for t in out['trials'])),ledgers=len(rs)))
    print('REPORTS PASS',flush=True)

if __name__=='__main__':main()

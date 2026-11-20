"""Descriptive reporting only, never changes strategy or chooses new parameters."""
from collections import defaultdict
import json
import recover12 as Q
R,F=Q.R,Q.F

def main():
    raw=Q.read(Q.HERE/'results12.json');ev=Q.read(Q.HERE/'evaluation12.json')
    original=Q.Records(Q.read(Q.HERE/'ledger-index12.json'));book=Q.Records(dict(original.index,**ev['corrected_index']))
    reg=F.registry();by={c.id:c for c in reg}
    tables=['# All round12 cells and controls','','Modelled development results; no execution/prospective qualification. EN144 uses the separate supported-fit view here; original fallback-inclusive results remain in results12.json.','',
        '| Policy | Index | Dates | Adverse net | Continuous P | DD | Best2 removed | Trades |','|---|---|---:|---:|---:|---:|---:|---:|']
    quarters={};components={};report=['# Round12 anatomy — EN136–EN145','','Frozen strategy grid124 cells; source/evaluation corrections and interrupted attempt documented in RECOVERY12.md.','',
        'Final nominations: '+(', '.join(ev['nominated']) or '**NONE**')+'.','',
        '| Family | Strongest historical adverse wallet cell | Net | Continuous P | DD | Failed checks |','|---|---|---:|---:|---:|---|']
    for key in book:
        r=book[key];m=r['metrics']['adverse'];w=r['wallet']['adverse'];cid,u=key.split('|')
        tables.append(f"|{cid}|{u}|{m['sessions']}|{m['net']:.2f}|{w['P']:.2f}|{w['liq_dd']:.2f}|{m['without_top2']:.2f}|{m['trades']}|")
        yearly=defaultdict(float);q=defaultdict(lambda:dict(net=0.,fees=0.,trades=0,assumed_writeoff=0.))
        for d in r['days']['adverse']:
            year=d['day'][:4];quarter=year+'-Q'+str((int(d['day'][5:7])-1)//3+1);yearly[year]+=d['net']
            for field in ('net','fees','trades','assumed_writeoff'):q[quarter][field]+=d.get(field,0)
        assert abs(sum(v['net'] for v in q.values())-m['net'])<.1
        quarters[key]=dict(years={k:round(v,2) for k,v in yearly.items()},quarters={k:{f:round(v,2) for f,v in z.items()} for k,z in q.items()})
        if cid in ev['checks'] and u=='NIFTY':components[cid]=ev['checks'][cid]
    for fam in range(136,146):
        ids=[c.id for c in reg if c.kind=='CELL' and c.family=='EN'+str(fam) and c.id+'|NIFTY' in book]
        if not ids:report.append(f'|EN{fam}|source unavailable|||||');continue
        cid=max(ids,key=lambda x:book[x+'|NIFTY']['wallet']['adverse']['P']);r=book[cid+'|NIFTY'];w=r['wallet']['adverse'];m=r['metrics']['adverse']
        failed=', '.join(k for k,v in ev['checks'][cid]['checks'].items() if not v)
        report.append(f"|EN{fam}|{cid}|{m['net']:.2f}|{w['P']:.2f}|{w['liq_dd']:.2f}|{failed}|")
    tables+=['','## Every alias/source exclusion','']+[f"- {t['key']}: {t['status']}"+(f"; {t['reason']}" if 'reason' in t else '') for t in raw['trials'] if t['status']!='SCORED']
    comp=['# Round12 component comparisons','','Includes changed/missed parents and all dates, not just filled winners. Figures are adverse independent-session differences.','',
        '| Cell | Own-base change | Own change without best2 improvement days | Changed parents | Mechanism decisions | Versus S |','|---|---:|---:|---:|---:|---:|']
    for cid,v in components.items():
        a=v['own'];comp.append(f"|{cid}|{a['sum']:.2f}|{a['without_top2']:.2f}|{a['changed_parents']}|{a['mechanism']}|{v['vs_S']['sum']:.2f}|")
    for name,lines in [('ANATOMY12.md',report),('ANATOMY12-tables.md',tables),('COMPONENTS12.md',comp)]:
        (Q.HERE/name).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    Q.atomic(Q.HERE/'quarterly12.json',quarters);Q.atomic(Q.HERE/'components12.json',components)
    Q.atomic(Q.HERE/'report-summary12.json',dict(original_ledgers=len(original),postfit_ledgers=len(ev['corrected_index']),nominees=ev['nominated'],source_statuses=dict(__import__('collections').Counter(t['status'] for t in raw['trials']))))
    print('reports reconciled',flush=True)

if __name__=='__main__':main()

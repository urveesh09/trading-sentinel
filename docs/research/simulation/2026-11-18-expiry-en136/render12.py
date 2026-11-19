"""All-cell anatomy and component ledger; no new scoring or selection."""
import gzip,json
import round12
import run12 as R,families12 as F

def main():
    out=json.loads((R.HERE/'results12.json').read_text())
    with gzip.open(R.HERE/'anatomy12.json.gz','rt',encoding='utf-8') as h:records=json.load(h)
    lines=['# Round12 — EN136–EN145 all outcomes','','Already-studied development history; not profitable execution proof. No automatic promotion.','',
        '| Policy | Index | Sessions | Adverse net | Continuous P | Liquidation DD | Without best2 | Trades |',
        '|---|---|---:|---:|---:|---:|---:|---:|']
    for k,r in sorted(out['configs'].items()):
        cid,u=k.split('|');m=r['metrics']['adverse'];w=r['wallet']['adverse']
        lines.append(f"|{cid}|{u}|{m['sessions']}|{m['net']:.2f}|{w['P']:.2f}|{w['liq_dd']:.2f}|{m['without_top2']:.2f}|{m['trades']}|")
    lines+=['','## Source unavailable / alias ledger','']
    lines += [f"- {t['key']}: {t['status']}" for t in out['trials'] if t['status']!='SCORED']
    (R.HERE/'ANATOMY12-tables.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    comp=['# Round12 matched component effects','','Adverse independent sessions; same-date comparators. Not independent experiments.','',
          '| Cell | Own paired improvement | Without best2 improvement days | Changed parents | Recent behaviour |',
          '|---|---:|---:|---:|---|']
    for cid,c in out['checks'].items():
        p=c['own'];comp.append(f"|{cid}|{p['sum']:.2f}|{p['without_top2']:.2f}|{p['changed_parents']}|{'passes recent gate' if c['checks']['recent'] else 'negative or insufficient recent support'}|")
    (R.HERE/'COMPONENTS12.md').write_text('\n'.join(comp)+'\n',encoding='utf-8')
    main=['# Round12 anatomy — developed/scored once','','Frozen nomination: '+(', '.join(out['nominated']) or '**NONE**')+'.','',
          'Use ANATOMY12-tables.md for every candidate/control and every unavailable source. COMPONENTS12.md gives matched effects.','',
          '## Strongest historical cell in each family','',
          '| Family | Cell | Adverse net | Continuous P | Drawdown | Primary failed checks |','|---|---|---:|---:|---:|---|']
    for fam in range(136,146):
        cells=[c for c in F.registry() if c.family=='EN'+str(fam) and c.kind=='CELL' and c.id+'|NIFTY' in out['configs']]
        if not cells:main.append(f'|EN{fam}|source unavailable|||||');continue
        c=max(cells,key=lambda c:out['configs'][c.id+'|NIFTY']['wallet']['adverse']['P']);r=out['configs'][c.id+'|NIFTY']
        failed=[k for k,v in out['checks'][c.id]['checks'].items() if not v]
        main.append(f"|EN{fam}|{c.id}|{r['metrics']['adverse']['net']:.2f}|{r['wallet']['adverse']['P']:.2f}|{r['wallet']['adverse']['liq_dd']:.2f}|{', '.join(failed)}|")
    main+=['','Results reuse inspected dates. Small source subsets and unsupported models cannot establish broad superiority.','No Production, normal F&O, cash allocation or E03.2/EN55 registration change.']
    (R.HERE/'ANATOMY12.md').write_text('\n'.join(main)+'\n',encoding='utf-8')
    print('reports written')
if __name__=='__main__':main()

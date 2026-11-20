"""Final human views use corrected reference wallets and supported controller dates."""
import recover12 as Q

def main():
    ev=Q.read(Q.HERE/'evaluation12-v2.json');refs=Q.read(Q.HERE/'native-reference-wallets12.json')['configs'];index=Q.read(Q.HERE/'ledger-index12.json');records=Q.Records(dict(index,**ev['corrected_index']))
    tables=['# Round12 final all-cell financial view','','Use evaluation12-v2.json for final eligibility. EN144 starts at supported fit. Four native-reference wallet columns are corrected from the archived wallet implementation; raw results12.json remains available and is invalid for those four wallet interpretations. All fills are models.','',
        '| Policy | Index | Dates | Adverse independent net | Adverse continuous P | DD | Independent net without best2 | Trades |','|---|---|---:|---:|---:|---:|---:|---:|']
    for key in records:
        r=records[key];m=r['metrics']['adverse'];w=refs[key]['adverse'] if key in refs else r['wallet']['adverse'];cid,u=key.split('|')
        tables.append(f"|{cid}|{u}|{m['sessions']}|{m['net']:.2f}|{w['P']:.2f}|{w['liq_dd']:.2f}|{m['without_top2']:.2f}|{m['trades']}|")
    raw=Q.read(Q.HERE/'results12.json');tables+=['','## Aliases and source exclusions','']+[f"- {t['key']}: {t['status']}" for t in raw['trials'] if t['status']!='SCORED']
    (Q.HERE/'ANATOMY12-tables.md').write_text('\n'.join(tables)+'\n',encoding='utf-8')
    summary=['# Round12 final anatomy','','Final nominations: **NONE**. All124 declared strategy cells implemented; no new strategy qualified.','',
        '577 original ledgers,80 supported-fit controller ledgers; original and corrected views retained. See LESSONS12.md, FINAL_AUDIT12.md, RECOVERY12.md and verification receipts.','',
        '| Family | Strongest historical wallet cell | Independent net | Continuous P | DD | Failed checks |','|---|---|---:|---:|---:|---|']
    for family in range(136,146):
        cs=[c for c in Q.F.registry() if c.kind=='CELL' and c.family=='EN'+str(family) and c.id+'|NIFTY' in records]
        if not cs:summary.append(f'|EN{family}|market source gated|||||');continue
        c=max(cs,key=lambda c:records[c.id+'|NIFTY']['wallet']['adverse']['P']);r=records[c.id+'|NIFTY'];w=r['wallet']['adverse'];m=r['metrics']['adverse'];failed=', '.join(k for k,v in ev['checks'][c.id]['checks'].items() if not v)
        summary.append(f"|EN{family}|{c.id}|{m['net']:.2f}|{w['P']:.2f}|{w['liq_dd']:.2f}|{failed}|")
    summary+=['','Highest historical money is a descriptive ranking, not a nominee. Recent-period losses, sparse mechanisms and source limitations remain. Native E03.2 adverse continuous NIFTY wallet is−4035.53, not the invalid raw+11586.18 column.','',
        'No provider call, runtime strategy, normal F&O, forward registration or Production change. No push/deployment.']
    (Q.HERE/'ANATOMY12.md').write_text('\n'.join(summary)+'\n',encoding='utf-8')
    components=['# Final round12 matched components','','Adverse independent-session differences. Controller mechanism counts use supported changed decisions from V2. Basket parent-structure changes are not new trades; see LESSONS12.','',
        '| Cell | Own paired net | Without best2 improvement days | Changed parents | Mechanism decisions | Versus S |','|---|---:|---:|---:|---:|---:|']
    for cid,row in ev['checks'].items():
        p=row['own'];mech=row.get('supported_changed_decisions',p['mechanism'])
        components.append(f"|{cid}|{p['sum']:.2f}|{p['without_top2']:.2f}|{p['changed_parents']}|{mech}|{row['vs_S']['sum']:.2f}|")
    (Q.HERE/'COMPONENTS12.md').write_text('\n'.join(components)+'\n',encoding='utf-8')
    Q.atomic(Q.HERE/'components12.json',ev['checks'])
    Q.atomic(Q.HERE/'final-report12.json',dict(nominated=ev['nominated'],evaluation='evaluation12-v2.json',native_wallet_correction='native-reference-wallets12.json',source_sha256=Q.R.source_sha(__file__)))

if __name__=='__main__':main()

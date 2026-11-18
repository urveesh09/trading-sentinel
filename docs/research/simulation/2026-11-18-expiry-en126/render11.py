"""Render every policy and paired mechanism component, without selecting another strategy."""
from collections import defaultdict,Counter
import json
import round11
import run11 as R,families11 as F

HERE=R.HERE


def money(v): return f'{v:,.2f}'


def main():
    res=json.loads((HERE/'results11.json').read_text()); A=json.loads((HERE/'anatomy11.json').read_text())
    reg=F.registry(); byid={c.id:c for c in reg}
    tables=['# Round 11 — every registered configuration','',
        'Development screen on studied dates. Ordinary/adverse/catastrophe nets are independent sessions.',
        'Wallet P is continuous with brakes and sweep; it is not the independent total. EN135 uses dates100 onward.',
        'Native controls retain their older contracts. No broker fills or qualification are established.','']
    for fam in sorted({c.family for c in reg}):
        for u in ('NIFTY','SENSEX'):
            tables.extend([f'## {fam} — {u}','','| ID | ordinary | adverse | catastrophe | trades | adverse ex-best2 | wallet P ordinary/adverse | wallet drawdown adverse | entry+1 / sell+1 adverse |',
                '|---|---:|---:|---:|---:|---:|---:|---:|---:|'])
            for c in (c for c in reg if c.family==fam):
                key=c.id+'|'+u
                if key not in A:
                    tables.append(f"| {c.id} | {res['unavailable'][key]} | | | | | | | |")
                    continue
                r=A[key]; m=r['metrics']; w=r['wallet']; sd=sum(d['net'] for d in r['sell_plus1']) if r['sell_plus1'] is not None else None
                tables.append(f"| {c.id} | {money(m['ordinary']['net'])} | {money(m['adverse']['net'])} | {money(m['catastrophe']['net'])} | {m['ordinary']['trades']} | {money(m['adverse']['without_top2'])} | {money(w['ordinary']['P'])}/{money(w['adverse']['P'])} | {money(w['adverse']['liq_dd'])} | {money(sum(d['net'] for d in r['entry_plus1']))}/{money(sd) if sd is not None else 'unavailable'} |")
            tables.append('')
    (HERE/'ANATOMY11-tables.md').write_text('\n'.join(tables)+'\n',encoding='utf-8')
    components=['# Round 11 component ledger','',
        'Each contrast retains all scheduled dates; missed/displaced trades are not dropped. Rupees:adverse independent sessions.',
        'Controls may duplicate one another. Repeated parents do not create independent evidence.','',
        '| Cell | index | comparison | paired net | without best2 improvement days | changed parents | changed days |',
        '|---|---|---|---:|---:|---:|---:|']
    parentledger={}
    for c in (c for c in reg if c.kind=='CELL'):
        for u in ('NIFTY','SENSEX'):
            key=c.id+'|'+u
            if key not in A: continue
            targets=[c.deployable]
            targets.extend(x.id for x in reg if x.id.startswith(c.id+':'))
            if c.family=='EN129':
                targets.extend(x.id for x in reg if x.family=='EN129' and x.kind=='CELL' and x.settings==dict(c.settings,calls='NONE',puts='NONE'))
            for ref in dict.fromkeys(targets):
                rk=ref+'|'+u
                if rk not in A: continue
                p=R.paired(A[key]['days']['adverse'],A[rk]['days']['adverse'])
                components.append(f"| {c.id} | {u} | {ref} | {money(p['sum'])} | {money(p['without_top2'])} | {p['changed_parents']} | {p['changed_days']} |")
            # Parent lineage against its deployable base, including displaced opportunities.
            rk=c.deployable+'|'+u
            if rk in A:
                lookup=lambda days:{(p['day'],p['m'],p['d']):p for d in days for p in d['parents']}
                a,b=lookup(A[key]['days']['adverse']),lookup(A[rk]['days']['adverse'])
                valid={d['day'] for d in A[key]['days']['adverse']}; b={k:v for k,v in b.items() if k[0] in valid}
                rows=[]
                for k in sorted(a.keys()|b.keys()):
                    ca,cb=a.get(k),b.get(k); delta=round((ca['net'] if ca else 0.)-(cb['net'] if cb else 0.),2)
                    if delta or ca is None or cb is None or ca['events']!=cb['events']:
                        rows.append(dict(day=k[0],minute=k[1],direction=k[2],status='matched' if ca and cb else 'candidate_only' if ca else 'reference_only',
                            candidate_net=ca['net'] if ca else None,reference_net=cb['net'] if cb else None,delta=delta,
                            candidate_fees=ca['fees'] if ca else 0.,reference_fees=cb['fees'] if cb else 0.,
                            candidate_exits=ca['exits'] if ca else [],reference_exits=cb['exits'] if cb else []))
                parentledger[key]=rows
    (HERE/'COMPONENTS11.md').write_text('\n'.join(components)+'\n',encoding='utf-8')
    R.write('components11.json',parentledger)
    text=['# Round 11 anatomy — EN126–EN135','',
        '**Development evidence only. Every historical date was previously studied.**',
        f"Frozen source:{res['head']}. Scored configurations:{len(A)}; unique semantic calculations:{res['unique_calculations']}.",
        f"Nomination under frozen criteria:{', '.join(res['nominated']) or 'NONE'}. Nothing deployed.",'',
        'Every cell/control/source gate is in ANATOMY11-tables.md. Matched contrasts and interactions are in COMPONENTS11.md; parent-level gains/losses/displacement are in components11.json.','',
        '| Family | strongest NIFTY cell, selected descriptively after score | adverse net | continuous adverse P | adverse ex-best2 | verdict |',
        '|---|---|---:|---:|---:|---|']
    for fam in ('EN'+str(f) for f in range(126,136)):
        cells=[(A[c.id+'|NIFTY']['metrics']['adverse']['net'],c) for c in reg if c.kind=='CELL' and c.family==fam and c.id+'|NIFTY' in A]
        if not cells:
            text.append(f'| {fam} | SOURCE_GATED | | | | Needs20 synchronized packet expiries |'); continue
        _,c=max(cells,key=lambda p:(p[0],p[1].id)); a=A[c.id+'|NIFTY']; ck=res['candidates'][c.id]
        failed=','.join(k for k,v in ck['checks'].items() if not v)
        text.append(f"| {fam} | {c.id} | {money(a['metrics']['adverse']['net'])} | {money(a['wallet']['adverse']['P'])} | {money(a['metrics']['adverse']['without_top2'])} | {'NOMINATION-ELIGIBLE' if ck['passed'] else failed} |")
    text+=['','The strongest-cell table is a post-score description, not an out-of-sample ranking. A positive total can fail because of changed-decision support, concentration, recent losses, transport, delayed entries, wallet halt or a stronger fixed comparator.',
        '','## Reference books','','| Book/index | adverse independent | adverse continuous P | halt |']
    for c in (c for c in reg if c.kind=='REFERENCE'):
        for u in ('NIFTY','SENSEX'):
            k=c.id+'|'+u
            if k in A:
                a=A[k]; text.append(f"| {k} | {money(a['metrics']['adverse']['net'])} | {money(a['wallet']['adverse']['P'])} | {a['wallet']['adverse']['first_halt']} |")
    text+=['','## Evidence and limits','',
        'All execution prices are modelled from observed bars using the inherited fill/fee/capacity assumptions. Completed-minute fills are not broker cash. Native lot sizes are present-policy normalization, not historical lot sizes.',
        'Corrected sell+1 waits for the actual fill bar, preserving inventory/cash/cooldown; its result is distinct from the archived flawed price-shift stress.',
        'EN131 has a functioning packet admission model and synthetic tests, but lacks the twenty-session evidence floor. No minute-bar substitute or new download was used.',
        'Source dependencies are explicit. SENSEX OI policies are unavailable. EN135 begins at100, uses only completed earlier labels, and acts through real flat/pending/open engine state.',
        'A nomination is a proposal for prospective observation, not permission to deploy or use real capital. No statistical significance claim is made. E03.2/EN55 and their registrations remain unchanged.',
        '','Verification:verification11.json; frozen inputs:freeze11.json; implementation contract:IMPL11.md. Financial results are not proof of future return.']
    (HERE/'ANATOMY11.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print('Rendered anatomy, every-cell tables and component ledger',flush=True)


if __name__=='__main__': main()

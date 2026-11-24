"""Components, years and retrospective opportunity access (not new strategy financial scoring)."""
import run28 as Q
import families28 as F
import report27 as R
def main():
    ix=Q.read(Q.HERE/'ledger-index28.json');rows=Q.read(Q.HERE/'results28.json')['rows']
    years=['# Round28 yearly net','','| Configuration / cohort | 2023 | 2024 | 2025 | 2026 |','|---|---:|---:|---:|---:|']
    for k,z in sorted(rows.items()):
        a=z['stats']['by_year'];years.append('| '+k.replace('|',' / ')+' | '+' | '.join(f'{a.get(y,0):.2f}' for y in ['2023','2024','2025','2026'])+' |')
    (Q.HERE/'YEAR28.md').write_text('\n'.join(years)+'\n',encoding='utf-8')
    comps=['# Round28 component/control ledger','','| Candidate | Control | NIFTY adverse difference | Ordinary difference |','|---|---|---:|---:|']
    for c in Q.REG.values():
        if c.kind!='CONTROL':continue
        original=':'.join(c.id.split(':')[:2]);a=rows[original+'|MINUTE|NIFTY|LEGACY']['stats'];b=rows[c.id+'|MINUTE|NIFTY|LEGACY']['stats']
        comps.append(f"| {original} | {c.control} | {a['net']-b['net']:.2f} | {a['ordinary']-b['ordinary']:.2f} |")
    (Q.HERE/'COMPONENTS28.md').write_text('\n'.join(comps)+'\n',encoding='utf-8')
    books=Q.load();counts=dict(canonical_strict_events=0,strict_events_absent_from_replacement_h2=0,strict_events_while_early_position_held=0,parent_events_while_trend_held=0,trend_events_while_parent_held=0)
    union=next(c for c in Q.REG.values() if c.family==295 and c.x==dict(h=2,reserve='UNTIL1430'))
    port=next(c for c in Q.REG.values() if c.family==292 and not c.control and c.x==dict(trend_quota=2500,slot_policy='OWNED_TWO_EACH'))
    def rec(c):return Q.read(Q.CACHE/ix[c.id+'|MINUTE|NIFTY|LEGACY']['file'])['days']['adverse']
    U={d['day']:d for d in rec(union)};P={d['day']:d for d in rec(port)}
    early=Q.V.Q27.REG['EN281:0004']
    for t in books['NIFTY']:
        strict=Q.planmap(t,Q.REG['REF28:L']);replaced=Q.V.ORIGINAL_PLANMAP(t,early)
        counts['canonical_strict_events']+=len(strict);counts['strict_events_absent_from_replacement_h2']+=len(set(strict)-set(replaced))
        for i in strict:
            for g in U[t.day]['groups']:
                p=g['positions'][0]
                if p.get('meta14',{}).get('role28')=='EARLY' and p['entry_i']<=i<(g['closed_i'] if g['closed_i'] is not None else t.n):
                    counts['strict_events_while_early_position_held']+=1;break
        for i,p in Q.planmap(t,port).items():
            role=p.get('stream22','P')
            for g in P[t.day]['groups']:
                a=g['positions'][0]
                if g.get('stream22','P')!=role and a['entry_i']<=i<(g['closed_i'] if g['closed_i'] is not None else t.n):
                    counts['parent_events_while_trend_held' if role=='P' else 'trend_events_while_parent_held']+=1;break
    Q.atomic(Q.HERE/'opportunity-access28.json',dict(status='PASS',counts=counts,scope='Retrospective signal/held-window counts, not causal missed-profit estimates. Pending orders, affordability and later gates can also block an event.'))
    (Q.HERE/'OPPORTUNITY28.md').write_text('# Opportunity access and detector memory\n\n'+ '\n'.join('- '+k+': '+str(v) for k,v in counts.items())+'\n\nCounts do not value missed opportunities. A raw signal is not necessarily affordable or fillable.\nThe inherited engine has one active campaign globally; OWNED_TWO_EACH changes daily slots,\nnot concurrency. A concurrent multi-book engine needs a separate shared-risk lifecycle study.\n',encoding='utf-8')
    print(counts)
if __name__=='__main__':main()

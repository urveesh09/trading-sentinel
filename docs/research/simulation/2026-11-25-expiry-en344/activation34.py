"""Pre-money activation/aliases from count-only order shapes,never returns."""
import run34 as Q
import report34 as P

phase=Q.R.read(Q.HERE/'phase0-34.json');assert phase['status']=='PASS'
out=[];aliases={}
for c in Q.REG.values():
    rows=phase['rows'][c.id]
    signature=tuple((k,v['shape_hash']) for k,v in sorted(rows.items()))
    aliases.setdefault(signature,[]).append(c.id)
    if c.kind!='CELL':continue
    ref=P.comparator(c);base=phase['rows'].get(ref,{})
    for cohort,z in rows.items():
        b=base.get(cohort)
        out.append(dict(config=c.id,family=c.family,context=c.context,cohort=cohort,
            comparator=ref,counts=z,status='NO_FUNDED_CAMPAIGN' if not z.get('campaigns') else
                'NO_CHANGED_ORDERS' if b and z['shape_hash']==b['shape_hash'] else 'CHANGED_ORDERS',
            selector_active=c.family==357 and z.get('aux_competing_clocks',0)>0))
Q.R.atomic(Q.HERE/'activation34.json',dict(status='PASS',financial_results_inspected=False,rows=out,
    shape_alias_groups=[v for v in aliases.values() if len(v)>1],
    scope='Adverse full-budget order shapes/counts only;not full-state identity or outcome evidence'))
lines=['# Pre-money activation34','','Order shapes are not profit. No change under this one arm is not proof a rule can never act.','',
    '| Cell/context/cohort | Plans | Campaigns | Arms | Reloads | Competing auxiliary clocks | Compared order shape |',
    '|---|---:|---:|---:|---:|---:|---|']
for r in out:
    z=r['counts'];lines.append('| '+r['config']+'/'+r['cohort']+' | '+' | '.join(str(z.get(n,0)) for n in
        ('plans','campaigns','win_arms34','reload_campaigns34','aux_competing_clocks'))+' | '+r['status']+' |')
(Q.HERE/'PHASE0-34.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
print('ACTIVATION34 PASS',len(out),'primary context/cohort rows')

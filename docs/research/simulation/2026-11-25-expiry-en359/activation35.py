"""Count-only action/alias record;never reads return summaries."""
from collections import Counter
import run35 as Q

phase=Q.R.read(Q.HERE/'phase0-35.json');assert phase['status']=='PASS';rows=[];aliases={}
for c in Q.REG.values():
    if c.kind=='REFERENCE':continue
    data=phase['rows'][c.id];sig=tuple((k,v['shape_hash']) for k,v in sorted(data.items()));aliases.setdefault(sig,[]).append(c.id)
    for cohort,z in data.items():rows.append(dict(config=c.id,kind=c.kind,family=c.family,cohort=cohort,counts=z,
        status='ACTIVE' if z.get('campaigns') else 'NO_FUNDED_CAMPAIGN'))
Q.R.atomic(Q.HERE/'activation35.json',dict(status='PASS',rows=rows,aliases=[v for v in aliases.values() if len(v)>1],
    performance_summaries_inspected=False,scope='Adverse full-budget action counts/shapes;clock default identities are expected,not failed hypotheses'))
lines=['# Before-money activation35','','CLOCK primary default1sec is an identity by design;its phase contrasts test implementation robustness.','',
    '| Cell/cohort | Plans | Campaigns | Orders | Native reviews | Fast reviews | Status |',
    '|---|---:|---:|---:|---:|---:|---|']
for r in rows:
    z=r['counts'];lines.append('| '+r['config']+'/'+r['cohort']+' | '+' | '.join(str(z.get(k,0)) for k in
        ('plans','campaigns','orders','TRACE:NATIVE_REVIEW35','TRACE:FAST_REVIEW35'))+' | '+r['status']+' |')
(Q.HERE/'PHASE0-35.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
print('ACTIVATION35 PASS',len(rows),'rows',dict(Counter(r['status'] for r in rows)))

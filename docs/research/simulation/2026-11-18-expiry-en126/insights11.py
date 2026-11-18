"""Post-score descriptive contrasts only; no policy changes or additional scoring."""
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent


def main():
    r=json.loads((HERE/'results11.json').read_text()); comp=json.loads((HERE/'components11.json').read_text())
    labels=json.loads((HERE/'labels11.json').read_text()); reg={c['id']:c for c in r['registry']}
    out=dict(scope='Post-score description, already-studied data; no new strategy score',families={})
    for fam in ('EN'+str(n) for n in range(126,136)):
        cs=[(k,v) for k,v in r['configs'].items() if k.endswith('|NIFTY') and reg[k.split('|')[0]]['kind']=='CELL' and reg[k.split('|')[0]]['family']==fam]
        if not cs:
            out['families'][fam]=dict(status='SOURCE_GATED'); continue
        k,v=max(cs,key=lambda z:(z[1]['metrics']['adverse']['net'],z[0])); cid=k.split('|')[0]
        out['families'][fam]=dict(strongest_descriptive=k,settings=reg[cid]['settings'],adverse=v['metrics']['adverse'],wallet=v['wallet']['adverse'],
            nomination_checks=r['candidates'][cid],profitable_cells=sum(x['metrics']['adverse']['net']>0 for _,x in cs),cells=len(cs),
            distinct_ledgers=len({x['hash'] for _,x in cs}))
    out['reentry_actual_extras']=[p for p in comp['EN133:0006|NIFTY'] if p['status']=='candidate_only']
    out['reentry_extra_net']=round(sum(p['candidate_net'] for p in out['reentry_actual_extras']),2)
    out['bank_all12_net']=r['configs']['EN126:0002|NIFTY']['metrics']['adverse']['net']
    out['EN133_vs_bank_all12']=round(r['configs']['EN133:0006|NIFTY']['metrics']['adverse']['net']-out['bank_all12_net'],2)
    out['EN132_before_fees']=round(r['configs']['EN132:0006|NIFTY']['metrics']['adverse']['net']+r['configs']['EN132:0006|NIFTY']['metrics']['adverse']['fees'],2)
    out['controller_support']={}
    for a in ('B0','NEAR_B0','NEAR_B2'):
        rows=[x for x in labels if x['action']==a]
        out['controller_support'][a]=dict(last60=[dict(cut=k,funded_dates=len({x['date'] for x in rows if x['funded'] and k-60<=x['date']<k})) for k in (100,120,140,160,180)],
            funded_years_after100={y:len({x['date'] for x in rows if x['funded'] and x['date']>=100 and x['day'].startswith(y)}) for y in ('2024','2025','2026')})
    (HERE/'insights11.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
    print(json.dumps(dict(status='DESCRIPTIVE',reentry_net=out['reentry_extra_net'],premium_expansion_before_fees=out['EN132_before_fees'])))


if __name__=='__main__': main()

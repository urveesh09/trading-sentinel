"""Post-score descriptive attribution;never changes frozen screens or trading policies."""
from collections import defaultdict,Counter
from functools import lru_cache
import json
import run24 as Q
import families24 as F

def campaigns(d):
    out={}
    for g in d['groups']:
        p=g['positions'][0];key=(d['und'],d['day'],p['decision_i'],g['d'],p['j'])
        events=[e for e in d['bank']['events'] if e['gid']==g['id']]
        net=sum((-e['premium']-e['fees']) if e['side']=='BUY' else e['premium']-e['fees'] for e in events)/100
        assert key not in out;out[key]=round(net,2)
    assert abs(sum(out.values())-d['net'])<.011,(d['und'],d['day'])
    return out

def main():
    assert Q.read(Q.HERE/'verification24.json')['status']=='PASS'
    summ=Q.read(Q.HERE/'summary24.json');res=Q.read(Q.HERE/'results24.json');idx=Q.read(Q.HERE/'ledger-index24.json')
    reg={c.id:c for c in F.registry()}
    @lru_cache(maxsize=8)
    def read(key):return Q.read(Q.CACHE/idx[key]['file'])
    tables=['# COMPONENTS24: matched-book attribution','',
       'Descriptive attribution after scoring;no rule selection or screen is changed. Old history is exposed.',
       'Each displayed maximum is the family\'s in-sample maximum paired net,not a nomination.','',
       '|Family / cohort|Cells scored|Paired net range vs frozen comparator|Largest cell|2026 absolute / incremental|Continuous net / DD|','|---|---:|---:|---|---:|---:|']
    chosen=[];detail={}
    for cohort in ['MINUTE|NIFTY|LEGACY','MINUTE|SENSEX|LEGACY','SECOND_COMBINED|BOTH|LEGACY']:
        for f in F.AXES:
            keys=[c.id+'|'+cohort for c in reg.values() if c.kind=='CELL' and c.family==f and c.id+'|'+cohort in res['checks']]
            if not keys:continue
            keys.sort(key=lambda k:(-res['checks'][k]['paired']['sum'],k));key=keys[0];chosen.append(key)
            ds=[res['checks'][k]['paired']['sum'] for k in keys];s=summ[key];inc=res['checks'][key]['paired']['year2026']
            tables.append(f"|EN{f} / {cohort.replace(chr(124),' / ')}|{len(keys)}|{min(ds):,.2f} to {max(ds):,.2f}|{key.split('|')[0]}|{s['years'].get('2026',0):,.2f} / {inc:,.2f}|{s['continuous_net']:,.2f} / {s['drawdown']:,.2f}|")
    tables+=['','## Added,removed and matched campaigns','',
       'Matching uses index,date,initial decision row,side and strike. Matched differences include exits,',
       'sizing,additions and fill effects. A changed decision/strike is a replacement,not an exit improvement.',
       'Unresolved inventory contributes its conservative cash loss,not a fictitious sale.','',
       '|Descriptive cell|Matched campaigns:delta|New campaigns:net|Removed campaigns:old net|Paired total|','|---|---:|---:|---:|---:|']
    for key in chosen:
        bk=res['checks'][key]['comparator'];a=read(key);b=read(bk);aa={};bb={}
        for d in a['days']['adverse']:aa.update(campaigns(d))
        for d in b['days']['adverse']:bb.update(campaigns(d))
        both=set(aa)&set(bb);new=set(aa)-set(bb);removed=set(bb)-set(aa)
        match=round(sum(aa[k]-bb[k] for k in both),2);added=round(sum(aa[k] for k in new),2);lost=round(sum(bb[k] for k in removed),2)
        total=round(match+added-lost,2);assert abs(total-res['checks'][key]['paired']['sum'])<.02
        detail[key]=dict(comparator=bk,matched=len(both),matched_delta=match,added=len(new),added_net=added,removed=len(removed),removed_old_net=lost,total=total)
        tables.append(f'|{key.replace(chr(124), chr(92)+chr(124))}|{len(both)} : {match:,.2f}|{len(new)} : {added:,.2f}|{len(removed)} : {lost:,.2f}|{total:,.2f}|')
    reasons=defaultdict(Counter)
    for key,row in res['checks'].items():
        if '|MINUTE|NIFTY|LEGACY' not in key:continue
        f=reg[key.split('|')[0]].family
        for flag,passed in row['checks'].items():
            if not passed:reasons[f][flag]+=1
    tables+=['','## Why the frozen checks did not pass','']
    for f,counts in sorted(reasons.items()):tables.append(f'- EN{f}: '+', '.join(f'{name} ({n} cells)' for name,n in counts.most_common()))
    tables+=['','## Inert/alias controls and interpretation','',
       'NO_HOLD in EN249 is structurally redundant while maximum pullback is below100%. The frozen',
       'report retains its conservative strict-control comparison,which cannot distinguish identical',
       'ledgers;do not call failure against that alias a financial rejection. No native cell can qualify',
       'anyway at three sessions. EN260 all-off is a reference-parity check,not an improvement candidate.',
       'Single-seed random controls and the exposed grid provide descriptive screens,not significance.',
       'See ACTIVATION24.md for funded-path aliases and DEPTH_REPORT24.md for the separate quote arm.']
    (Q.HERE/'COMPONENTS24.md').write_text('\n'.join(tables)+'\n',encoding='utf-8')
    Q.atomic(Q.HERE/'component-attribution24.json',dict(status='PASS',scope='DESCRIPTIVE_ONLY',pairs=detail,screen_failures={str(f):dict(v) for f,v in reasons.items()}))
    print('Component attribution reconciled',len(detail),'pairs',flush=True)

if __name__=='__main__':main()

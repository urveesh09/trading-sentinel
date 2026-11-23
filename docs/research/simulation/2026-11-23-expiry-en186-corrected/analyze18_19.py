"""Descriptive post-score attribution; cannot select or alter policies."""
from collections import Counter,defaultdict
import sys
import run18 as Q
import audit18 as A
sys.path.insert(0,str(Q.HERE.parent/'2026-11-23-expiry-en196-capacity'))
import run19 as X

def component(a):
    cash=defaultdict(int);parts=Counter();actions=Counter();reasons=Counter();risk=[];maximum=0
    for d in a['days']['adverse']:
        undlot=65 if d['und']=='NIFTY' else 20
        risk.append(d['bank']['max_committed']/100);maximum=max(maximum,d['bank']['max_committed'])
        for e in d['trace']:actions[e['event']]+=1
        for g in d['groups']:
            for p in g['positions']:
                kind='WING' if g['force_lease'] else 'REPLACEMENT' if p['origin']=='REPLACEMENT17' else 'ADD' if p['part'] else 'CORE'
                value=round(p['net']*100)-round(p['entry']*p['open']*undlot*100)
                cash[kind]+=value;parts[kind]+=1
                for e in p['events']:
                    if e['side']=='SELL':reasons[e['reason']]+=1
        assert sum(round(p['net']*100)-round(p['entry']*p['open']*undlot*100) for g in d['groups'] for p in g['positions'])==round(d['net']*100)
    assert sum(cash.values())==round(a['metrics']['adverse']['net']*100)
    active=[v for v in risk if v]
    return dict(component_net={k:v/100 for k,v in cash.items()},tranches=dict(parts),trace=dict(actions),exit_children=dict(reasons),
        max_day_commitment=maximum/100,mean_active_day_commitment=round(sum(active)/len(active),2) if active else None)

def describe(key,a,z,records):
    b=records[z['comparator']];m=a['metrics']['adverse'];w=a['wallet']['adverse']
    pair=A.independent_pair(a['days']['adverse'],b['days']['adverse'])
    years=defaultdict(int)
    for d,diff in zip(a['days']['adverse'],pair['diffs']):years[d['day'][:4]]+=diff
    changed=[dict(day=d['day'],increment=v/100) for d,v in zip(a['days']['adverse'],pair['diffs']) if v]
    return dict(key=key,metrics=m,wallet={sc:{k:v for k,v in v.items() if k!='days'} for sc,v in a['wallet'].items()},
        paired=pair,paired_by_year={k:v/100 for k,v in years.items()},changed_days=changed,
        failed=[k for k,v in z['checks'].items() if not v],components=component(a),
        parent=dict(key=z['comparator'],metrics=b['metrics']['adverse'],wallet={k:v for k,v in b['wallet']['adverse'].items() if k!='days'}))

def main():
    Q.verify_freeze();X.verify_freeze();r=Q.Records(Q.read(Q.HERE/'ledger-index18.json'));out=Q.read(Q.HERE/'results18.json');picked={}
    for f in range(186,201):
        for u in ('NIFTY','SENSEX'):
            keys=[k for k in out['checks'] if k.startswith(f'EN{f}:') and k.endswith('|'+u)]
            key=max(keys,key=lambda k:r[k]['wallet']['adverse']['P']);picked[key]=describe(key,r[key],out['checks'][key],r)
    extra=X.Records(X.read(X.HERE/'ledger-index19.json'));eo=X.read(X.HERE/'results19.json');rows={};lines=['# EN196 larger-add-cap anatomy','','All eight variations were frozen before primary financial review. All history exposed; no nominee. Every cash ledger independently checked and every full record rerun.','',
        '|Cell/index|Adverse wallet net|Marked DD|Gain vs no add|Gain vs small cap|Changed states|Failed checks|',
        '|---|---:|---:|---:|---:|---:|---|']
    for c in X.registry():
        if c.kind!='CELL':continue
        for u in ('NIFTY','SENSEX','SENSEX_TRANSPORT'):
            key=c.id+'|'+u;a=extra[key];z=eo['checks'][key];d=describe(key,a,z,extra)
            d['controls']={}
            for control in ('NO_ADD','FIXED_ADD','SMALL_CAP'):
                b=extra[c.id+':'+control+'|'+u]
                d['controls'][control]=dict(pair=A.independent_pair(a['days']['adverse'],b['days']['adverse']),wallet_gain=round(a['wallet']['adverse']['P']-b['wallet']['adverse']['P'],2),dd_change=round(a['wallet']['adverse']['liq_dd']-b['wallet']['adverse']['liq_dd'],2))
            rows[key]=d
            lines.append('|'+key.replace('|','\\|')+f"|{d['wallet']['adverse']['P']:.2f}|{d['wallet']['adverse']['liq_dd']:.2f}|{z['paired']['sum']:.2f}|{z['small_cap_pair']['sum']:.2f}|{z['paired']['management_states']}|{', '.join(d['failed'])}|")
    # Inspect the apparently inconsistent split flag. LEASE safety disables
    # its native split target; prove it is dormant on every affected control.
    checked=flagged=0
    for registry,records in ((Q.F.registry(),r),(X.registry(),extra)):
        for c in registry:
            if c.control not in ('NO_ADD','UPFRONT'):continue
            for u in ('NIFTY','SENSEX','SENSEX_TRANSPORT'):
                for d in records[c.id+'|'+u]['days']['adverse']:
                    for g in d['groups']:
                        checked+=1
                        if not g['r']['split']:continue
                        flagged+=1;assert d['und']=='NIFTY' and g['settings']['parent']=='LEASE'
                        p=next(p for p in g['positions'] if p['pid']==g['anchor_pid'])
                        assert p['meta14'].get('sleeve15')=='LATE' and not p.get('runner',False)
                        assert all(e.get('reason') not in ('TARGET_BASE','PUT_RUNNER','PARTIAL_TARGET') for p in g['positions'] for e in p['events'])
    Q.atomic(Q.HERE/'attribution18_19.json',dict(selection='Highest adverse wallet per family/index,postscore descriptive only',primary=picked,extra=rows,
        dormant_split_flag=dict(groups_checked=checked,flagged=flagged,interpretation='LEASE late safety uses target=1e9;lease returns all open lots;not native split. Nonsplit flag claim corrected,actual execution unaffected'),source_sha=Q.source_sha(__file__)))
    (X.HERE/'ANATOMY19.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    Q.atomic(X.HERE/'summary19.json',rows)
    print('ATTRIBUTION PASS',len(picked),len(rows),checked,flagged)

if __name__=='__main__':main()

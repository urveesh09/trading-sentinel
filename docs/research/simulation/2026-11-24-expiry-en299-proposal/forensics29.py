"""Read-only 2026 archive attribution. No new strategy or counterfactual financial score."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
R28=HERE.parent/'2026-11-24-expiry-en294'
sys.dont_write_bytecode=True;sys.path.insert(0,str(R28))
import run28 as Q

def record(folder,cid,cohort='NIFTY',controller='LEGACY'):
    num=28 if folder==Q.HERE else 27
    key=f'{cid}|MINUTE|{cohort}|{controller}';e=Q.read(folder/f'ledger-index{num}.json')[key]
    p=folder/f'_local/score{num}'/e['file'];assert Q.sha(p)==e['sha256'];return Q.read(p)

def summary(r):
    out={}
    for sc,ds in r['days'].items():
        selected=[d for d in ds if d['day'][:4]=='2026'];wins=sum(max(0,d['net']) for d in selected);losses=sum(min(0,d['net']) for d in selected)
        rows=[];campaign_nets=[]
        for d in selected:
            if not d['groups']:continue
            b=d['bank'];cash=b['opening']
            for e in b['events']:
                cash+=(1 if e['side']=='SELL' else -1)*e['premium']-e['fees'];assert cash==e['cash']
            assert cash==b['cash']
            groups={}
            for e in b['events']:groups[e['gid']]=groups.get(e['gid'],0)+(1 if e['side']=='SELL' else -1)*e['premium']-e['fees']
            assert round(sum(groups.values())/100,2)==round(d['net'],2)
            campaign_nets.extend(v/100 for v in groups.values())
            rows.append(dict(day=d['day'],net=d['net'],max_committed=b['max_committed']/100,
                fees=sum(e['fees'] for e in b['events'])/100,
                buys=[{k:e[k] for k in ('i','decision_i','lots','price','premium','fees','gid','j')} for e in b['events'] if e['side']=='BUY'],
                sells=[{k:e.get(k) for k in ('i','decision_i','lots','price','premium','fees','gid','reason')} for e in b['events'] if e['side']=='SELL']))
        out[sc]=dict(sessions=len(selected),active_dates=len(rows),campaigns=len(campaign_nets),winning_campaigns=sum(v>0 for v in campaign_nets),losing_campaigns=sum(v<0 for v in campaign_nets),positive_campaign_total=round(sum(max(0,v) for v in campaign_nets),2),negative_campaign_total=round(sum(min(0,v) for v in campaign_nets),2),winning_days=sum(d['net']>0 for d in selected),losing_days=sum(d['net']<0 for d in selected),
            net=round(wins+losses,2),positive_day_total=round(wins,2),negative_day_total=round(losses,2),
            loss_deletion_note='Hindsight removal of losing days only, same winners/prices/quantities; not an implementable policy or upper bound on changed entries/exits.',rows=rows)
    for sc,w in r['wallet'].items():
        ds=[d for d in w['days'] if d['day'][:4]=='2026']
        out[sc]['continuous_2026_net']=round(sum(d['result']['net'] for d in ds),2)
        out[sc]['continuous_2026_zero_budget_sessions']=sum(d['budget']==0 for d in ds)
        out[sc]['all_year_first_halt']=w['first_halt'];out[sc]['all_year_net']=w['P'];out[sc]['all_year_dd']=w['liq_dd']
    return out

def main():
    Q.verify_freeze();Q.Q.verify_freeze()
    c=Q.read(Q.HERE/'completion27-28.json')
    for rel,h in c['artifacts'].items():assert Q.sha(Q.HERE.parent/rel)==h,rel
    studies={
        'L':summary(record(Q.HERE,'REF28:L')),
        'COST':summary(record(Q.HERE,'REF28:COST')),
        'ADD_HALF_R':summary(record(Q.HERE,'EN298:0005')),
        'CAP5000_PROTECTED':summary(record(Q.Q.HERE,'EN293:0003',controller='PROTECTED')),
        'CAP10000_LEGACY':summary(record(Q.Q.HERE,'EN293:0005')),
        'CAP10000_PROTECTED':summary(record(Q.Q.HERE,'EN293:0005',controller='PROTECTED')),
    }
    assert studies['L']['adverse']['net']==4351.91
    assert studies['L']['adverse']['negative_day_total']==-805.17
    assert studies['L']['ordinary']['net']==1994.49
    assert studies['ADD_HALF_R']['ordinary']['continuous_2026_net']==-1543.18
    out=dict(status='PASS',scope='Read-only archive re-summation; no financial strategy run',source_head=Q.git('rev-parse','HEAD').strip(),studies=studies)
    (HERE/'forensics29.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n')
    old=record(Q.HERE,'REF28:L');days={d['day']:d for d in old['days']['adverse']};rows=[]
    for t in Q.load()['NIFTY']:
        day=str(t.day)
        if not day.startswith('2026'):continue
        d=days[day];skips={}
        seen=set()
        for e in d['diag20']+d['diag21']+d['diag22']:
            if e.get('kind')=='ENTRY_SKIP':
                key=json.dumps(e,sort_keys=True)
                if key in seen:continue
                seen.add(key);k=e['reason'];skips[k]=skips.get(k,0)+1
        rows.append(dict(day=day,raw_plans=len(Q.planmap(t,Q.REG['REF28:L'])),
            buy_intents=sum(e['event']=='BUY_INTENT' for e in d['trace']),
            buy_rejections=sum(e['event']=='BUY_REJECT' for e in d['trace']),
            campaigns=len(d['groups']),entry_skip_reasons=skips))
    assert len(rows)==43 and sum(r['raw_plans'] for r in rows)==17
    (HERE/'funnel29.json').write_text(json.dumps(dict(scope='Read-only regenerated raw signal counts plus archived adverse trace, no new P&L',rows=rows),indent=2)+'\n',encoding='utf-8',newline='\n')
    for name,s in studies.items():print(name,{k:v for k,v in s['adverse'].items() if k!='rows'})
if __name__=='__main__':main()

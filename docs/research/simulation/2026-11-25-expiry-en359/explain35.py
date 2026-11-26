"""Post-score explanatory tables only;never selects or scores a new strategy."""
from collections import Counter
import run35 as Q
import report35 as REPORT


def write(name,lines):
    (Q.HERE/name).write_text('\n'.join(lines).rstrip()+'\n',encoding='utf-8',newline='\n')


def forecasts():
    rows=Q.R.read(Q.HERE/'forecast-diagnostic35.json')['rows']
    lines=['# Forecast labels, not executable trades','','Fixed EC2 source episodes and contracts. Predictions use past data; future bid endpoints are labels only. Cost-positive share is a one-lot endpoint mark, not a fill rate or portfolio win rate. Intervals are descriptive on exposed dates.','',
        '| Specification/lane/cohort | Cues/known/unknown/dates | Mean predicted/actual bid move | RMSE forecast/zero | Calibration slope | Cost-positive endpoint share | Date MSE-difference interval |',
        '|---|---|---:|---:|---:|---:|---|']
    for r in rows:
        lines.append(f"| {r['id']}/{r['lane']}/{r['cohort']} W{r['W']} {r['decay']} H{r['H']} | {r['source_cues']}/{r['known']}/{r['unknown']}/{r['dates']} | {r['mean_forecast']}/{r['mean_actual']} | {r['rmse_forecast']}/{r['rmse_zero']} | {r['calibration_slope']} | {r['positive_cost_mark_share']} | {r['date_bootstrap_mse_difference']} |")
    write('FORECAST35.md',lines)


def bridge():
    ix=Q.R.read(Q.HERE/'bridge-index35.json');rows=[]
    lines=['# Same-input resolution bridge','','The same supplied native archives are aggregated to minute bars or replayed at their native resolution. Each date starts independently: this is not one continuous wallet. NIFTY core has two request-complete windows; NIFTY_PARTIAL and SENSEX remain partial. Selected contracts/admissions can change with resolution; do not attribute the whole difference to fill price.','',
        '| Specification/source/execution/cohort/model/date | Net | Fees | Gross including unresolved debit | Campaigns | Contracts and initial/add lots | Unresolved |',
        '|---|---:|---:|---:|---:|---|---:|']
    for item in ix.values():
        spec=item['specification'];path=Q.HERE/'_local/bridge35'/item['file'];assert Q.R.sha(path)==item['sha256']
        for u,ds in Q.R.read(path).items():
            for rec in ds:
                d=rec['result'];gs=REPORT.groups(d);fees=round(sum(g['fees'] for g in gs.values()),2)
                contracts=[dict(role=g.get('role34','P'),symbol=p['symbol'],lots=p['lots'],part=p['part']) for g in d['groups'] for p in g['positions']]
                r=dict(specification=spec,cohort=u,model=rec['model'],date=d['day'],net=d['net'],fees=fees,gross=round(d['net']+fees,2),
                    campaigns=len(gs),contracts=contracts,unresolved=d['unresolved'],origin=rec['origin'])
                rows.append(r);label='/'.join((spec['id'],spec['base'],spec['execution'],u,rec['model'],d['day']))
                lines.append(f"| {label} | {r['net']} | {fees} | {r['gross']} | {len(gs)} | {contracts} | {d['unresolved']} |")
    Q.R.atomic(Q.HERE/'bridge-summary35.json',dict(rows=rows));write('BRIDGE35.md',lines)


def phase_clocks():
    ix=Q.R.read(Q.HERE/'stress-index35.json');rows=[]
    lines=['# Coherent inner research clocks','','EN365 is a mechanics experiment, not a new signal. Each row is a full continuous wallet with the named controller; independently reset totals are kept separately. A clock repair may lower profit by restoring a previously missed exit. No admitted trades means that row cannot prove management works. Default one-second financial identity is tested separately.','',
        '| Subject/clock/cohort/period/phase/controller/model | Independent net | Continuous net | DD | Funded dates | Native/fast inner review count |',
        '|---|---:|---:|---:|---:|---|']
    for key,item in ix.items():
        cid,lane,u,mode,value=key.split('|');c=Q.REG[cid]
        if c.family!=365 or mode!='poll':continue
        p=Q.HERE/'_local/stress35'/item['file'];assert Q.R.sha(p)==item['sha256'];payload=Q.R.read(p)
        assert payload['kind']=='FULL_WALLETS'
        for ctl,z in payload['result'].items():
            for sc,ds in z['days'].items():
                counts=Counter(e['event'] for d in ds for e in d['trace'] if e['event'] in ('NATIVE_REVIEW35','FAST_REVIEW35','NATIVE_ABS_REVIEW35','FAST_ABS_REVIEW35'))
                summary=REPORT.EV.summary(ds);w=REPORT.EV.path(z['wallet'][sc])
                r=dict(config=cid,subject=c.x['subject'],clock=c.x.get('clock','ELAPSED'),cohort=u,poll=payload['spec']['value'],
                    controller=ctl,model=sc,independent=summary,continuous=w,inner_reviews=dict(counts))
                rows.append(r);lines.append(f"| {r['subject']}/{r['clock']}/{u}/{r['poll']}/{ctl}/{sc} | {summary['net']} | {w['P']} | {w['dd']} | {summary['funded_days']} | {dict(counts)} |")
    assert len(rows)==432,len(rows)  # 6subjects/controls *3cohorts *4phases *2controllers *3models.
    Q.R.atomic(Q.HERE/'clock-phase-summary35.json',dict(rows=rows,scope='Isolated research hooks only;no claim about Production scheduler behavior'))
    write('CLOCK_PHASE35.md',lines)


def calibration():
    import labels35 as L
    rows=[];lines=['# Strict previous-expiry amplitude calibration','','All these dates were previously studied. Strictly prior labels prevent same-day/future leakage but do not create a fresh holdout. A zero/unknown amplitude means cash or unavailable support, not a successful active strategy.','',
        '| Cell/index/date | Prior support | Lambda | Reason | Latest training date |', '|---|---:|---:|---|---|']
    native={t.und:[] for u,b in Q.R.P.native_books() for t in b}
    for u,b in Q.R.P.native_books():
        for t in b:native[t.und].append(t.day)
    for c in Q.REG.values():
        if c.family!=363 or c.kind!='CELL':continue
        for u,dates in L.getdata()['dates'].items():
            for date in sorted(set(dates+native.get(u,[]))):
                v=L.learned(u,date,c.x['calibration']);assert all(d<date for d in v['training_dates'])
                r=dict(config=c.id,index=u,date=date,**v);rows.append(r)
                lines.append(f"| {c.id}/{u}/{date} | {v['n']} | {v['value']} | {v['reason']} | {max(v['training_dates'],default=None)} |")
    Q.R.atomic(Q.HERE/'calibration35.json',dict(rows=rows));write('CALIBRATION35.md',lines)


def components():
    rows=Q.R.read(Q.HERE/'attribution35.json');agg={}
    for r in rows:
        key=tuple(r[k] for k in ('config','lane','index','controller','model','comparison','kind'))
        a=agg.setdefault(key,dict(count=0,delta=0.,dates=set()))
        a['count']+=1;a['delta']+=(r['candidate'] or {}).get('net',0)-(r['reference'] or {}).get('net',0);a['dates'].add(r['date'])
    lines=['# Component attribution35','','Every changed campaign, including negative and removed-winner comparisons, remains in ANATOMY35. Each side reconciles realized net minus unresolved premium debit to its day cash result. Categories are descriptive: admission changes can alter later cash/quotas.','',
        '| Cell/lane/cohort/controller/model/comparison/kind | Changed campaigns/dates | Net delta |','|---|---:|---:|']
    output=[]
    for key,a in sorted(agg.items()):
        r=dict(key=key,campaigns=a['count'],dates=len(a['dates']),delta=round(a['delta'],2));output.append(r)
        lines.append(f"| {'/'.join(key)} | {r['campaigns']}/{r['dates']} | {r['delta']} |")
    Q.R.atomic(Q.HERE/'component-summary35.json',dict(rows=output));write('COMPONENTS35.md',lines)


def trade_cases():
    ids=['REF34:B','REF34:S15','REF34:MG','EN344:0004','EN360:0001','EN360:0003','EN360:0005',
         'EN361:0001','EN361:0005','EN362:0001~MG','EN362:0002~MG','EN364:0001','EN364:0003']
    ix=Q.R.read(Q.HERE/'ledger-index35.json');rows=[]
    lines=['# Explanatory trade cases35','','Post-result examples, not another strategy selection or score. Market-bar timestamps identify the archived bars used for conditional fills, not confirmed exchange orders. All failed comparisons remain in ANATOMY35.','']
    for cid in ids:
        z=Q.R.read(Q.CACHE/ix[cid+'|SECOND|NIFTY|PRIMARY']['file'])
        for sc,ds in z['days'].items():
            for d in ds:
                t=Q.R.P.R.DATA.load(d['und'],d['day'])
                gs=REPORT.groups(d)
                for g in d['groups']:
                    p=g['positions'][0];key=(p['decision_i'],g['d'],g.get('role34','P'));events=[]
                    for pos in g['positions']:
                        for e in pos['events']:
                            sec=int(t.raw_seconds24[e['i']]);events.append(dict(bar=f'{sec//3600:02}:{sec%3600//60:02}:{sec%60:02}',
                                symbol=pos['symbol'],part=pos['part'],side=e['side'],lots=e['lots'],price=e['price'],reason=e.get('reason')))
                    events.sort(key=lambda e:(e['bar'],e['part']));r=dict(config=cid,model=sc,date=d['day'],role=g.get('role34','P'),gid=g['id'],**gs[key],events=events)
                    rows.append(r);lines += [f"## {cid}/{sc}/{d['day']}/{r['role']}",'',f"Net {r['net']}; gross {r['gross']}; fees {r['fees']}; unresolved debit {r['unresolved_debit']}; original R0 {r['R0']}.",'',
                        '| Market bar | Side | Symbol | Part | Lots | Price | Reason |','|---|---|---|---:|---:|---:|---|']
                    lines += [f"| {e['bar']} | {e['side']} | {e['symbol']} | {e['part']} | {e['lots']} | {e['price']} | {e['reason']} |" for e in events];lines.append('')
    Q.R.atomic(Q.HERE/'trade-cases35.json',dict(rows=rows));write('TRADE_CASE35.md',lines)


def main():
    Q.verify_freeze()
    for name in ('completed35','diagnostics35','stress35','verification35'):assert Q.R.read(Q.HERE/(name+'.json'))['status']=='PASS'
    forecasts();bridge();phase_clocks();calibration();components();trade_cases()
    Q.R.atomic(Q.HERE/'explanation35.json',dict(status='PASS',source=Q.R.sha(Q.HERE/'explain35.py'),scope='Post-score reporting only;no strategy rescored or nominated'))
    print('EXPLANATION35 PASS')


if __name__=='__main__':main()

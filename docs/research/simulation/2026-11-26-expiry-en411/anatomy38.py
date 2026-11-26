"""Post-score attribution only: never selects or modifies a trading action."""
from collections import Counter,defaultdict
import json
import math
import round38c as V
from round38c import Q,Run


def shape(row):
    return [(e['side'],e['i'],e['decision_i'],e['contract'],e['lots'],e['price'],e['fees']) for e in row['orders']]


def common_tranches(ordinary,adverse):
    def positions(rows):
        out={}
        for d in rows:
            per=defaultdict(list)
            for e in d['orders']:per[e['pid']].append(e)
            for events in per.values():
                first=events[0];assert first['side']=='BUY'
                key=(d['day'],first['decision_i'],first['contract'],first['lots'])
                value=sum((e['premium'] if e['side']=='SELL' else -e['premium'])-e['fees'] for e in events)/100
                out[key]=round(value,2)
        return out
    a,b=positions(ordinary),positions(adverse);both=a.keys()&b.keys()
    return dict(common=len(both),ordinary_only=len(a.keys()-b.keys()),adverse_only=len(b.keys()-a.keys()),
                common_ordinary=round(sum(a[k] for k in both),2),common_adverse=round(sum(b[k] for k in both),2),
                ordinary_only_net=round(sum(a[k] for k in a.keys()-b.keys()),2),
                adverse_only_net=round(sum(b[k] for k in b.keys()-a.keys()),2))


def activation(row):
    out=defaultdict(list)
    for e in row['trace']:
        tag=e['event']
        hit=(tag=='AGE_CHECK38' and e['drop'] or tag=='DAMAGE_CHECK38' and e['hit'] or
             tag=='EXTEND_CHECK38' and e['permit'] or tag=='TAIL_BANK38' or
             tag=='LOCK_CHECK38' and not e['permit'] or tag=='FEE_CAP38' and e['cap']>e['base_cap'])
        if hit:out[tag].append(e['i'])
    return dict(out)


def main():
    assert Q.read(Q.HERE/'verification.json')['status']=='PASS'
    assert Q.read(Q.HERE/'supplemental-verification.json')['status']=='PASS'
    index=Q.read(Q.HERE/'ledger-index.json');out={};families={}
    for key,item in index.items():
        cid,u=key.split('|');z=Run.read_case(cid,u);base=Run.read_case('B',u)
        arms={}
        for arm in ('ordinary','adverse'):
            rows=z['wallets'][arm]['PRIMARY'];prior=base['wallets'][arm]['PRIMARY']
            changed=[]
            for a,b in zip(rows,prior,strict=True):
                if shape(a)!=shape(b) or a['net']!=b['net']:
                    changed.append(dict(day=a['day'],case_net=a['net'],B_net=b['net'],delta=round(a['net']-b['net'],2),
                                        effective=a['effective_case'],activations=activation(a),orders=a['orders'],B_orders=b['orders']))
            acts={d['day']:activation(d) for d in rows if activation(d)}
            arms[arm]=dict(changed_paths=changed,activation_dates=acts,
                           unique_activation_dates=len(acts),unique_changed_dates=len(changed),
                           changed_positive=sum(r['delta']>0 for r in changed),changed_negative=sum(r['delta']<0 for r in changed),
                           aliases_B=not changed)
        out[key]=dict(arms=arms,ordinary_adverse_fixed_entry_quantity=common_tranches(z['independent']['ordinary'],z['independent']['adverse']))
    for f in range(411,421):
        cells={k:v for k,v in out.items() if k.startswith(f'EN{f}:')}
        families[f'EN{f}']=dict(planned_cells=4,status='SCORED_DEVELOPMENT_ONLY',cells={
            k:dict(**v,summary=index[k]['summary']) for k,v in cells.items()})
    Q.atomic(Q.HERE/'ANATOMY.json',out)
    dest=Q.HERE/'family-results';dest.mkdir(exist_ok=True)
    for f,v in families.items():Q.atomic(dest/(f+'.json'),v)
    lines=['# What the ten families actually changed','',
           'Every amount below is a normalized historical model result. Counts are unique dates; repeated controller, fill and stress paths are not independent evidence.',
           '', '| Family | Best minimum PRIMARY incremental net, NIFTY | O/A changed dates | O/A activation dates |',
           '|---|---:|---:|---:|']
    for f in range(411,421):
        keys=[k for k in out if k.startswith(f'EN{f}:') and k.endswith('|NIFTY')]
        base=index['B|NIFTY']['summary']
        def advantage(k):return min(index[k]['summary'][a]['wallets']['PRIMARY']['net']-base[a]['wallets']['PRIMARY']['net'] for a in ('ordinary','adverse'))
        k=max(keys,key=lambda k:(advantage(k),k));v=out[k]['arms']
        lines.append(f"| EN{f} ({k.split('|')[0]}) | {advantage(k):,.2f} | {v['ordinary']['unique_changed_dates']} / {v['adverse']['unique_changed_dates']} | {v['ordinary']['unique_activation_dates']} / {v['adverse']['unique_activation_dates']} |")
    lines+=['','An activation is an intent/read that passes its new condition, not necessarily a different fill. See ANATOMY.json for unchanged B aliases, actual order-path changes, new exit reasons, every affected date, and ordinary/adverse fill-selection attribution.',
            '', '## Why the best apparent improvement is small','',
            'EN413:0004 changes only 2026-07-21 in the PRIMARY ordinary/adverse wallet. It cancels an initial bearish entry when the arriving index and futures opens reverse against the signal, and keeps the later bullish opportunity. Ordinary day net changes from -416.04 to +408.59; adverse from -539.45 to +343.64. That is a saved bad first entry on one exposed date, not a broad new forecast.',
            '', 'The age-one counterpart EN413:0002 has the same on-time trades but entirely abstains after a one-minute purchase delay. It cannot be preferred on its displayed on-time profit alone.',
            '', '## Delays and costs','',
            'The inherited arm named initial_plus1 passes entry_delay=1 without overriding add_delay. In the actual engine, the extra minute therefore applies to initial purchases AND additions. This report calls it purchase delay; it is not proof of isolated initial-order transport latency. Every compared B arm has the same setting. No sub-minute speed or exchange queue is established.',
            '', 'Adverse net can exceed ordinary net because execution limits can refuse different trades, not because worse fills improve the same investment. ANATOMY.json reports shared exact decision/contract/quantity tranches and fill-model-exclusive P&L.',
            '', 'The EN412 correction changes intended quantity traces. The accepted V3 path uses the actual effective limit and recorded current capacity. Every fee and whole-lot count is independently checked. A sizing benefit, if present, is still leverage/cost amortization rather than entry information.',
            '', '## Evidence and remaining boundaries','',
            '13 mechanics tests; 70 unaffected ledgers byte-identical after V3; separate financial/fill/rule checks, 14 fresh-process paths and every archive member decoded. See verification.json and supplemental-verification.json for exact counts. Original B feature/safety code remains inherited, not a new independently reimplemented strategy. Historical dates/lot/tariff/depth are not exchange-execution verified. No prospective qualification, push or deployment.']
    (Q.HERE/'LESSONS38.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    cases=['EN413:0004','CTL:FIXED:5000','EN416:0001','EN420:0003']
    trade=['# Preserved trade examples and failed comparisons','',
           'Selected after scoring for explanation only. These examples never feed decisions or choose a candidate.']
    for cid in cases:
        key=cid+'|NIFTY';v=out[key]['arms']['ordinary']['changed_paths']
        interesting=sorted(v,key=lambda r:abs(r['delta']),reverse=True)[:3]
        trade+=['',f'## {cid}','']
        for d in interesting:
            trade += [f"### {d['day']}: {d['B_net']:+,.2f} B → {d['case_net']:+,.2f} case ({d['delta']:+,.2f})",'',
                      '| Side | Decision row | Fill row | Contract | Lots | Price | Fees |','|---|---:|---:|---|---:|---:|---:|']
            for e in d['orders']:
                trade.append(f"| {e['side']} | {e['decision_i']} | {e['i']} | {e['contract']} | {e['lots']} | {e['price']:.2f} | {e['fees']/100:.2f} |")
            trade+=['','The case orders are shown above. Original B orders, modeled trading fees and the new condition reads are preserved in ANATOMY.json. Research/API usage costs are not included in trading P&L. Row indices are data-tape indices, not asserted live receipt timestamps.']
    (Q.HERE/'TRADE_CASE38.md').write_text('\n'.join(trade)+'\n',encoding='utf-8',newline='\n')
    print('Attributed all',len(index),'books; ten family receipts written',flush=True)


if __name__=='__main__':main()

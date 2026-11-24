"""Describe already-scored entries; do not generate or score a counterfactual strategy."""
from collections import defaultdict
from pathlib import Path
import json
import sys
import numpy as np
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / '2026-11-24-expiry-en241'))
import run23 as Q
import signals22 as G
import evaluate23 as EV
from audit24 import summary


def main():
    Q.verify_freeze(); books = Q.load()[0]; tapes = {t.und + t.day: t for u in ('NIFTY','SENSEX') for t in books[u]}
    recs = Q.Records(Q.read(Q.HERE / 'ledger-index23.json')); rows = []
    for cid in ('EN241:0003','EN241:0005','EN241:0006','EN243:0006'):
        b = .55 if cid == 'EN241:0003' else .60
        for u in ('NIFTY','SENSEX'):
            a = recs[cid + '|' + u]
            for day in a['days']['adverse']:
                t = tapes[u + day['day']]
                for g in day['groups']:
                    if cid.startswith('EN243') and g.get('stream22') != 'N': continue
                    i = g['positions'][0]['decision_i']; d = g['d']; e = G.er(t,i,10)
                    dx = float(t.close[i] - t.close[i-10]); df = float(t.f[i,3] - t.f[i-10,3])
                    aligned = bool(d * dx > 0 and d * df > 0)
                    current_raw_trend = bool(e is not None and e > b + .1 and dx * df > 0)
                    rows.append(dict(config=cid, underlying=u, day=t.day, i=int(i), minute=float(t.minute[i]),
                                     side=d, er10=e, aligned_with_current_10minute_direction=aligned,
                                     currently_passes_raw_trend=current_raw_trend,
                                     campaign_net=round(sum(p['net'] for p in g['positions']),2)))
    groups = defaultdict(lambda: dict(campaigns=0, net=0.))
    for r in rows:
        for label in ('ALL', r['day'][:4]):
            key = '|'.join((r['config'],r['underlying'],label,
                  'ALIGNED' if r['aligned_with_current_10minute_direction'] else 'OPPOSED_OR_MISSING',
                  'RAW_TREND' if r['currently_passes_raw_trend'] else 'PERSISTED_STATE_ONLY'))
            groups[key]['campaigns'] += 1; groups[key]['net'] = round(groups[key]['net'] + r['campaign_net'],2)
    cells = {}
    reference = recs['REF23:PARENT_FIXED|NIFTY']
    for k in range(1,7):
        cid = f'EN241:{k:04d}'; a = recs[cid+'|NIFTY']; v = summary(a)
        p = EV.pair(a['days']['adverse'],reference['days']['adverse'])
        v.update(paired_increment=p['sum'],paired_without_best_two_improvements=p['without_top2'])
        cells[cid] = v
    (HERE/'context24.json').write_text(json.dumps(dict(status='DESCRIPTIVE_ONLY',rows=rows,groups=dict(groups),
                                                   all_six_trend_cells=cells),indent=2),encoding='utf-8')
    for k,v in groups.items():
        if '|NIFTY|ALL|' in k or '|NIFTY|2026|' in k: print(k,v)
    for k,v in cells.items(): print('TREND CELL',k,'net',v['net'],'without_two',v['without_best_two'],
                                  'continuous',v['continuous_net'],'paired_without_two',v['paired_without_best_two_improvements'])


if __name__ == '__main__': main()

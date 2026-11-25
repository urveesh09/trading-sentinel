"""Post-result explanation cases;all failed comparisons stay in the full anatomy."""
import run34 as Q
from components34b import group_value

IDS=['REF34:B','REF34:MG','REF34:S15','EN344:0004','EN345:0001',
     'EN352:0004~MG','EN356:0001','EN358:0008',
     'CTL34:354:LOSS_ONLY:0~B','CTL34:354:NO_MODELS:0~B']


def stamp(t,i):
    seconds=int(t.raw_seconds24[i]);return f'{seconds//3600:02}:{seconds%3600//60:02}:{seconds%60:02}'


def main():
    Q.verify_freeze();ix=Q.R.read(Q.HERE/'ledger-index34.json');rows=[]
    for cid in IDS:
        key=cid+'|SECOND|NIFTY|PRIMARY';z=Q.R.read(Q.CACHE/ix[key]['file'])
        for sc in ('ordinary','adverse'):
            for d in z['days'][sc]:
                t=Q.R.DATA.load(d['und'],d['day'])
                for g in d['groups']:
                    events=[]
                    for p in g['positions']:
                        for e in p['events']:
                            events.append(dict(symbol=p['symbol'],tranche=p['part'],side=e['side'],
                                market_bar=stamp(t,e['i']),source_decision_index=e.get('decision_i'),
                                price=e['price'],lots=e['lots'],reason=e.get('reason'),fees=e.get('fees')))
                    events.sort(key=lambda e:(e['market_bar'],e['tranche']))
                    rows.append(dict(config=cid,model=sc,date=d['day'],gid=g['id'],role=g.get('role34','P'),
                        direction=g['d'],source_i=g['positions'][0]['decision_i'],original_R0=g['R'],
                        **group_value(g,65),events=events))
    Q.R.atomic(Q.HERE/'trade-cases34.json',dict(rows=rows,
        selection='Post-result explanatory cases,not a new hypothesis or score;all cells retained elsewhere'))
    lines=['# Trade cases34','','Conditional modeled fills from two request-complete NIFTY dates only. All other/failed comparisons remain in ANATOMY34.','',
        'Market-bar time is the archived bar used for the modeled fill,not a verified exchange execution timestamp.','']
    for r in rows:
        lines += ['## '+r['config']+'/'+r['model']+'/'+r['date']+'/'+r['role'],'',
            f"Campaign net {r['net']};fees {r['fees']};original R0 {r['original_R0']};unresolved premium debit {r['unresolved_premium_debit']}.",'',
            '| Bar | Side | Symbol | Tranche | Lots | Price | Reason |','|---|---|---|---:|---:|---:|---|']
        lines += [f"| {e['market_bar']} | {e['side']} | {e['symbol']} | {e['tranche']} | {e['lots']} | {e['price']} | {e['reason']} |" for e in r['events']]
        lines.append('')
    (Q.HERE/'TRADE_CASE34.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print('TRADE_CASE34',len(rows),'explanatory campaigns')


if __name__=='__main__':main()

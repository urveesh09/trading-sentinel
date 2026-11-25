"""Accounting,not hindsight fills:common/exclusive admissions in model/delay arms."""
import run34 as Q
from components34b import group_value


def campaigns(d):
    lot={'NIFTY':65,'SENSEX':20}[d['und']];out={}
    for g in d['groups']:
        p=g['positions'][0];k=(p['decision_i'],g['d'],p['j'],g.get('role34','P'))
        assert k not in out
        out[k]=dict(**group_value(g,lot),lots=sum(p['lots'] for p in g['positions']),
            buys=[(e['i'],e['price'],e['lots']) for p in g['positions'] for e in p['events'] if e['side']=='BUY'],
            sells=[(e['i'],e['price'],e['lots']) for p in g['positions'] for e in p['events'] if e['side']=='SELL'])
    return out


def compare(a,b):
    rows=[]
    for x,y in zip(a,b):
        assert x['day']==y['day'];ca,cb=campaigns(x),campaigns(y);shared=ca.keys()&cb.keys()
        onlya=ca.keys()-cb.keys();onlyb=cb.keys()-ca.keys()
        common=round(sum(ca[k]['net']-cb[k]['net'] for k in shared),2)
        extra=round(sum(ca[k]['net'] for k in onlya),2);removed=round(-sum(cb[k]['net'] for k in onlyb),2)
        delta=round(x['net']-y['net'],2);assert abs(common+extra+removed-delta)<.011
        rows.append(dict(date=x['day'],candidate=x['net'],reference=y['net'],delta=delta,
            common_delta=common,exclusive_candidate_net=extra,removed_reference_net=removed,
            common_campaigns=len(shared),extra_campaigns=len(onlya),removed_campaigns=len(onlyb),
            same_lots=sum(ca[k]['lots']==cb[k]['lots'] for k in shared),
            changed_buy_execution=sum(ca[k]['buys']!=cb[k]['buys'] for k in shared),
            changed_sell_execution=sum(ca[k]['sells']!=cb[k]['sells'] for k in shared)))
    return rows


def main():
    Q.verify_freeze();ix=Q.R.read(Q.HERE/'ledger-index34.json');out=[]
    for key,item in ix.items():
        z=Q.R.read(Q.CACHE/item['file']);arms={'ordinary_vs_adverse':(z['days']['ordinary'],z['days']['adverse'])}
        for name,ds in z.items():
            if name.startswith('arrival_') or name in ('entry_plus1','sell_plus1','initial_plus1','add_plus1'):
                arms[name+'_vs_adverse']=(ds,z['days']['adverse'])
        for name,(a,b) in arms.items():
            rows=compare(a,b);out.append(dict(book=key,comparison=name,days=rows,
                delta=round(sum(r['delta'] for r in rows),2),
                common_delta=round(sum(r['common_delta'] for r in rows),2),
                exclusive_candidate_net=round(sum(r['exclusive_candidate_net'] for r in rows),2),
                removed_reference_net=round(sum(r['removed_reference_net'] for r in rows),2)))
    Q.R.atomic(Q.HERE/'execution-decomposition34.json',dict(rows=out,
        scope='Common key=cue time,direction,initial contract,role. Endogenous timing/size/exit changes remain within common delta;not a clean quoted-price effect or confirmed passive fill.'))
    print('EXECUTION34 PASS',len(out),'model/delay contrasts')


if __name__=='__main__':main()

"""Post-score matched attribution; no new entry policy, simulator call or tuning."""
from collections import defaultdict
import sys
import study604 as S


def campaigns(book):
    grouped=defaultdict(list)
    for o in book['orders']:grouped[o['key']].append(o)
    out=[]
    for orders in grouped.values():
        b=orders[0]
        if len(orders)!=2:continue
        a=orders[1]
        out.append(dict(decision=b['decision'],entry=b['proxy_open'],contract=b['contract'],
                        premium=b['premium'],fees=b['fees'],units=b['units'],
                        net=a['premium']-a['fees']-b['premium']-b['fees']))
    return out


def tally(values):
    ordered=sorted(values.values(),reverse=True)
    return dict(net=sum(ordered),dates=len(values),without_best_two=sum(ordered)-sum(ordered[:2]),
                daily=dict(sorted(values.items())))


def analyse():
    results=S.read(S.HERE/'money-results.json')
    primary=['0.25|1|0|0','0.25|1|0|1','0.25|1|500|1','3|3|500|1']
    paired={s:dict(common=0,same_fill_clock=0,chosen=defaultdict(int),opposite=defaultdict(int),
                   chosen_only=defaultdict(int),opposite_only=defaultdict(int)) for s in primary}
    phase={s:dict(common_purchases=0,common_net_delta=0,union_only=defaultdict(int),
                  consensus_only=defaultdict(int)) for s in primary}
    for name,expected in results['book_hashes'].items():
        p=S.LOCAL/'money-books'/name
        if S.digest(p)!=expected:raise ValueError('Money member changed')
        row=S.read(p);day=row['day'];books=row['books']
        for scenario in primary:
            if row['index']=='SENSEX':
                a={c['decision']:c for c in campaigns(books['CROSS_OPEN|'+scenario])}
                b={c['decision']:c for c in campaigns(books['CROSS_OPPOSITE|'+scenario])}
                r=paired[scenario]
                for k in a.keys()&b.keys():
                    r['common']+=1
                    r['same_fill_clock']+=a[k]['entry']==b[k]['entry']
                    r['chosen'][day]+=a[k]['net'];r['opposite'][day]+=b[k]['net']
                for k in a.keys()-b.keys():r['chosen_only'][day]+=a[k]['net']
                for k in b.keys()-a.keys():r['opposite_only'][day]+=b[k]['net']
            else:
                fingerprint=lambda c:(c['contract'],c['entry'],c['premium'],c['fees'],c['units'])
                a={fingerprint(c):c for c in campaigns(books['PHASE1|'+scenario])}
                b={fingerprint(c):c for c in campaigns(books['PHASE2|'+scenario])}
                r=phase[scenario]
                for k in a.keys()&b.keys():
                    r['common_purchases']+=1;r['common_net_delta']+=b[k]['net']-a[k]['net']
                for k in a.keys()-b.keys():r['union_only'][day]+=a[k]['net']
                for k in b.keys()-a.keys():r['consensus_only'][day]+=b[k]['net']
    for r in paired.values():
        for k in ('chosen','opposite','chosen_only','opposite_only'):r[k]=tally(r[k])
    for r in phase.values():
        for k in ('union_only','consensus_only'):r[k]=tally(r[k])
    old=S.read(S.BASE/'EN584-results.json')['benchmark']['NIFTY']
    complement={}
    for scenario in primary:
        a=old['E03.2_RAW|'+scenario]['daily_net_paise']
        b=old['P21_ARCHIVED_THESIS|'+scenario]['daily_net_paise']
        complement[scenario]=tally({d:a[d]-b[d] for d in a if a[d]!=b[d]})
    return dict(scope='Post-score attribution only; no new scoring',phase=phase,cross=paired,
                en611_existing_normalized_complement=complement,
                paired_scope='Common actually funded clocks; not an ex-ante tradable filter or isolated-all-cue sample',
                source_money_sha256=S.digest(S.HERE/'money-results.json'))


if __name__=='__main__':
    out=analyse();S.result(S.HERE/sys.argv[1],out)
    for scenario,r in out['cross'].items():
        print('CROSS',scenario,'paired',r['common'],'net',r['chosen']['net'],r['opposite']['net'])

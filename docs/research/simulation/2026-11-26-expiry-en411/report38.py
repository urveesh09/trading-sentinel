"""Full finite-grid paired results, screens and candid scope disclosure."""
from collections import Counter
import math
import numpy as np
import round38 as Q
import run38 as Run


def paired(rows,base):
    assert [d['day'] for d in rows]==[d['day'] for d in base]
    delta=np.array([round(a['net']-b['net'],2) for a,b in zip(rows,base,strict=True)])
    changed=np.flatnonzero(np.abs(delta)>.005)
    # Descriptive clustered-by-date interval only; all history and prior searches are exposed.
    rng=np.random.default_rng(411420)
    samples=np.array([delta[rng.integers(0,len(delta),len(delta))].sum() for _ in range(1000)])
    return dict(increment=round(float(delta.sum()),2),changed_dates=len(changed),
                without_best2_increment=round(float(np.sort(delta)[:-2].sum()),2),
                descriptive_95_sum_interval=np.quantile(samples,[.025,.975]).tolist(),
                saved_loss_dates=[a['day'] for a,b in zip(rows,base) if b['net']<0 and a['net']>b['net']],
                damaged_win_dates=[a['day'] for a,b in zip(rows,base) if b['net']>0 and a['net']<b['net']],
                changed=[dict(day=rows[n]['day'],base=base[n]['net'],case=rows[n]['net'],delta=float(delta[n])) for n in changed])


def common_fills(rows,base):
    def shape(d):return tuple((e['side'],e['decision_i'],e['i'],e['contract'],e['lots']) for e in d['orders'])
    shared=[(a,b) for a,b in zip(rows,base) if shape(a)==shape(b) and a['orders']]
    return dict(identical_order_shapes=len(shared),case_net=round(sum(a['net'] for a,b in shared),2),
                base_net=round(sum(b['net'] for a,b in shared),2))


def main():
    assert Q.read(Q.HERE/'verification.json')['status']=='PASS'
    index=Q.read(Q.HERE/'ledger-index.json');out={};screens={};ranking=[]
    for key,item in index.items():
        cid,u=key.split('|');z=Run.read_case(cid,u);base=Run.read_case('B',u)
        paired_rows={};checks=[]
        for arm in ('ordinary','adverse'):
            paired_rows[arm]=dict(independent=paired(z['independent'][arm],base['independent'][arm]),
                                 fill_selection=common_fills(z['independent'][arm],base['independent'][arm]),wallets={})
            for ctl in Q.CTLS:
                p=paired(z['wallets'][arm][ctl],base['wallets'][arm][ctl]);paired_rows[arm]['wallets'][ctl]=p
                s=item['summary'][arm]['wallets'][ctl];b=index[f'B|{u}']['summary'][arm]['wallets'][ctl]
                checks.append(dict(arm=arm,controller=ctl,positive=s['net']>0,increment=p['increment']>0,
                                   drawdown=s['marked_drawdown']<=b['marked_drawdown'],
                                   tail=s['expected_shortfall']>=b['expected_shortfall'],support=p['changed_dates']>=12,
                                   no_two_date_dependence=p['without_best2_increment']>0))
        delayed=all(item['summary']['initial_plus1']['wallets'][ctl]['net']>0 for ctl in Q.CTLS)
        passed=cid!='B' and all(all(v for k,v in c.items() if k not in ('arm','controller')) for c in checks) and delayed
        primary_gain=min(paired_rows[a]['wallets']['PRIMARY']['increment'] for a in ('ordinary','adverse'))
        verdict='DEVELOPMENT_SUCCESSOR_SCREEN_PASS' if passed else 'REFERENCE' if cid=='B' else 'NO_SUCCESSOR'
        screens[key]=dict(verdict=verdict,checks=checks,delayed_continuous_positive=delayed,
                          qualification='NONE: exposed historical data only',primary_min_increment=primary_gain)
        out[key]=dict(summary=item['summary'],paired=paired_rows,selections=dict(Counter(e['chosen'] for e in z['selection'])))
        if u=='NIFTY' and cid.startswith('EN'):ranking.append((primary_gain,cid))
    ranking.sort(reverse=True)
    Q.atomic(Q.HERE/'results.json',dict(books=out,screens=screens))
    lines=['# Round 38: ten B-successor challenges','',
           'Implemented EN411–EN420: 40 registered cells, original B and two fixed-size controls. Dev research only; no push, deployment, provider call or Production changes.',
           '', 'All 197 NIFTY / 63 SENSEX sessions were already studied. Normalized lots, tariffs, synthetic spreads and volume execution remain modeling limitations. No prospective successor is established.',
           '', '| NIFTY PRIMARY continuous account | Ordinary net | Adverse net | Ordinary marked DD | Entry +1 minute independent |',
           '|---|---:|---:|---:|---:|']
    for cid in ['B']+[cid for _,cid in ranking[:10]]:
        v=index[f'{cid}|NIFTY']['summary'];o=v['ordinary']['wallets']['PRIMARY'];a=v['adverse']['wallets']['PRIMARY']
        lines.append(f"| {cid} | {o['net']:,.2f} | {a['net']:,.2f} | {o['marked_drawdown']:,.2f} | {v['initial_plus1']['independent']['net']:,.2f} |")
    lines+=['','## Every family','', '| Family | Best minimum PRIMARY incremental net | Screen passes |','|---|---:|---:|']
    for f in range(411,421):
        vals=[(s['primary_min_increment'],k) for k,s in screens.items() if k.startswith(f'EN{f}:') and k.endswith('|NIFTY')]
        best=max(vals)
        passes=sum(screens[k]['verdict']=='DEVELOPMENT_SUCCESSOR_SCREEN_PASS' for _,k in vals)
        lines.append(f'| EN{f} | {best[0]:,.2f} ({best[1].split("|")[0]}) | {passes} |')
    passes=[k for k,s in screens.items() if s['verdict']=='DEVELOPMENT_SUCCESSOR_SCREEN_PASS']
    lines+=['','Development screen passes: '+(', '.join(passes) if passes else '**none**')+'.',
            '', 'Read results.json for every cell, controller, year, stress arm, paired date changes, saved losses, harmed winners and descriptive intervals. The ranking above is retrospective reporting, never the strategy selection rule.',
            '', '## Verification and limits','',str(Q.read(Q.HERE/'verification.json')['counts']),
            '', 'The verifier separately reconstructs cash, charges, inventory, synthetic fills, shared bar capacity and recorded new conditions, then reruns whole paths in fresh processes. It does not independently reimplement all ancestral B features or safety decisions. Paper/bar results do not verify an exchange queue.',
            '', 'EN420 selection uses earlier independent case paths only and replays the chosen policy on actual continuous wallet cash. Selection support is exploratory and cannot qualify a strategy. No new auxiliary source, OI/depth model or news alpha was invented.',
            '', 'No runtime configuration or migration changed. Frozen source commit is recorded by Git history; freeze.json records its predecessor as required. All output ledgers are local compressed artifacts, hash-indexed and restored. See COMMANDS.md and INHERITANCE.md.']
    (Q.HERE/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')


if __name__=='__main__':main()

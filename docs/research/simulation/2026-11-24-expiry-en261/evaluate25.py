"""Post-score evaluation (never a selection): per-cell statistics against the matched base, day-level paired
bootstrap, a sign-flip family-maximum null, development screens and RISK_TRADEOFF labels.

Native results (three exposed sessions) are descriptive only and can never form a lead."""
import json, math
import numpy as np
import round25 as V
import run25 as Q
import families25 as F
HERE = V.HERE
sys_path = V.HERE.parent / '2026-11-24-expiry-en226'
import sys; sys.path.insert(0, str(sys_path))
import report22 as RP
import evaluate22 as EV22
SC = 'adverse'


class Records:
    def __init__(self):
        self.ix = Q.read(HERE / 'ledger-index25.json'); self.mem = {}
    def __contains__(self, k): return k in self.ix
    def __getitem__(self, k):
        if k not in self.mem:
            e = self.ix[k]; p = Q.CACHE / e['file']; assert Q.sha(p) == e['sha256'], k; self.mem[k] = Q.read(p)
        return self.mem[k]
    def drop(self): self.mem.clear()


def diffs(a, b, sc=SC):
    A = a['days'][sc]; B = b['days'][sc]; assert [d['day'] for d in A] == [d['day'] for d in B]
    return np.array([x['net'] - y['net'] for x, y in zip(A, B)]), [d['day'] for d in A]


def bootstrap(d, n=5000, seed=25):
    if not len(d) or not np.any(d): return dict(mean=0., lo=0., hi=0., p_le0=1.)
    rng = np.random.default_rng(seed); idx = rng.integers(0, len(d), size=(n, len(d))); m = d[idx].sum(axis=1)
    return dict(sum=round(float(d.sum()), 2), lo=round(float(np.percentile(m, 2.5)), 2), hi=round(float(np.percentile(m, 97.5)), 2),
                p_le0=round(float(np.mean(m <= 0)), 4))


def signflip_max(D, n=2000, seed=26):
    """D: cells x days paired differences. Same day signs flipped for every cell (keeps cross-cell correlation)."""
    if D.size == 0: return None
    obs = float(D.sum(axis=1).max()); rng = np.random.default_rng(seed)
    s = rng.choice([-1., 1.], size=(n, D.shape[1])); null = (s @ D.T).max(axis=1)
    return dict(observed_max=round(obs, 2), p=round(float(np.mean(null >= obs)), 4), null_95=round(float(np.percentile(null, 95)), 2))


def cell_stats(a, b, counts):
    sa, sb = RP.stats(a), RP.stats(b); d, days = diffs(a, b)
    top = sorted(d, reverse=True)
    y26 = float(sum(x for x, k in zip(d, days) if k >= '2026'))
    pe = EV22.pair(a['entry_plus1'], b['entry_plus1'])['sum']; ps = EV22.pair(a['sell_plus1'], b['sell_plus1'])['sum']
    pc = EV22.pair(a['days']['catastrophe'], b['days']['catastrophe'])['sum']
    wa, wb = a['wallet'][SC], b['wallet'][SC]
    flags = dict(support=counts.get('changed_vs_base', 0) >= 20 and counts.get('changed_days', 0) >= 20,
                 paired=float(d.sum()) > 0, continuous=wa['P'] > wb['P'], drawdown=wa['liq_dd'] <= wb['liq_dd'] + .005 and sa['worst_decile'] >= sb['worst_decile'] - .005,
                 y2026=y26 >= 0, without_top2=float(d.sum()) - sum(max(0, z) for z in top[:2]) > 0, delays=pe > 0 and ps > 0, bad_fill=pc > 0)
    boot = bootstrap(d)
    if not np.any(d): label = 'INERT'
    elif all(flags.values()): label = 'DEVELOPMENT_LEAD'
    elif flags['paired'] and flags['continuous'] and not flags['drawdown']: label = 'RISK_TRADEOFF'
    else: label = 'REJECT'
    return dict(cell=sa, base=sb, paired=round(float(d.sum()), 2), paired_2026=round(y26, 2), paired_entry_plus1=pe, paired_sell_plus1=ps,
                paired_catastrophe=pc, wallet=wa['P'], wallet_base=wb['P'], dd=wa['liq_dd'], dd_base=wb['liq_dd'], bootstrap=boot, flags=flags,
                label=label, changed=counts.get('changed_vs_base'), changed_days=counts.get('changed_days'))


def native_stats(R, c):
    out = {}
    for und, day in F.NATIVE_DAYS:
        k = f'{c.id}|NATIVE_DAY|{und}|{day}'
        if k in R:
            a = R[k]; b = R[f'REF25:{c.base}|NATIVE_DAY|{und}|{day}']; x = a['days'][SC][0]; y = b['days'][SC][0]
            out[und + ' ' + day] = dict(net=x['net'], base=y['net'], paired=round(x['net'] - y['net'], 2), trades=x['trades'],
                                        camps=[RP.shape([z]) for z in RP.campaigns(x)], ep1=a['entry_plus1'][0]['net'], sp1=a['sell_plus1'][0]['net'])
    k = f'{c.id}|NATIVE_COMBINED|BOTH|LEGACY'
    if k in R:
        a = R[k]; b = R[f'REF25:{c.base}|NATIVE_COMBINED|BOTH|LEGACY']
        out['combined'] = dict(P=a['wallet'][SC]['P'], base=b['wallet'][SC]['P'], dd=a['wallet'][SC]['liq_dd'], dd_base=b['wallet'][SC]['liq_dd'])
    return out


def evaluate():
    R = Records(); reg = F.registry(); ph = Q.read(HERE / 'phase0-25.json')['counts']; out = {}; fam = {}
    for c in reg:
        row = dict(family=c.family, kind=c.kind, base=c.base, control=c.control, x=c.x)
        nat = native_stats(R, c)
        if nat: row['native'] = nat
        for u in ('NIFTY', 'SENSEX', 'BOTH'):
            k = f'{c.id}|MINUTE|{u}|LEGACY'
            if k not in R or c.family == 0: continue
            ref = f'REF25:{c.base}|MINUTE|{u}|LEGACY'
            cnt = ph.get(c.id + '|MINUTE_' + (u if u != 'BOTH' else 'NIFTY'), {})
            row['minute_' + u] = cell_stats(R[k], R[ref], cnt)
            kp = f'{c.id}|MINUTE|{u}|PROTECTED'
            if kp in R:
                row['protected_' + u] = dict(P=R[kp]['wallet'][SC]['P'], base=R[f'REF25:{c.base}|MINUTE|{u}|PROTECTED']['wallet'][SC]['P'],
                                            dd=R[kp]['wallet'][SC]['liq_dd'])
            if c.kind == 'CELL' and u != 'BOTH':
                d, _ = diffs(R[k], R[ref]); fam.setdefault((c.family, c.base, u), []).append(d)
        out[c.id] = row
        R.drop()
    nulls = {f'EN{f}@{b}|{u}': signflip_max(np.vstack(v)) for (f, b, u), v in fam.items()}
    refs = {}
    for name in ('B', 'B8', 'P21', 'NO_ADD', 'TL60', 'S60', 'E246', 'NATIVE'):
        for u in ('NIFTY', 'SENSEX', 'BOTH'):
            k = f'REF25:{name}|MINUTE|{u}|LEGACY'
            if k in R: refs[k] = RP.stats(R[k])
        for und, day in F.NATIVE_DAYS:
            k = f'REF25:{name}|NATIVE_DAY|{und}|{day}'
            if k in R: refs[k] = dict(net=R[k]['days'][SC][0]['net'], camps=[RP.shape([z]) for z in RP.campaigns(R[k]['days'][SC][0])])
        k = f'REF25:{name}|NATIVE_COMBINED|BOTH|LEGACY'
        if k in R: refs[k] = dict(P=R[k]['wallet'][SC]['P'], dd=R[k]['wallet'][SC]['liq_dd'])
        R.drop()
    leads = [cid for cid, r in out.items() if any(r.get('minute_' + u, {}).get('label') == 'DEVELOPMENT_LEAD' for u in ('NIFTY', 'SENSEX'))]
    Q.atomic(HERE / 'results25.json', dict(status='PASS', cells=out, family_nulls=nulls, references=refs, leads=leads,
             rule='Minute cohorts: DEVELOPMENT_LEAD needs support (>=20 changed campaigns on >=20 expiries), paired>0, continuous wallet above base, '
                  'drawdown and worst decile no worse, 2026 paired>=0, positive without the best two days, both delay arms and the bad-fill arm positive. '
                  'Native three-session results are descriptive only.'))
    print('leads', leads)
    return out, nulls, refs


if __name__ == '__main__': evaluate()

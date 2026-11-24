"""Post-score evaluation for round 26 (never a selection): per-cell stats vs comparator and controls, bootstrap,
family-max sign-flip null, the round-25 screen, walk-forward cap choice (EN274/EN275), regime split."""
import numpy as np
import round26 as V
import run26 as Q
import families26 as F
sys_path = V.PREV
import evaluate25 as EV
RP = EV.RP; HERE = V.HERE; SC = 'adverse'
REGIME = '2024-11-20'


class Records(EV.Records):
    def __init__(self):
        self.ix = Q.read(HERE / 'ledger-index26.json'); self.mem = {}
    def __getitem__(self, k):
        if k not in self.mem:
            e = self.ix[k]; p = Q.CACHE / e['file']; assert Q.sha(p) == e['sha256'], k; self.mem[k] = Q.read(p)
        return self.mem[k]


def per_day(rec): return {d['day']: d['net'] for d in rec['days'][SC]}


def regime(rec):
    a = per_day(rec)
    return dict(before=round(sum(v for k, v in a.items() if k < REGIME), 2), after=round(sum(v for k, v in a.items() if k >= REGIME), 2),
                y2026=round(sum(v for k, v in a.items() if k >= '2026'), 2))


def walk_forward(R, fam, fixed, u):
    """Each year Y in 2024-2026 chooses the cap with the best paired total over earlier years (base = 0)."""
    cand = [(cid, x) for cid, x in F.cells(fam) if all(x[k] == v for k, v in fixed.items())]
    base = F.comparator(Q.reg()[cand[0][0]])
    B = per_day(R[f'{base}|MINUTE|{u}|LEGACY'])
    P = {cid: {k: v - B[k] for k, v in per_day(R[f'{cid}|MINUTE|{u}|LEGACY']).items()} for cid, _ in cand}
    years = sorted({k[:4] for k in B}); out = []
    for y in years[1:]:
        past = {cid: sum(v for k, v in p.items() if k[:4] < y) for cid, p in P.items()}
        best = max(past, key=past.get)
        pick = best if past[best] > 0 else None
        oos = round(sum(v for k, v in P[pick].items() if k[:4] == y), 2) if pick else 0.
        out.append(dict(year=y, chosen=pick, chosen_x=dict(cand)[pick] if pick else 'BASE', oos_paired=oos))
    return dict(fixed=fixed, cohort=u, rows=out, total=round(sum(r['oos_paired'] for r in out), 2))


def evaluate():
    R = Records(); reg = Q.reg(); ph = Q.read(HERE / 'phase0-26.json')['counts']; out = {}; fam = {}
    for c in reg.values():
        row = dict(family=c.family, kind=c.kind, control=c.control, x=c.x)
        ref = F.comparator(c) if c.family else None
        for u in ('NIFTY', 'SENSEX', 'BOTH'):
            k = f'{c.id}|MINUTE|{u}|LEGACY'
            if k not in R: continue
            row['regime_' + u] = regime(R[k])
            if ref:
                cnt = ph.get(c.id + '|' + (u if u != 'BOTH' else 'NIFTY'), {})
                row['minute_' + u] = EV.cell_stats(R[k], R[f'{ref}|MINUTE|{u}|LEGACY'], cnt)
                if c.kind == 'CELL' and u != 'BOTH':
                    d, _ = EV.diffs(R[k], R[f'{ref}|MINUTE|{u}|LEGACY']); fam.setdefault((c.family, u), []).append(d)
                for ctl in F.CONTROLS.get(c.family, []):
                    kc = f'{c.id}:{ctl}|MINUTE|{u}|LEGACY'
                    if c.kind == 'CELL' and kc in R:
                        d, _ = EV.diffs(R[k], R[kc]); row.setdefault('vs_' + ctl, {})[u] = dict(paired=round(float(d.sum()), 2), **EV.bootstrap(d))
            kp = f'{c.id}|MINUTE|{u}|PROTECTED'
            if kp in R: row['protected_' + u] = dict(P=R[kp]['wallet'][SC]['P'], dd=R[kp]['wallet'][SC]['liq_dd'])
            if c.kind == 'REFERENCE': row['stats_' + u] = RP.stats(R[k])
        out[c.id] = row; R.drop()
    nulls = {f'EN{f}|{u}': EV.signflip_max(np.vstack(v)) for (f, u), v in fam.items()}
    wf = []
    for u in ('NIFTY', 'SENSEX'):
        for e in ('EARLY', 'LEASE'): wf.append(walk_forward(R, 274, dict(stream_exit=e), u)); R.drop()
        for b in (.50, .55, .60): wf.append(walk_forward(R, 275, dict(b=b), u)); R.drop()
    leads = [cid for cid, r in out.items() if any(r.get('minute_' + u, {}).get('label') == 'DEVELOPMENT_LEAD' for u in ('NIFTY', 'SENSEX'))]
    Q.atomic(HERE / 'results26.json', dict(status='PASS', cells=out, family_nulls=nulls, walk_forward=wf, leads=leads, regime_split=REGIME,
             rule='Same DEVELOPMENT_LEAD screen as round 25 (support, paired, continuous, drawdown, 2026, without best two days, delay and bad-fill arms).'))
    print('leads', leads); return out


if __name__ == '__main__': evaluate()

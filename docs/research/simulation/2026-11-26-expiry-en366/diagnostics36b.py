"""Versioned correction of diagnostics36.py (attempt 1 failed with KeyError 'j': native MG plans are raw
and pick their contract at submit time). The only change: EN372 resolves the contract with the
engine's own native picker (H29.original_pick at the 2,500 room), exactly as submit() does; events
with no contract are counted, not dropped.

EN366 forecast-to-fill waterfall and EN372 native feasibility. Run only after the score
(it reports money). Inputs are the frozen labels, dataset and native tapes; no strategy is fitted
here except the frozen V0 model refitted for EN372's complete-minute context."""
from collections import Counter, defaultdict
import json, math, sys
import numpy as np
import round36 as R
import actions36 as A
import labels36 as L
import dataset36 as D
import forecast36 as F

P = R.P; L4 = R.L4
OUT = R.HERE / 'diagnostics36.json'


def waterfall(und, H, population):
    data = D.get(und); dates = data['dates']; cal = set(dates[40:]); books = {t.day: t for t in R.minute_books()[und]}
    pol = f'H{H}'; rows = [r for r in data['rows'] if r['day'] in cal and r['x'] is not None and
                           (r['pop'] == 'EC2' if population == 'EC2' else (r['pop'] == 'GRID3' and 'ORIG2500' in r['tags']))]
    # prior-date base rate: mean realized adverse net of the same population on the 40 earlier dates
    prior = defaultdict(list)
    for r in data['rows']:
        if (r['pop'] == 'EC2') == (population == 'EC2') and (population == 'EC2' or 'ORIG2500' in r['tags']):
            prior[r['day']].append(r['labels'][pol]['adverse']['net'])
    out = {}
    for sc in ('ordinary', 'adverse'):
        agg = Counter(); fc = defaultdict(list); reasons = Counter(); days = defaultdict(float); funded_days = set()
        rng = np.random.default_rng(R.SEED); side = {d: (1 if rng.random() < .5 else -1) for d in sorted(cal)}
        for r in rows:
            z = r['labels'][pol][sc]; t = books[r['day']]; sp = L4.spec_of(t); agg['actions'] += 1
            ask = L4.ask_of(float(t.q[r['i'], r['j'], 3]))
            n = r['index'][str(H)]
            fc['velocity'].append(r['ecpred'].get(str(H))); fc['zero'].append(0.)
            k = dates.index(r['day']); pr = [v for d in dates[max(0, k - 40):k] for v in prior[d]]
            fc['base_rate'].append(float(np.mean(pr)) if pr else None); fc['realized'].append(z['net'])
            fc['fixed_call'].append(z['net'] if r['d'] == 1 else None); fc['random_side'].append(z['net'] if r['d'] == side[r['day']] else None)
            if z['c'] == 0: agg['not_filled'] += 1; continue
            funded_days.add(r['day']); days[r['day']] += z['net']
            agg['filled'] += 1; reasons[z['why']] += 1
            slip = (z['fp'] - ask) * sp.lot; move = ((z['xp'] or 0) - z['fp']) * sp.lot
            agg['entry_slippage'] += slip; agg['post_fill_move'] += move; agg['fees'] += z['fees']; agg['net'] += z['net']
            agg['index_move_signed'] += (r['d'] * n) if n is not None else 0.
            # excursions (explanation only): best and worst close bid while held
            fi, xi = z['fi'], z['xi'] or z['fi']; seg = t.q[fi:xi + 1, r['j'], 3]; seg = seg[np.isfinite(seg)]
            if len(seg):
                agg['mfe'] += (L4.bid_of(float(seg.max())) - z['fp']) * sp.lot; agg['mae'] += (L4.bid_of(float(seg.min())) - z['fp']) * sp.lot
                if L4.bid_of(float(seg.max())) <= z['fp']: agg['gone_before_fill'] += 1
        def err(name):
            v = [(p, y) for p, y in zip(fc[name], fc['realized']) if p is not None]
            return None if not v else dict(n=len(v), mean_pred=float(np.mean([a for a, b in v])), mean_real=float(np.mean([b for a, b in v])),
                                           rmse=float(np.sqrt(np.mean([(a - b) ** 2 for a, b in v]))))
        sub = lambda name: (lambda v: None if not v else dict(n=len(v), mean=float(np.mean(v)), total=float(np.sum(v))))([v for v in fc[name] if v is not None])
        out[sc] = dict(counts={k: (round(v, 2) if isinstance(v, float) else v) for k, v in agg.items()}, reasons=dict(reasons),
                       forecasts={k: err(k) for k in ('velocity', 'zero', 'base_rate')}, fixed_call=sub('fixed_call'), random_side=sub('random_side'),
                       funded_days=len(funded_days), calendar_days=len(cal), zero_trade_days=len(cal - funded_days),
                       best_two_days=sorted(days.values(), reverse=True)[:2])
    return out


def en366():
    res = {}
    for und in ('NIFTY', 'SENSEX'):
        for H in (2, 4, 8):
            for pop in ('EC2', 'GRID3'):
                cid = f'EN366:{(H.bit_length() - 2) * 2 + (1 if pop == "EC2" else 2):04}'
                res[f'{cid}|{und}'] = dict(H=H, population=pop, **waterfall(und, H, pop)); print('EN366', cid, und, flush=True)
    return res


def en372():
    """Native MG micro-events on the core dates: ages, availability, cap status, labels and the first
    later macro evaluation. Diagnostic only; no learner is fitted on two dates."""
    c = P.REG['REF34:MG']; out = {}
    for cohort in ('NIFTY', 'NIFTY_PARTIAL', 'SENSEX'):
        for t in R.native_books()[cohort]:
            s = P.F.settings(c, True)
            with P.scope(t, s, c): pm = P.S.planmap(t, c, s, 2500)
            for serv in (5, 15, 30):
                for lag in (2, 5):
                    key = f'{cohort}|{t.day}|{serv}|{lag}'; rows = []
                    nocontract = 0
                    for k, p in sorted(pm.items()):
                        if 'j' not in p:
                            q = R.E.H29.original_pick(t, k, p, 2500., 30000.)
                            if q is None: nocontract += 1; continue
                            p = dict(p, **q)
                        j = p['j']; ev = int(t.raw_seconds24[k]); dec = int(math.ceil(ev / serv) * serv) + lag; kd = dec - 33300
                        if not 0 <= kd < t.n: continue
                        cap = float(p['limit']); q = t.option_obs24[kd, j]; ask = L4.ask_of(float(q[3])) if np.isfinite(q[3]) and q[3] > 0 else None
                        lab = {}
                        for h in (120, 240):
                            kk = kd + h; v = t.option_obs24[kk, j, 3] if kk < t.n else np.nan
                            lab[str(h)] = None if not np.isfinite(v) or ask is None else float(L4.bid_of(float(v)) - L4.bid_of(float(q[3])))
                        macro = (ev // 60 + 1) * 60 + 1 + lag - 33300
                        mq = t.option_obs24[macro, j, 3] if macro < t.n else np.nan
                        rows.append(dict(event_s=ev, decision_s=dec, delay=dec - ev, ages=dict(x=float(t.xage24[k]), f=float(t.fage24[k]), q=float(t.qage24[k, j])),
                                         cap_ok_at_event=bool(np.isfinite(t.option_obs24[k, j, 3]) and L4.ask_of(float(t.option_obs24[k, j, 3])) <= cap),
                                         cap_ok_at_service=None if ask is None else bool(ask <= cap), data_absent=ask is None,
                                         labels=lab, macro_ask=None if not np.isfinite(mq) else float(L4.ask_of(float(mq))),
                                         macro_cap_ok=None if not np.isfinite(mq) else bool(L4.ask_of(float(mq)) <= cap)))
                    out[key] = dict(events=len(rows), rows=rows,
                                    lost_to_latency=sum(r['cap_ok_at_event'] and r['cap_ok_at_service'] is False for r in rows),
                                    data_absent=sum(r['data_absent'] for r in rows), no_contract=nocontract)
            print('EN372', cohort, t.day, flush=True)
    return dict(verdict='INSUFFICIENT_NATIVE_TRAINING', native_dates=sum(len(b) for b in R.native_books().values()), sessions=out)


if __name__ == '__main__':
    R.atomic(OUT, R.clean(dict(EN366=en366(), EN372=en372())))
    print('DIAGNOSTICS36 written', flush=True)

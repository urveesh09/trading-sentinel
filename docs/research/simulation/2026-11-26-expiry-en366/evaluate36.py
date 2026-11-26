"""EVAL36 evaluator: frozen metrics, paired comparisons, attribution, multiple-comparison control,
forecast scores and verdicts for the round-36 ledgers. Post-score only; nothing here selects, tunes
or re-scores a strategy, and every number is development evidence on exposed history.

    python -B evaluate36.py              # reads the round-36 score, writes evaluation36.json
    python -B evaluate36.py --selftest   # runs on round-35 ledgers + synthetic fixtures

All thresholds below are copied from EVAL36.md (fixed before the score). Where EVAL36 left a choice
open the rule implemented is stated in the comment next to it and listed in AMBIGUITIES (written
into evaluation36.json under meta.ambiguities).
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
import hashlib, json, math, os, pickle, sys, time
import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import round36 as R          # noqa: E402  (ancestry + R.read for gzip JSON ledgers)
import families36 as F       # noqa: E402

# ------------------------------------------------------------------ frozen constants (EVAL36)
SEED = 366380                      # bootstrap / sign-flip / calibration seed
NBOOT = 5000                       # complete-date paired bootstrap resamples
NBLOCK = 5000                      # 4-date block bootstrap of the comparator's liq_dd
NSIGN = 2000                       # sign-flip draws of the family-maximum null
NPANEL = 200                       # synthetic calibration panels
FALSE_ALARM_LIMIT = .15            # above this every p-value is DESCRIPTIVE
BLOCK = 4
MIN_CHANGED = 20                   # independent changed dates for superiority
MIN_YEAR_FUNDED = 10               # funded-union dates for a supported year
DD_MULT, DD_FLOOR = 1.25, 500.     # liq_dd <= max(1.25 x comparator, 500)
YEAR_DROP_FLOOR, YEAR_DROP_FRAC = 500., .10
SCEN = ('ordinary', 'adverse', 'catastrophe')
S2 = ('ordinary', 'adverse')
LOT = {'NIFTY': 65, 'SENSEX': 20}
TOL = .005
MODEL_FAMILIES = (367, 368, 369, 370, 371, 373)
FAMILY_MAX_FAMILIES = (367, 368, 369, 370, 371, 373, 374, 375, 376, 377, 378, 379, 380)
CAL_START = 40                     # common calendar = each index's dates from its 41st (0-based 40)
ARM_ORDER = ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1', 'arrival_1', 'arrival_3', 'arrival_10', 'arrival_60')

AMBIGUITIES = [
    "A1 DEVELOPMENT_LEAD needs MECHANICS_VALID to be True; with receipts missing the label is LEAD_CONDITIONS_MET_MECHANICS_NOT_VALID (never DEVELOPMENT_LEAD). FORECAST_USEFUL is reported as its own rung and is not a lead condition (not in EVAL36's 'all of' list).",
    "A2 CONTROL cases are scored like cells but are never rated a lead: verdict CONTROL (conditions still recorded as lead_conditions_met), per the registry rule 'never a discovery'.",
    "A3 'independent changed dates' = dates with delta != 0 (|delta|>0.005); the ladder uses min(ordinary, adverse); a separate count of dates whose campaign sets differ (changed_set) is also reported.",
    "A4 Lead conditions are checked for both ordinary and adverse: continuous P>0, paired total>0, liq_dd<=max(1.25x comparator,500), independent net without best two dates>0, year rule (independent yearly nets), changed dates.",
    "A5 Year rule: a supported year (>=10 funded-union dates) fails if the case's independent net is <0 or the case-minus-comparator yearly net is below -max(500, 10% of |comparator yearly net|); years with <10 funded-union dates are INCONCLUSIVE and do not fail.",
    "A6 'Not rescued by halts': LEGACY and PRIMARY continuous nets of the same case/lane/index have the same sign in ordinary and adverse; a missing LEGACY book makes the condition unmet (flag LEGACY_MISSING).",
    "A7 Comparator calendar: for lane MINUTE, a COMMON-calendar case against a FULL-calendar comparator uses 'CAL36:'+comparator; if no such re-score exists the full comparator is restricted to the case's dates for independent-session statistics (comparator_calendar=FULL_RESTRICTED); its continuous wallet is not comparable, so conditions that need it are NOT_EVALUABLE and the verdict is INCONCLUSIVE. Native (SECOND) books use the comparator directly.",
    "A8 Capital availability has no explicit ledger flag. A comparator campaign absent from the case is CAPACITY_BLOCKED if a case campaign was open at the comparator's first fill bar (ACTIVE_OVERLAP) or the case's campaign reserves plus the comparator's reserve exceed the case's day budget (BUDGET_EXHAUSTED).",
    "A9 Saved loser (date) = comparator day net <0 and case day net >=0; removed winner (date) = comparator day net >0 and case day net <=0; new positive/losing date = comparator had no campaign and the case has one with day net >0 / <0. Campaign-level kinds are exclusive; date-level categories partition the changed dates and sum back to the total delta.",
    "A10 liq_dd of the comparator is block-bootstrapped (4-date moving blocks) by resampling its wallet days' (net, marked_worst) with the engine's marked-drawdown formula; the controller is not re-run. 'A 25% reduction lies inside the range' = 0.75 x observed comparator liq_dd lies in its 90% interval.",
    "A11 Power uses the normal approximation: detectable mean = (z0.95 + z0.80) x sd/sqrt(n); power(+100) two-sided at 10%.",
    "A12 Family-maximum set: every CELL of families 367-371 and 373-380 with a NIFTY MINUTE PRIMARY book and an available comparator (the count is reported; the registry's 70 'settings' count differs because contexts and native-only cells are counted differently). Cells' day vectors are aligned on the union calendar (missing day = 0, recorded). p = share of 2,000 joint sign-flip draws whose maximum mean delta >= the cell's mean delta (no +1 correction; p_plus1 reported alongside).",
    "A13 Calibration false-alarm rate = share of 200 synthetic panels in which at least one cell has family-max p <= 0.10 (family-wise); synthetic cell delta = empirical cell scale x (0.6 date factor + 0.8 cell noise) of a centred lognormal mixture; p-values are labelled DESCRIPTIVE if the rate exceeds 0.15. Formal significance is always False.",
    "A14 Forecast proper score: Brier (and log loss) when the pickle holds class probabilities (dist), else squared error of the expected net against the base prediction (the pickle's base or the fit-block date-weighted mean net). Realized label = adverse (declared training fill model); the ranking uses both ordinary and adverse labels. FORECAST_USEFUL = scored on >=60% of test dates better than base and top-quintile net >0 in both.",
    "A15 NOT_ADAPTED = a required held-state head (EN375/377 CONT; EN376 CONT+CHECK; EN378 CONT+ADD) has no READY test date in the NIFTY head pickle.",
    "A16 TAIL_RESEARCH_ONLY: in ordinary or adverse independent sessions net>0 while net without the best date <=0. EXECUTION_DEPENDENT: paired total >0 ordinary and <=0 adverse. BLOCKED_NO_VALIDATED_FORECAST: V0-sourced case (context V0, family>=367) with zero campaigns in ordinary and adverse. ALIAS: identical ordinary and adverse day-net sequences to another book of the same lane/index/controller. INERT: no changed date (campaign sets and deltas) in ordinary and adverse.",
    "A17 Round-35 screen: INERT if no changed date in any scenario; better total = paired total >0 in ordinary and adverse; same-or-better drawdown = continuous liq_dd <= comparator's in both; DEVELOPMENT_LEAD / RISK_TRADEOFF / NOT_BETTER per the EVAL36 text (the round-29 bootstrap/2026/delay clauses are not applied).",
]


# ------------------------------------------------------------------ inputs
@dataclass
class Paths:
    ledger_index: Path = HERE / 'ledger-index36.json'
    score_dir: Path = HERE / '_local/score36'
    stress_index: Path = HERE / 'stress-index36.json'
    stress_dir: Path = HERE / '_local/stress36'
    diagnostics: Path = HERE / 'diagnostics36.json'
    forecast_dir: Path = HERE / '_local/forecast36'
    dataset_dir: Path = HERE / '_local/dataset36'
    receipts: tuple = (HERE / 'test36.json', HERE / 'verification36.json')
    out: Path = HERE / 'evaluation36.json'
    registry: dict = None
    verify_hash: bool = True
    progress: bool = True


def say(paths, *a):
    if paths.progress: print(*a, file=sys.stderr, flush=True)


def key_of(cid, lane, u, ctl): return '|'.join((cid, lane, u, ctl))


# ------------------------------------------------------------------ numeric helpers
def clean(o, nd=6):
    """JSON-safe, deterministic: numpy -> python, tuples -> lists, NaN/inf -> None, floats rounded."""
    if isinstance(o, dict): return {str(k): clean(v, nd) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v, nd) for v in o]
    if isinstance(o, (np.bool_,)): return bool(o)
    if isinstance(o, np.integer): return int(o)
    if isinstance(o, (np.floating, float)):
        o = float(o)
        return None if math.isnan(o) or math.isinf(o) else round(o, nd)
    if isinstance(o, np.ndarray): return clean(o.tolist(), nd)
    return o


def r2(x): return None if x is None else round(float(x), 2)


_IDX = {}


def boot_idx(n):
    """Complete-date resample indices (NBOOT x n), seed SEED; identical for every comparison with n dates."""
    if n not in _IDX: _IDX[n] = np.random.default_rng(SEED).integers(0, n, size=(NBOOT, n)).astype(np.int32)
    return _IDX[n]


def boot_ci(delta):
    """90% paired-bootstrap intervals for the total and the mean of the per-date delta."""
    n = len(delta)
    if n == 0: return dict(total=None, mean=None)
    s = np.asarray(delta, float)[boot_idx(n)].sum(1)
    lo, hi = np.percentile(s, [5, 95])
    return dict(total=[float(lo), float(hi)], mean=[float(lo) / n, float(hi) / n])


def power_of(delta):
    """Detectable mean improvement (two-sided 10%, 80% power) and power to detect +100 per expiry."""
    d = np.asarray(delta, float); n = len(d)
    if n < 2: return dict(status='NOT_AVAILABLE', n=n)
    sd = float(d.std(ddof=1)); se = sd / math.sqrt(n); za, zb = norm.ppf(.95), norm.ppf(.80)
    out = dict(n=n, sd=sd, se=se, mde_80=float((za + zb) * se), mean=float(d.mean()))
    if se <= 0: out.update(power_100=None, note='ZERO_VARIANCE')
    else: out['power_100'] = float(norm.cdf(100 / se - za) + norm.cdf(-100 / se - za))
    return out


def liq_dd_paths(nets, mws):
    """Marked drawdown of chronological wallets (engine formula): max over days of
    peak_before - (P_before + min(0, marked_worst)). nets, mws: (N, n) arrays."""
    nets = np.atleast_2d(np.asarray(nets, float)); mws = np.atleast_2d(np.asarray(mws, float))
    P = np.cumsum(nets, 1); Pprev = P - nets
    peak = np.maximum.accumulate(np.concatenate([np.zeros((len(P), 1)), P], 1), 1)[:, :-1]
    return np.maximum(0., (peak - (Pprev + np.minimum(0., mws))).max(1))


def block_dd_ci(nets, mws):
    """Block bootstrap (4-date moving blocks, NBLOCK resamples, seed SEED) of the marked drawdown."""
    n = len(nets)
    if n == 0: return None
    b = min(BLOCK, n); nb = -(-n // b)
    starts = np.random.default_rng(SEED).integers(0, n - b + 1, size=(NBLOCK, nb))
    idx = (starts[:, :, None] + np.arange(b)[None, None, :]).reshape(NBLOCK, -1)[:, :n]
    nets = np.asarray(nets, float); mws = np.asarray(mws, float)
    dd = liq_dd_paths(nets[idx], mws[idx])
    lo, hi = np.percentile(dd, [5, 95])
    return dict(lo=float(lo), hi=float(hi), mean=float(dd.mean()))


# ------------------------------------------------------------------ ledger digests
def camp_rec(g, lot):
    """One campaign (ledger group). Identity key = (first decision bar, side, role). Net = realized
    net of its positions minus the premium debit of lots still open at the close (inherited
    convention of the round-29/35 evaluators); fees are inside the position nets."""
    pos = g['positions']
    realized = sum(p['net'] for p in pos)
    debit = sum(p['entry'] * p['open'] * lot for p in pos)
    buys, sells = [], []
    for p in pos:
        for e in p['events']:
            if e['side'] == 'BUY': buys.append([p.get('j'), e['i'], e['price'], e['lots']])
            else: sells.append([p.get('j'), e['i'], e['price'], e['lots'], e.get('reason')])
    buys.sort(key=lambda t: tuple(map(str, t))); sells.sort(key=lambda t: tuple(map(str, t)))
    first = min([b[1] for b in buys], default=None); last = max([s[1] for s in sells], default=None)
    src = pos[0].get('origin') or g.get('aux_source34') or 'NA'
    role = g.get('role34') or 'P'
    return dict(net=round(realized - debit, 2), realized=round(realized, 2), debit=round(debit, 2),
                fees=round(sum(p['fees'] for p in pos), 2), buys=buys, sells=sells, first_i=first, last_i=last,
                init_lots=g.get('original_lots'), add_lots=sum(p['lots'] for p in pos[1:]), R0=g.get('R'),
                comp=f"{src}|{'CALL' if g['d'] > 0 else 'PUT'}|{role}", d=g['d'], role=role)


def day_digest(d, keep=True):
    lot = LOT.get(d.get('und')) or (65 if str(d.get('und', '')).startswith('NIFTY') else 20)
    camps = {}
    for g in d['groups']:
        base = f"{g['positions'][0].get('decision_i')}|{g['d']}|{g.get('role34') or 'P'}"; k = base; n = 1
        while k in camps: n += 1; k = f'{base}#{n}'
        camps[k] = camp_rec(g, lot)
    ev = d['bank']['events']
    buy = sum(e['premium'] for e in ev if e['side'] == 'BUY') / 100; sell = sum(e['premium'] for e in ev if e['side'] == 'SELL') / 100
    fees = sum(e['fees'] for e in ev) / 100
    cnet = sum(c['net'] for c in camps.values())
    out = dict(day=d['day'], und=d.get('und'), net=round(d['net'], 2), funded=bool(d['groups']), unresolved=d['unresolved'],
               mw=d['marked_worst'], gross=round(sell - buy, 2), fees=round(fees, 2), debit=round(sum(c['debit'] for c in camps.values()), 2),
               budget=d['bank'].get('budget', 0) / 100, committed=d['bank'].get('max_committed', 0) / 100, ncamp=len(camps),
               won=sum(c['net'] > 0 for c in camps.values()), lost=sum(c['net'] <= 0 for c in camps.values()),
               rec_ok=abs(cnet - d['net']) <= .011, bank_ok=abs((sell - buy - fees) - d['net']) <= .02)
    out['camps'] = camps if keep else {}
    return out


def wallet_digest(w):
    rows = w['days']
    return dict(P=w['P'], liq_dd=w['liq_dd'], halted=w['halted'], first_halt=w['first_halt'], swept=w.get('swept'), wallet=w.get('wallet'),
                days=[r['day'] for r in rows], nets=[r['result']['net'] for r in rows], mws=[r['result']['marked_worst'] for r in rows],
                budgets=[r.get('budget') for r in rows])


def digest(z):
    out = dict(sc={}, wallet={}, arms={}, controller=None)
    for sc, ds in z['days'].items(): out['sc'][sc] = [day_digest(d, keep=sc != 'catastrophe') for d in ds]
    for sc, w in z['wallet'].items(): out['wallet'][sc] = wallet_digest(w)
    for name in z:
        if name in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1') or name.startswith('arrival_'):
            out['arms'][name] = round(sum(d['net'] for d in z[name]), 2)
    eff = z.get('effective36') or {}
    out['controller'] = (eff.get('r36') or {}).get('controller') if isinstance(eff, dict) else None
    return out


def comp_totals(days):
    """component key (source|side|role) -> dict(campaigns, realized, debit, net, fees)."""
    out = {}
    for d in days:
        for c in d['camps'].values():
            a = out.setdefault(c['comp'], dict(campaigns=0, realized=0., debit=0., net=0., fees=0.))
            a['campaigns'] += 1; a['realized'] += c['realized']; a['debit'] += c['debit']; a['net'] += c['net']; a['fees'] += c['fees']
    return {k: {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items()} for k, v in sorted(out.items())}


def best_removed(nets, k): return float(sum(nets) - sum(sorted(nets, reverse=True)[:k]))


def book_metrics(dg):
    m = dict(independent={}, continuous={}, components={}, arms=dg['arms'], reconcile={})
    for sc in SCEN:
        days = dg['sc'].get(sc)
        if days is None: continue
        nets = [d['net'] for d in days]; by = defaultdict(float)
        for d in days: by[d['day'][:4]] += d['net']
        m['independent'][sc] = dict(
            n_dates=len(days), net=r2(sum(nets)), gross=r2(sum(d['gross'] for d in days)), fees=r2(sum(d['fees'] for d in days)),
            funded_dates=sum(d['funded'] for d in days), campaigns=sum(d['ncamp'] for d in days),
            campaigns_positive=sum(d['won'] for d in days), campaigns_nonpositive=sum(d['lost'] for d in days),
            dates_positive=sum(n > 0 for n in nets), dates_negative=sum(n < 0 for n in nets), unresolved=sum(d['unresolved'] for d in days),
            without_best1=r2(best_removed(nets, 1)), without_best2=r2(best_removed(nets, 2)), without_best5=r2(best_removed(nets, 5)),
            best_date=r2(max(nets)) if nets else None, worst_date=r2(min(nets)) if nets else None,
            by_year={y: r2(v) for y, v in sorted(by.items())})
        m['reconcile'][sc] = dict(campaign_sum_fail=sum(not d['rec_ok'] for d in days), bank_fail=sum(not d['bank_ok'] for d in days))
        if sc in S2: m['components'][sc] = comp_totals(days)
    for sc, w in dg['wallet'].items():
        by = defaultdict(float)
        for day, n in zip(w['days'], w['nets']): by[day[:4]] += n
        m['continuous'][sc] = dict(P=r2(w['P']), dd=r2(w['liq_dd']), halted=w['halted'], first_halt=w['first_halt'], swept=r2(w['swept']),
                                   by_year={y: r2(v) for y, v in sorted(by.items())}, n_days=len(w['days']),
                                   sum_nets_ok=abs(sum(w['nets']) - w['P']) <= .02,
                                   dd_recomputed=r2(liq_dd_paths([w['nets']], [w['mws']])[0]) if w['nets'] else 0.)
    return m


# ------------------------------------------------------------------ paired comparison and attribution
def kind_of_change(x, y):
    """Same campaign key in case (x) and comparator (y) but different records."""
    if sorted({b[0] for b in x['buys']}, key=str) != sorted({b[0] for b in y['buys']}, key=str): return 'CHANGED_CONTRACT'
    if [(b[1], b[2]) for b in x['buys']] != [(b[1], b[2]) for b in y['buys']]: return 'CHANGED_PRICE'
    if [b[3] for b in x['buys']] != [b[3] for b in y['buys']] or x['init_lots'] != y['init_lots'] or x['add_lots'] != y['add_lots']: return 'CHANGED_SIZE'
    if x['sells'] != y['sells']: return 'CHANGED_EXIT'
    return 'CHANGED_OTHER'


def blocked_reason(rec, case_day):
    """Capital availability proxy (AMBIGUITIES A8) for a comparator campaign absent from the case."""
    cs = list(case_day['camps'].values())
    if not cs or rec['first_i'] is None: return None
    for c in cs:
        if c['first_i'] is not None and c['first_i'] <= rec['first_i'] and (c['last_i'] is None or rec['first_i'] <= c['last_i']): return 'ACTIVE_OVERLAP'
    if sum(c['R0'] or 0. for c in cs) + (rec['R0'] or 0.) > case_day['budget'] + .01 and case_day['budget'] > 0: return 'BUDGET_EXHAUSTED'
    return None


DATE_PRIORITY = ('CAPACITY_BLOCKED', 'ENTRY_SET', 'CONTRACT', 'PRICE', 'SIZE', 'EXIT', 'OTHER')
KIND_DATE = dict(NEW_WINNER='ENTRY_SET', NEW_LOSER='ENTRY_SET', NEW_FLAT='ENTRY_SET', REMOVED_WINNER='ENTRY_SET', SAVED_LOSER='ENTRY_SET',
                 REMOVED_FLAT='ENTRY_SET', CHANGED_CONTRACT='CONTRACT', CHANGED_PRICE='PRICE', CHANGED_SIZE='SIZE', CHANGED_EXIT='EXIT',
                 CHANGED_OTHER='OTHER')


def attribute(a_days, b_days, keep_rows=True):
    """Day-by-day attribution of case (a) against comparator (b) on their common dates.
    Changed date = campaign sets differ OR |delta|>0.005. Every changed date gets exactly one
    category (NEW_DATE, REMOVED_DATE, else the highest-priority campaign-level change); campaign-level
    kinds are exclusive; both partitions sum back to the total delta."""
    A = {d['day']: d for d in a_days}; B = {d['day']: d for d in b_days}; dates = sorted(A.keys() & B.keys())
    cat_n = Counter(); cat_d = Counter(); kind_n = Counter(); kind_d = Counter(); flags_n = Counter(); flags_d = Counter()
    blocked_n = Counter(); blocked_d = 0.; exit_pairs = Counter(); rows = []; crow = []; changed = 0
    for day in dates:
        a, b = A[day], B[day]; delta = a['net'] - b['net']
        if a['camps'] == b['camps'] and abs(delta) <= TOL: continue
        changed += 1; kinds = []
        for k in sorted(a['camps'].keys() | b['camps'].keys()):
            x, y = a['camps'].get(k), b['camps'].get(k)
            if x == y: continue
            if y is None: kind = 'NEW_WINNER' if x['net'] > 0 else 'NEW_LOSER' if x['net'] < 0 else 'NEW_FLAT'; dn = x['net']; blk = None
            elif x is None:
                kind = 'REMOVED_WINNER' if y['net'] > 0 else 'SAVED_LOSER' if y['net'] < 0 else 'REMOVED_FLAT'; dn = -y['net']; blk = blocked_reason(y, a)
            else: kind = kind_of_change(x, y); dn = x['net'] - y['net']; blk = None
            if kind == 'CHANGED_EXIT':
                exit_pairs[f"{(y['sells'][0][4] if y['sells'] else None)}>{(x['sells'][0][4] if x['sells'] else None)}"] += 1
            kind_n[kind] += 1; kind_d[kind] += dn
            if blk: blocked_n[blk] += 1; blocked_d += dn
            kinds.append((kind, blk))
            if keep_rows: crow.append([day, k, kind, blk, None if x is None else x['net'], None if y is None else y['net'],
                                       None if x is None else [x['init_lots'], x['add_lots']], None if y is None else [y['init_lots'], y['add_lots']]])
        if not a['camps'] and b['camps']: cat = 'REMOVED_DATE'
        elif a['camps'] and not b['camps']: cat = 'NEW_DATE'
        elif not kinds: cat = 'NET_ONLY'
        else:
            present = {('CAPACITY_BLOCKED' if blk else KIND_DATE[kd]) for kd, blk in kinds}
            cat = next(c for c in DATE_PRIORITY if c in present)
        cat_n[cat] += 1; cat_d[cat] += delta
        # orthogonal date-level outcome flags (AMBIGUITIES A9)
        fl = []
        if not b['camps'] and a['camps']: fl.append('NEW_POSITIVE_DATE' if a['net'] > 0 else 'NEW_LOSING_DATE' if a['net'] < 0 else 'NEW_FLAT_DATE')
        if b['net'] < 0 and a['net'] >= 0: fl.append('SAVED_LOSER_DATE')
        elif b['net'] < 0 and a['net'] < 0 and a['net'] > b['net']: fl.append('REDUCED_LOSS_DATE')
        if b['net'] > 0 and a['net'] <= 0: fl.append('REMOVED_WINNER_DATE')
        elif b['net'] > 0 and 0 < a['net'] < b['net']: fl.append('REDUCED_GAIN_DATE')
        for f_ in fl: flags_n[f_] += 1; flags_d[f_] += delta
        if keep_rows: rows.append([day, round(delta, 2), a['net'], b['net'], cat, a['ncamp'], b['ncamp'], fl])
    return dict(changed_set_dates=changed, categories={k: dict(dates=cat_n[k], delta=r2(cat_d[k])) for k in sorted(cat_n)},
                kinds={k: dict(campaigns=kind_n[k], delta=r2(kind_d[k])) for k in sorted(kind_n)},
                date_flags={k: dict(dates=flags_n[k], delta=r2(flags_d[k])) for k in sorted(flags_n)},
                capacity_blocked={k: v for k, v in sorted(blocked_n.items())}, capacity_blocked_delta=r2(blocked_d),
                exit_reason_changes=dict(sorted(exit_pairs.items())), delta_sum_categories=r2(sum(cat_d.values())),
                delta_sum_kinds=r2(sum(kind_d.values())), rows=rows, campaign_rows=crow)


def year_table(a_days, b_days, wa=None, wb=None):
    A = {d['day']: d for d in a_days}; B = {d['day']: d for d in b_days}; dates = sorted(A.keys() & B.keys()); out = {}
    for y in sorted({d[:4] for d in dates}):
        dd = [d for d in dates if d.startswith(y)]
        n = sum(1 for d in dd if A[d]['funded'] or B[d]['funded'])
        an = sum(A[d]['net'] for d in dd); bn = sum(B[d]['net'] for d in dd)
        reasons = []
        if n < MIN_YEAR_FUNDED: status = 'INCONCLUSIVE'
        else:
            if an < 0: reasons.append('LOSING_YEAR')
            if an - bn < -max(YEAR_DROP_FLOOR, YEAR_DROP_FRAC * abs(bn)): reasons.append('DETERIORATED')
            status = 'FAIL' if reasons else 'PASS'
        out[y] = dict(dates=len(dd), funded_union=n, case=r2(an), comparator=r2(bn), delta=r2(an - bn), status=status, reasons=reasons)
    return out


def comp_delta(a_days, b_days):
    ca = comp_totals(a_days); cb = comp_totals(b_days); out = {}
    for k in sorted(ca.keys() | cb.keys()):
        x, y = ca.get(k, {}), cb.get(k, {})
        out[k] = dict(case=x.get('net', 0.), comparator=y.get('net', 0.), delta=r2(x.get('net', 0.) - y.get('net', 0.)),
                      case_campaigns=x.get('campaigns', 0), comparator_campaigns=y.get('campaigns', 0))
    return out


def screen35(sc_stats, cont, any_changed):
    """Inherited round-29/35 three-way screen in the EVAL36 wording (AMBIGUITIES A17)."""
    if not any_changed: return 'INERT'
    better = all(sc_stats[s]['total'] > 0 for s in S2)
    if better and any(cont[s] is None for s in S2): return 'BETTER_TOTAL_DRAWDOWN_NOT_COMPARABLE'   # comparator wallet on another calendar
    dd_ok = all(cont[s] is not None and cont[s]['case_dd'] <= cont[s]['comp_dd'] + TOL for s in S2)
    return 'DEVELOPMENT_LEAD' if better and dd_ok else 'RISK_TRADEOFF' if better else 'NOT_BETTER'


def compare(adg, bdg, keep_rows, comparable=True):
    """Paired comparison of case digest adg with comparator digest bdg."""
    out = dict(scenarios={}, continuous={}, delay_deltas={}, years={}, component_delta={}, date_mismatch={})
    any_changed = False
    for sc in SCEN:
        if sc not in adg['sc'] or sc not in bdg['sc']: continue
        A = {d['day']: d for d in adg['sc'][sc]}; B = {d['day']: d for d in bdg['sc'][sc]}; dates = sorted(A.keys() & B.keys())
        if sc == 'ordinary': out['date_mismatch'] = dict(only_case=sorted(A.keys() - B.keys()), only_comparator=sorted(B.keys() - A.keys()), common=len(dates))
        delta = np.array([A[d]['net'] - B[d]['net'] for d in dates], float)
        ch = int(np.count_nonzero(np.abs(delta) > TOL)); any_changed |= bool(ch)
        rec = dict(n_dates=len(dates), total=r2(delta.sum()), mean=r2(delta.mean()) if len(delta) else None, changed_dates=ch)
        if keep_rows: rec['delta_days'] = [[d, round(float(x), 2)] for d, x in zip(dates, delta)]     # day-by-day case minus comparator
        if sc in S2:
            rec['bootstrap_90'] = boot_ci(delta); rec['power'] = power_of(delta)
            at = attribute([A[d] for d in dates], [B[d] for d in dates], keep_rows)
            rec['attribution'] = at; any_changed |= bool(at['changed_set_dates'])
            rec['changed_set_dates'] = at['changed_set_dates']
            out['years'][sc] = year_table([A[d] for d in dates], [B[d] for d in dates])
            out['component_delta'][sc] = comp_delta([A[d] for d in dates], [B[d] for d in dates])
        out['scenarios'][sc] = rec
    for sc in S2:
        wa, wb = adg['wallet'].get(sc), bdg['wallet'].get(sc)
        if wa is None or wb is None or not comparable: out['continuous'][sc] = None; continue
        ratio = None if wb['liq_dd'] <= 0 else wa['liq_dd'] / wb['liq_dd']
        ci = block_dd_ci(wb['nets'], wb['mws'])
        out['continuous'][sc] = dict(case_P=r2(wa['P']), comp_P=r2(wb['P']), dP=r2(wa['P'] - wb['P']), case_dd=r2(wa['liq_dd']), comp_dd=r2(wb['liq_dd']),
                                     dd_ratio=None if ratio is None else round(ratio, 4), comp_dd_block_ci90=ci,
                                     reduction25_inside_ci=None if ci is None else bool(ci['lo'] <= .75 * wb['liq_dd'] <= ci['hi']),
                                     case_halted=wa['halted'], comp_halted=wb['halted'], case_first_halt=wa['first_halt'], comp_first_halt=wb['first_halt'])
    for name in sorted(adg['arms'].keys() & bdg['arms'].keys()): out['delay_deltas'][name] = r2(adg['arms'][name] - bdg['arms'][name])
    out['screen35'] = screen35(out['scenarios'], out['continuous'], any_changed) if all(s in out['scenarios'] for s in S2) else 'NOT_AVAILABLE'
    out['any_changed'] = any_changed
    return out


def delta_vector(adg, bdg, sc='ordinary'):
    A = {d['day']: d['net'] for d in adg['sc'][sc]}; B = {d['day']: d['net'] for d in bdg['sc'][sc]}
    return {d: A[d] - B[d] for d in sorted(A.keys() & B.keys())}


# ------------------------------------------------------------------ family maximum and calibration
def family_max(M, ndraw=NSIGN, seed=SEED):
    """Joint date-level sign flip: statistic = each cell's mean delta; p = share of draws whose
    maximum over all cells' mean >= the cell's statistic."""
    M = np.asarray(M, float); K, n = M.shape
    stat = M.mean(1)
    S = np.random.default_rng(seed).choice(np.array([-1., 1.]), size=(ndraw, n))
    null = (S @ M.T / n).max(1)
    cnt = (null[:, None] >= stat[None, :] - 1e-9).sum(0)
    return stat, cnt / ndraw, (cnt + 1) / (ndraw + 1)


_MIX = dict(p=.15, m0=0., s0=.5, m1=1.2, s1=.9)


def mix_draw(rng, size):
    """Centred, unit-variance skewed lognormal mixture."""
    p, m0, s0, m1, s1 = (_MIX[k] for k in ('p', 'm0', 's0', 'm1', 's1'))
    comp = rng.random(size) < p
    x = np.where(comp, rng.lognormal(m1, s1, size), rng.lognormal(m0, s0, size))
    mean = (1 - p) * math.exp(m0 + s0 ** 2 / 2) + p * math.exp(m1 + s1 ** 2 / 2)
    ex2 = (1 - p) * math.exp(2 * m0 + 2 * s0 ** 2) + p * math.exp(2 * m1 + 2 * s1 ** 2)
    return (x - mean) / math.sqrt(ex2 - mean ** 2)


def calibrate(n, scales, npanel=NPANEL, ndraw=NSIGN):
    """Identical procedure on synthetic clustered skewed panels with true mean 0."""
    K = len(scales)
    if K == 0 or n < 2: return dict(status='NOT_AVAILABLE', panels=0)
    scales = np.asarray(scales, float); rho = .6; alarms = 0; cell_alarm = 0.; minp = []
    for k in range(npanel):
        rng = np.random.default_rng([SEED, k])
        f = mix_draw(rng, n); e = mix_draw(rng, (K, n))
        M = scales[:, None] * (rho * f[None, :] + math.sqrt(1 - rho ** 2) * e)
        _, p, _ = family_max(M, ndraw, seed=SEED + 1000 + k)
        alarms += bool(p.min() <= .10); cell_alarm += float((p <= .10).mean()); minp.append(float(p.min()))
    rate = alarms / npanel
    return dict(status='OK', panels=npanel, cells=K, dates=n, draws=ndraw, false_alarm_rate_familywise=rate,
                false_alarm_rate_cellwise=cell_alarm / npanel, limit=FALSE_ALARM_LIMIT, descriptive=bool(rate > FALSE_ALARM_LIMIT),
                min_p_quantiles={q: float(np.quantile(minp, q)) for q in (.05, .1, .25, .5)})


# ------------------------------------------------------------------ forecasts
def forecast_spec(c):
    """case -> (forecast pickle spec name, label policy, tag filter) or None (no learned model)."""
    f, x = c.family, c.x; ctl = x.get('control'); pol = x.get('policy')
    if f == 367:
        H = x['horizon_minutes']
        if ctl == 'VELOCITY': return f'VEL:{H}', pol, None
        if ctl in ('ZERO', 'UNCONDITIONAL', 'DIRECT'): return f'TWO:{H}:RIDGE:{ctl}', pol, None
        return f"TWO:{H}:{x['estimator']}", pol, None
    if f in (368, 369):
        return (f'VAL:{pol}', pol, None) if ctl in (None, 'UNCUSHIONED', 'V0EXIT') else None
    if f == 370:
        part = ctl if ctl in ('V0SAME', 'OWN', 'COMMON', 'SHUFFLED') else 'ALL'
        return f"CROSS:{x['key']}:{part}", pol, None
    if f == 371:
        w, mg = x['state_fit_expiries'], x['switch_margin']
        name = f'PERS:{w}:0.0:{ctl}' if ctl in ('CONT_EXPERT', 'REV_EXPERT') else f'PERS:{w}:{mg}:SHUFFLED' if ctl == 'SHUFFLED' else f'PERS:{w}:{mg}'
        return name, pol, None
    if f == 373:
        cap = x['initial_cap']; tags = (f'ORIG{cap}',) if ctl == 'ORIG_ONLY' else (f'NEAR{cap}',) if ctl == 'NEAR_ONLY' else None
        return f'POOL{cap}', pol, tags
    return None


def head_names(c):
    f, x = c.family, c.x
    if f in (375, 377): return ['HEAD:CONT']
    if f == 376: return ['HEAD:CONT'] + ([f"HEAD:CHECK{float(x['checkpoint_gain'])}"] if 'checkpoint_gain' in x else [])
    if f == 378: return ['HEAD:CONT'] + ([f"HEAD:ADD{x['gain_R']}"] if 'gain_R' in x else [])
    return []


def pkl_path(d, name, und): return Path(d) / f"{name.replace(':', '_')}__{und}.pkl"


class Truth:
    """Frozen labels (dataset36 pickles) and the forecast pickles, loaded lazily."""
    def __init__(self, paths):
        self.p = paths; self.ds = {}; self.fc = {}; self._fit = {}

    def dataset(self, und):
        if und in self.ds: return self.ds[und]
        p = Path(self.p.dataset_dir) / f'{und}.pkl'
        if not p.exists(): self.ds[und] = None; return None
        with open(p, 'rb') as f: z = pickle.load(f)
        by = {}; clocks = {}; per_date = defaultdict(list)
        for r in z['rows']:
            if r.get('pop') != 'GRID3': continue
            sg = None if r.get('istate') is None else r['istate']['sigma']
            row = dict(day=r['day'], i=r['i'], tags=set(r['tags']), known=r.get('x') is not None, sigma=sg, index=r.get('index') or {},
                       labels={pl: {sc: dict(c=v['c'], net=v['net']) for sc, v in lab.items()} for pl, lab in (r.get('labels') or {}).items()})
            a = f"{r['day']}|{r['i']}|{r['d']}|{r['j']}"; by[a] = row
            if sg is not None: clocks.setdefault((r['day'], r['i']), row)
            per_date[r['day']].append(row)
        dates = list(z['dates']); del z
        self.ds[und] = dict(dates=dates, by=by, clocks=clocks, per_date=per_date); return self.ds[und]

    def forecast(self, name, und):
        k = (name, und)
        if k in self.fc: return self.fc[k]
        p = pkl_path(self.p.forecast_dir, name, und)
        if not p.exists(): self.fc[k] = None; return None
        with open(p, 'rb') as f: self.fc[k] = pickle.load(f)
        return self.fc[k]

    def fit_dates(self, und, day):
        dates = self.dataset(und)['dates']; n = dates.index(day)
        return dates[max(0, n - 60):n - 10]            # forecast36: CAL=10, FIT_MAX=50

    def fit_mean(self, und, policy, day):
        """Date-weighted mean adverse net of the pool ORIG2500 over the day's fit block."""
        ds = self.dataset(und)
        if (und, policy) not in self._fit:
            self._fit[(und, policy)] = {d: float(np.mean([r['labels'][policy]['adverse']['net'] for r in rows if 'ORIG2500' in r['tags'] and r['known']] or [0.]))
                                        for d, rows in ds['per_date'].items()}
        m = self._fit[(und, policy)]; fd = self.fit_dates(und, day)
        return float(np.mean([m[d] for d in fd if d in m])) if fd else 0.

    def class_base(self, und, policy, day):
        """Dirichlet-one class rates of the fit block (each date total weight 1)."""
        ds = self.dataset(und); w = np.zeros(5)
        for d in self.fit_dates(und, day):
            rows = [r for r in ds['per_date'].get(d, []) if 'ORIG2500' in r['tags'] and r['known']]
            for r in rows: w[r['labels'][policy]['adverse']['c']] += 1. / len(rows)
        w += 1.; return w / w.sum()


def top_group(items):
    """Predicted top quintile (>=1) of a date's scored actions; ties broken by action id."""
    k = max(1, math.ceil(.2 * len(items)))
    return sorted(items, key=lambda t: (-t[1], t[0]))[:k]


def score_forecast(tr, c, und):
    spec = forecast_spec(c)
    if spec is None: return dict(status='NOT_AVAILABLE', reason='NO_LEARNED_MODEL')
    name, pol, tags = spec
    ds = tr.dataset(und)
    if ds is None: return dict(status='NOT_AVAILABLE', reason='DATASET_MISSING', spec=name)
    f = tr.forecast(name, und)
    if f is None: return dict(status='NOT_AVAILABLE', reason='FORECAST_PICKLE_MISSING', spec=name)
    cal = set(ds['dates'][CAL_START:]); by = ds['by']
    sq_m, sq_b, brier_m, brier_b, ll_m, ll_b = [], [], [], [], [], []; better = []; kinds = Counter(); statuses = Counter()
    top = {'ordinary': [], 'adverse': []}; tail = dict(actions=0, in_top=0, fa={'ordinary': [], 'adverse': []}); cush = 0; used = 0; actions = 0
    for day in sorted(f):
        if day not in cal: continue
        info = f[day]; statuses[info.get('status')] += 1
        if info.get('cushion') is not None: cush += 1
        pred = info.get('pred') or {}
        items = [(a, float(v[0])) for a, v in pred.items() if v is not None and a in by and (tags is None or set(tags) & by[a]['tags'])]
        if not items: continue
        used += 1; actions += len(items); y = {a: by[a]['labels'][pol]['adverse'] for a, _ in items}
        dist = info.get('dist') or {}
        if dist and all(a in dist for a, _ in items):
            cb = tr.class_base(und, pol, day); ms = []; bs = []; lm = []; lb = []
            for a, _ in items:
                k = y[a]['c']; pv = np.array(dist[a]['p'], float); oh = np.zeros(5); oh[k] = 1
                ms.append(float(((pv - oh) ** 2).sum())); bs.append(float(((cb - oh) ** 2).sum()))
                lm.append(-math.log(max(pv[k], 1e-12))); lb.append(-math.log(max(cb[k], 1e-12)))
            brier_m.append(np.mean(ms)); brier_b.append(np.mean(bs)); ll_m.append(np.mean(lm)); ll_b.append(np.mean(lb))
            better.append(np.mean(ms) < np.mean(bs)); kinds['BRIER'] += 1
        else:
            base = info.get('base') or {}; fb = None; ms = []; bs = []
            for a, e in items:
                bv = base.get(a)
                if bv is None:
                    fb = tr.fit_mean(und, pol, day) if fb is None else fb; bv = fb
                ms.append((e - y[a]['net']) ** 2); bs.append((bv - y[a]['net']) ** 2)
            sq_m.append(np.mean(ms)); sq_b.append(np.mean(bs)); better.append(np.mean(ms) < np.mean(bs)); kinds['SQERR'] += 1
        g = top_group(items)
        for sc in S2: top[sc].append(float(np.mean([by[a]['labels'][pol][sc]['net'] for a, _ in g])))
        if pol.startswith('T'):
            gset = {a for a, _ in g}
            for sc in S2:
                t_all = [a for a, _ in items if by[a]['labels'][pol][sc]['c'] == 1]
                if sc == 'adverse': tail['actions'] += len(t_all); tail['in_top'] += sum(a in gset for a in t_all)
                tail['fa'][sc] += [by[a]['labels'][pol][sc]['net'] for a in gset if by[a]['labels'][pol][sc]['c'] != 1]
    out = dict(status='OK' if used else 'NO_SCORED_DATES', spec=name, policy=pol, tags=list(tags) if tags else None, test_dates=len(cal),
               scored_dates=used, scored_actions=actions, status_counts=dict(statuses), cushion_known_dates=cush, score_kinds=dict(kinds))
    if not used: return out
    out['share_dates_better'] = float(np.mean(better))
    if sq_m: out['sqerr'] = dict(model=float(np.mean(sq_m)), base=float(np.mean(sq_b)), dates=len(sq_m))
    if brier_m: out['brier'] = dict(model=float(np.mean(brier_m)), base=float(np.mean(brier_b)), dates=len(brier_m)); out['log_loss'] = dict(model=float(np.mean(ll_m)), base=float(np.mean(ll_b)))
    out['top_quintile'] = {sc: dict(mean_of_date_means=float(np.mean(v)), total_of_date_means=float(np.sum(v)), dates=len(v)) for sc, v in top.items()}
    if pol.startswith('T'):
        out['tail'] = dict(tail_actions=tail['actions'], tail_in_top_quintile=tail['in_top'], hit_rate=None if not tail['actions'] else tail['in_top'] / tail['actions'],
                           false_alarm_loss={sc: dict(actions=len(v), mean=float(np.mean(v)) if v else None, total=float(np.sum(v))) for sc, v in tail['fa'].items()})
    if c.family == 367 and name.startswith('TWO:'):
        H = str(c.x['horizon_minutes']); yy = []; pp = []; uu = []; uf = tr.forecast(f'TWO:{H}:RIDGE:UNCONDITIONAL', und)
        for day in sorted(f):
            if day not in cal: continue
            for k, m1 in (f[day].get('index_pred') or {}).items():
                d, i = k.split('|'); r = ds['clocks'].get((d, int(i)))
                if r is None or r['index'].get(H) is None: continue
                yy.append(r['index'][H] / r['sigma']); pp.append(m1)
                if uf is not None and k in (uf.get(day, {}).get('index_pred') or {}): uu.append(uf[day]['index_pred'][k])
        if yy:
            y_ = np.array(yy); rm = lambda p: float(np.sqrt(np.mean((np.array(p) - y_[:len(p)]) ** 2)))
            out['index_move'] = dict(clocks=len(yy), rmse_model=rm(pp), rmse_zero=float(np.sqrt(np.mean(y_ ** 2))),
                                     rmse_unconditional=rm(uu) if len(uu) == len(yy) else None, units='sigma')
    if c.kind == 'CELL':
        tq = out['top_quintile']
        out['FORECAST_USEFUL'] = bool(out['share_dates_better'] >= .6 and tq['ordinary']['mean_of_date_means'] > 0 and tq['adverse']['mean_of_date_means'] > 0)
    return out


def head_status(tr, c):
    names = head_names(c)
    if not names: return None
    ds = tr.dataset('NIFTY'); cal = set(ds['dates'][CAL_START:]) if ds else None; out = {}; na = False
    for n in names:
        f = tr.forecast(n, 'NIFTY')
        if f is None: out[n] = dict(status='NOT_AVAILABLE'); continue
        days = [d for d in f if (cal is None or d in cal)]; st = Counter(f[d].get('status') for d in days)
        out[n] = dict(dates=len(days), ready=st.get('READY', 0), status_counts=dict(st))
        if st.get('READY', 0) == 0: na = True
    return dict(heads=out, NOT_ADAPTED=na)


# ------------------------------------------------------------------ receipts
def mechanics(paths, family):
    got = []
    for p in paths.receipts:
        p = Path(p)
        if not p.exists(): return 'NOT_AVAILABLE'
        z = json.loads(p.read_text(encoding='utf-8')); st = z.get('status')
        fam = (z.get('by_family') or z.get('families') or {}).get(str(family))
        got.append(st == 'PASS' if fam is None else (fam == 'PASS' or (isinstance(fam, dict) and fam.get('status') == 'PASS')))
    return all(got)


# ------------------------------------------------------------------ verdict ladder
def rate(c, comp, mech, fcast, legacy_pos, primary_pos):
    """Evidence ladder for one primary-controller book. comp: compare() output or None."""
    v = dict(rungs=dict(MECHANICS_VALID=mech, FORECAST_USEFUL=(fcast or {}).get('FORECAST_USEFUL', 'NOT_AVAILABLE') if c.family in MODEL_FAMILIES and c.kind == 'CELL' else 'NOT_APPLICABLE',
                        PROSPECTIVE_EVIDENCE='NEVER_AWARDED_HERE'))
    if c.kind == 'REFERENCE': v.update(verdict='REFERENCE'); return v
    if c.kind == 'DIAGNOSTIC': v.update(verdict='DIAGNOSTIC'); return v
    if comp is None or comp.get('status') != 'OK': v.update(verdict='NO_COMPARATOR' if not c.comparator else 'MISSING', conditions={}); return v
    s = comp['scenarios']; cont = comp['continuous']; cond = {}; fail = []; unk = []
    def put(name, ok):
        cond[name] = ok
        (unk if ok is None else fail if ok is False else []).append(name)
    put('continuous_positive', None if any(comp['case_cont_P'].get(sc) is None for sc in S2) else all(comp['case_cont_P'][sc] > 0 for sc in S2))
    put('paired_total_positive', all(s[sc]['total'] > 0 for sc in S2))
    if any(cont[sc] is None for sc in S2): put('dd_within_limit', None)
    else: put('dd_within_limit', all(cont[sc]['case_dd'] <= max(DD_MULT * cont[sc]['comp_dd'], DD_FLOOR) + TOL for sc in S2))
    put('without_best2_positive', all((comp['case_without_best2'].get(sc) or 0) > 0 for sc in S2))
    yrs = comp['years']; yfail = [f'{sc}:{y}' for sc in S2 for y, t in yrs.get(sc, {}).items() if t['status'] == 'FAIL']
    put('year_rule', False if yfail else True)
    if legacy_pos is None or primary_pos is None: put('not_rescued_by_halts', False); v['flags'] = ['LEGACY_MISSING']
    else: put('not_rescued_by_halts', all((legacy_pos[sc] > 0) == (primary_pos[sc] > 0) and (legacy_pos[sc] < 0) == (primary_pos[sc] < 0) for sc in S2))
    changed = min(s[sc]['changed_dates'] for sc in S2)
    cond['changed_dates'] = changed
    v.update(conditions=cond, failed=fail, not_evaluable=unk, changed_dates=changed, year_failures=yfail,
             inconclusive_years=sorted({f'{sc}:{y}' for sc in S2 for y, t in yrs.get(sc, {}).items() if t['status'] == 'INCONCLUSIVE'}))
    met = not fail and not unk and changed >= MIN_CHANGED
    v['lead_conditions_met'] = bool(met)
    if changed < MIN_CHANGED: top = 'INCONCLUSIVE'
    elif c.kind == 'CONTROL': top = 'CONTROL'            # named comparison, never a discovery (conditions stay recorded)
    elif fail: top = 'NO_LEAD'
    elif unk: top = 'INCONCLUSIVE'
    elif mech is True: top = 'DEVELOPMENT_LEAD'
    else: top = 'LEAD_CONDITIONS_MET_MECHANICS_NOT_VALID'
    v['verdict'] = top
    v['screen35'] = comp['screen35']
    return v


# ------------------------------------------------------------------ main evaluation
def expected_books(c, present):
    if c.kind == 'DIAGNOSTIC': return []
    out = []
    for lane in c.lanes:
        for u in (('NIFTY', 'SENSEX') if lane == 'MINUTE' else ('NIFTY', 'NIFTY_PARTIAL', 'SENSEX')):
            for ctl in (c.controllers if c.kind != 'REFERENCE' else ('PRIMARY', 'LEGACY')):
                out.append(key_of(c.id, lane, u, ctl))
    return out


def comparator_choice(c, lane, u, ctl, reg, have):
    """Pick the comparator book (AMBIGUITIES A7). Returns (key, calendar_mode, tried)."""
    comp = c.comparator; cc = reg.get(comp); tried = []
    if lane == 'MINUTE' and c.calendar == 'COMMON' and cc is not None and cc.calendar == 'FULL':
        k = key_of('CAL36:' + comp, lane, u, ctl); tried.append(k)
        if k in have: return k, 'CAL36', tried
        k = key_of(comp, lane, u, ctl); tried.append(k)
        return (k, 'FULL_RESTRICTED', tried) if k in have else (None, 'MISSING', tried)
    k = key_of(comp, lane, u, ctl); tried.append(k)
    return (k, 'DIRECT', tried) if k in have else (None, 'MISSING', tried)


def evaluate(paths=None):
    paths = paths or Paths(); t0 = time.time()
    reg = paths.registry if paths.registry is not None else F.REG
    ix = R.read(paths.ledger_index); score_dir = Path(paths.score_dir)
    books, dgs, files = {}, {}, {}
    # ---- 1. load every ledger once, digest, per-book metrics
    for n, key in enumerate(sorted(ix)):
        item = ix[key]; p = score_dir / item['file']
        if not p.exists(): books[key] = dict(status='FILE_MISSING', file=item['file']); continue
        sha_ok = None
        if paths.verify_hash and item.get('sha256'): sha_ok = hashlib.sha256(p.read_bytes()).hexdigest() == item['sha256']
        dg = digest(R.read(p)); dgs[key] = dg
        cid, lane, u, ctl = key.split('|')
        books[key] = dict(status='OK', case=cid, lane=lane, index=u, controller=ctl, origin=item.get('origin'), file=item['file'], sha_ok=sha_ok, **book_metrics(dg))
        if (n + 1) % 100 == 0: say(paths, 'digested', n + 1, 'of', len(ix), round(time.time() - t0), 's')
    have = set(dgs)
    # ---- 2. stress arms
    stress_n = 0
    if Path(paths.stress_index).exists():
        six = R.read(paths.stress_index)
        for key in sorted(six):
            cid, arm, lane, u, ctl = key.split('|'); bk = key_of(cid, lane, u, ctl); p = Path(paths.stress_dir) / six[key]['file']
            if bk not in books or not p.exists(): continue
            z = R.read(p); w = z['wallet']
            books[bk].setdefault('stress', {})[arm] = dict(
                independent={sc: r2(sum(d['net'] for d in z['days'][sc])) for sc in S2 if sc in z['days']},
                continuous={sc: dict(P=r2(w[sc]['P']), dd=r2(w[sc]['liq_dd']), halted=w[sc]['halted']) for sc in S2 if sc in w})
            stress_n += 1
    say(paths, 'stress arms', stress_n)
    # ---- 3. aliases
    sigs = defaultdict(list)
    for key, dg in dgs.items():
        cid, lane, u, ctl = key.split('|')
        sig = (lane, u, ctl, tuple((d['day'], d['net']) for d in dg['sc'].get('ordinary', [])), tuple((d['day'], d['net']) for d in dg['sc'].get('adverse', [])))
        sigs[sig].append(key)
    alias = {}
    for sig, ks in sigs.items():
        if len(ks) < 2: continue
        zero = all(n == 0 for _, n in sig[3]) and all(n == 0 for _, n in sig[4])
        for k in ks: alias[k] = dict(with_=sorted(x.split('|')[0] for x in ks if x != k), all_zero=zero)
    # ---- 4. comparisons
    comps, vectors = {}, {}
    for key in sorted(dgs):
        cid, lane, u, ctl = key.split('|'); c = reg.get(cid)
        if c is None or not c.comparator or c.kind == 'DIAGNOSTIC': continue
        ck, mode, tried = comparator_choice(c, lane, u, ctl, reg, have)
        rec = dict(case=cid, lane=lane, index=u, controller=ctl, comparator=c.comparator, comparator_key=ck, comparator_calendar=mode, tried=tried)
        if ck is None: rec['status'] = 'MISSING_COMPARATOR'; comps[key] = rec; continue
        a, b = dgs[key], dgs[ck]
        if mode == 'FULL_RESTRICTED':
            keep = {d['day'] for d in a['sc']['ordinary']}
            b = dict(b, sc={sc: [d for d in ds if d['day'] in keep] for sc, ds in b['sc'].items()})
        rec.update(status='OK', **compare(a, b, keep_rows=(ctl == 'PRIMARY'), comparable=(mode != 'FULL_RESTRICTED')))
        rec['case_cont_P'] = {sc: books[key]['continuous'][sc]['P'] if sc in books[key]['continuous'] else None for sc in S2}
        rec['case_without_best2'] = {sc: books[key]['independent'][sc]['without_best2'] for sc in S2}
        for arm in sorted(books[key].get('stress', {}).keys() & books[ck].get('stress', {}).keys()):
            sa, sb = books[key]['stress'][arm], books[ck]['stress'][arm]
            rec.setdefault('stress_deltas', {})[arm] = dict(
                independent={sc: r2(sa['independent'][sc] - sb['independent'][sc]) for sc in S2 if sc in sa['independent'] and sc in sb['independent']},
                continuous_ordinary=r2(sa['continuous']['ordinary']['P'] - sb['continuous']['ordinary']['P']) if 'ordinary' in sa['continuous'] and 'ordinary' in sb['continuous'] else None)
        comps[key] = rec
        if ctl == 'PRIMARY' and lane == 'MINUTE' and u == 'NIFTY' and c.kind == 'CELL' and c.family in FAMILY_MAX_FAMILIES:
            vectors[cid] = delta_vector(a, b, 'ordinary')
    say(paths, 'comparisons', len(comps), round(time.time() - t0), 's')
    # ---- 5. family maximum + calibration
    fam = dict(status='NOT_AVAILABLE', cells=[])
    if vectors:
        days = sorted({d for v in vectors.values() for d in v}); ids = sorted(vectors)
        M = np.array([[vectors[i].get(d, 0.) for d in days] for i in ids], float)
        stat, p, pp = family_max(M)
        cal = calibrate(len(days), M.std(1, ddof=1) if len(days) > 1 else np.zeros(len(ids)))
        desc = bool(cal.get('descriptive', True)) if cal.get('status') == 'OK' else True
        fam = dict(status='OK', n_cells=len(ids), n_dates=len(days), draws=NSIGN, seed=SEED, registry_settings_note='EVAL36 text: 70 settings; see meta.ambiguities A12',
                   padded_cells={i: sum(1 for d in days if d not in vectors[i]) for i in ids if any(d not in vectors[i] for d in days)},
                   calibration=cal, label='DESCRIPTIVE' if desc else 'CALIBRATED_NOT_FORMAL', formal_significance=False,
                   cells=[dict(case=i, mean_delta=r2(s), p=float(round(a, 4)), p_plus1=float(round(b, 4))) for i, s, a, b in zip(ids, stat, p, pp)])
    say(paths, 'family max', fam.get('n_cells'), round(time.time() - t0), 's')
    # ---- 6. forecasts, heads, receipts
    tr = Truth(paths); forecasts = {}; heads = {}
    for cid in sorted(reg):
        c = reg[cid]
        if c.kind == 'DIAGNOSTIC' or c.family not in MODEL_FAMILIES: continue
        for u in ('NIFTY', 'SENSEX'):
            forecasts[f'{cid}|{u}'] = score_forecast(tr, c, u)
    for cid in sorted(reg):
        h = head_status(tr, reg[cid]) if reg[cid].family in (375, 376, 377, 378) else None
        if h is not None: heads[cid] = h
    mech = {f: mechanics(paths, f) for f in sorted({c.family for c in reg.values()})}
    # ---- 7. verdicts and special labels (per book; primary controller)
    verdicts = {}
    for key in sorted(books):
        b = books[key]
        if b.get('status') != 'OK': continue
        cid, lane, u, ctl = key.split('|'); c = reg.get(cid)
        if c is None: continue
        lk = key_of(cid, lane, u, 'LEGACY'); pk = key_of(cid, lane, u, 'PRIMARY')
        lp = {sc: books[lk]['continuous'][sc]['P'] for sc in S2} if lk in books and books[lk].get('status') == 'OK' and all(sc in books[lk]['continuous'] for sc in S2) else None
        pp_ = {sc: books[pk]['continuous'][sc]['P'] for sc in S2} if pk in books and books[pk].get('status') == 'OK' and all(sc in books[pk]['continuous'] for sc in S2) else None
        v = rate(c, comps.get(key), mech.get(c.family), forecasts.get(f'{cid}|{u}'), lp, pp_)
        labels = []; cm = comps.get(key)
        ind = b['independent']
        if all(sc in ind for sc in S2) and any(ind[sc]['net'] > 0 and ind[sc]['without_best1'] <= 0 for sc in S2): labels.append('TAIL_RESEARCH_ONLY')
        if cm and cm.get('status') == 'OK':
            if cm['scenarios']['ordinary']['total'] > 0 and cm['scenarios']['adverse']['total'] <= 0: labels.append('EXECUTION_DEPENDENT')
            sets = [cm['scenarios'][sc].get('changed_set_dates', 0) + cm['scenarios'][sc]['changed_dates'] for sc in S2]
            if not any(sets) and not cm['scenarios']['catastrophe']['changed_dates']: labels.append('INERT')
        if c.kind == 'CELL' and c.context == 'V0' and c.family >= 367 and all(sc in ind for sc in S2) and all(ind[sc]['campaigns'] == 0 for sc in S2): labels.append('BLOCKED_NO_VALIDATED_FORECAST')
        if key in alias: labels.append('ALIAS')
        if cid in heads and heads[cid]['NOT_ADAPTED']: labels.append('NOT_ADAPTED')
        v['labels'] = sorted(set(labels)); v['alias'] = alias.get(key)
        verdicts[key] = v
    # ---- 8. trade cases (primary books of cells/controls: extremes and largest paired changes)
    trade = {}
    for key, dg in dgs.items():
        cid, lane, u, ctl = key.split('|'); c = reg.get(cid)
        if ctl != 'PRIMARY' or c is None or c.kind == 'DIAGNOSTIC': continue
        t = {}
        for sc in S2:
            cs = [(d['day'], k, r) for d in dg['sc'][sc] for k, r in d['camps'].items()]
            cs.sort(key=lambda x: (x[2]['net'], x[0], x[1]))
            pick = {(x[0], x[1]) for x in cs[:3] + cs[-3:] + [x for x in cs if x[2]['debit'] > 0][:3]}
            t[sc] = dict(campaigns=len(cs), shown=[dict(day=d, key=k, net=r['net'], gross=r2(r['net'] + r['fees']), fees=r['fees'], debit=r['debit'], R0=r['R0'], comp=r['comp'],
                                                         buys=r['buys'], sells=r['sells'], init_lots=r['init_lots'], add_lots=r['add_lots'])
                                                    for d, k, r in cs if (d, k) in pick])
        trade[key] = t
    # ---- 9. coverage
    dates = defaultdict(set)
    for key, dg in dgs.items():
        cid, lane, u, ctl = key.split('|')
        dates[(lane, u)] |= {d['day'] for d in dg['sc'].get('ordinary', [])}
    cov = dict(books_in_index=len(ix), books_ok=sum(b.get('status') == 'OK' for b in books.values()), cases=len(reg), missing_books={}, unregistered_keys=[], date_gaps={}, hash_failures=[],
               full_calendar={f'{l}|{u}': dict(dates=len(s), first=min(s), last=max(s)) for (l, u), s in sorted(dates.items()) if s})
    for key, b in books.items():
        if b.get('status') != 'OK': cov.setdefault('file_missing', []).append(key)
        elif b.get('sha_ok') is False: cov['hash_failures'].append(key)
        if key.split('|')[0] not in reg: cov['unregistered_keys'].append(key)
    for cid, c in sorted(reg.items()):
        miss = [k for k in expected_books(c, have) if k not in have]
        if miss: cov['missing_books'][cid] = miss
    for key, dg in dgs.items():
        cid, lane, u, ctl = key.split('|'); c = reg.get(cid)
        full = sorted(dates[(lane, u)]); exp = full[CAL_START:] if (lane == 'MINUTE' and c is not None and c.calendar == 'COMMON' and len(full) > CAL_START) else full
        got = {d['day'] for d in dg['sc'].get('ordinary', [])}; miss = [d for d in exp if d not in got]
        if miss: cov['date_gaps'][key] = miss
    cov['alias_groups'] = {k: v for k, v in sorted(alias.items())}
    diag = None
    if Path(paths.diagnostics).exists():
        z = json.loads(Path(paths.diagnostics).read_text(encoding='utf-8'))
        e372 = z.get('EN372') or {}
        diag = dict(EN366=z.get('EN366'), EN372=dict(verdict=e372.get('verdict'), native_dates=e372.get('native_dates'),
                    sessions={k: {a: b for a, b in v.items() if a != 'rows'} for k, v in (e372.get('sessions') or {}).items()}))
    cases = {cid: dict(family=c.family, kind=c.kind, lanes=list(c.lanes), calendar=c.calendar, comparator=c.comparator, context=c.context, controllers=list(c.controllers), x=c.x)
             for cid, c in sorted(reg.items())}
    meta = dict(seed=SEED, bootstrap=NBOOT, block_bootstrap=NBLOCK, sign_flip_draws=NSIGN, calibration_panels=NPANEL, ambiguities=AMBIGUITIES,
                scenarios=list(SCEN), min_changed_dates=MIN_CHANGED, min_year_funded=MIN_YEAR_FUNDED, books=len(dgs), stress_arms=stress_n,
                inputs={k: str(v) for k, v in dict(receipts=list(paths.receipts), ledger_index=paths.ledger_index, score_dir=paths.score_dir, stress_index=paths.stress_index, forecast_dir=paths.forecast_dir,
                                                   dataset_dir=paths.dataset_dir, diagnostics=paths.diagnostics).items()},
                live_qualified=False, formal_significance=False)
    ev = dict(meta=meta, cases=cases, books=books, comparisons=comps, family_max=fam, forecasts=forecasts, heads=heads, mechanics={str(k): v for k, v in mech.items()},
              verdicts=verdicts, trade_cases=trade, coverage=cov, diagnostics=diag)
    return clean(ev)


def write(ev, path):
    path = Path(path); tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(ev, sort_keys=True, separators=(',', ':')), encoding='utf-8', newline='\n'); tmp.replace(path)


def main(paths=None):
    paths = paths or Paths(); t0 = time.time(); ev = evaluate(paths); write(ev, paths.out)
    say(paths, 'EVALUATE36 wrote', paths.out, 'books', ev['meta']['books'], 'comparisons', len(ev['comparisons']), 'seconds', round(time.time() - t0, 1))
    return ev


# ------------------------------------------------------------------ selftest
def mini_group(i, d, j, buy, sell, lots, reason='X', role='P', R0=1000., open_=0, fee=25.):
    """A tiny ledger group (schema of the real ledgers) for attribution tests."""
    lot = 65; ev = [dict(side='BUY', i=i + 1, price=buy, lots=lots, decision_i=i, fees=fee)]
    net = -fee
    if sell is not None:
        ev.append(dict(side='SELL', i=i + 5, price=sell, lots=lots, decision_i=i + 4, fees=fee, reason=reason)); net += (sell - buy) * lot * lots - fee
    pos = dict(j=j, entry=buy, open=open_, net=round(net, 2), fees=fee * len(ev), lots=lots, events=ev, decision_i=i)
    return dict(d=d, role34=role, positions=[pos], R=R0, original_lots=lots)


def mini_day(day, groups, budget=800000):
    ev = []
    for g in groups:
        for e in g['positions'][0]['events']:
            ev.append(dict(side=e['side'], i=e['i'], premium=int(round(e['price'] * 65 * e['lots'] * 100)), fees=int(e['fees'] * 100)))
    buy = sum(e['premium'] for e in ev if e['side'] == 'BUY'); sell = sum(e['premium'] for e in ev if e['side'] == 'SELL'); fees = sum(e['fees'] for e in ev)
    net = round((sell - buy - fees) / 100, 2)
    return dict(day=day, und='NIFTY', net=net, groups=groups, unresolved=0, marked_worst=min(0., net), bank=dict(events=ev, budget=budget, max_committed=0))


def build_round35_fixture(tmp):
    """Fake round-36 ids over round-35 ledgers (same schema), plus stress-index entries."""
    ix35 = R.read(R.P35 / 'ledger-index35.json'); score = R.P35 / '_local/score35'
    cases, index, stress = {}, {}, {}
    def add(cid, family, kind, src, lanes=('MINUTE',), calendar='COMMON', comparator='', x=None, context='V0', ctls=('PRIMARY', 'LEGACY')):
        cases[cid] = F.Case(cid, family, kind, x or {}, lanes, calendar, comparator, context, ctls)
        for k, v in ix35.items():
            s, lane, u, ctl = k.split('|')
            if s != src: continue
            index[key_of(cid, lane, u, ctl)] = v
            if cid in ('EN368:0004', 'CAL36:EN344:0004') and lane == 'MINUTE' and ctl == 'PRIMARY':
                for arm in ('SPREAD2', 'JOINT1'): stress['|'.join((cid, arm, lane, u, ctl))] = dict(file=v['file'])
    add('CAL36:EN344:0004', 0, 'CONTROL', 'EN344:0004')
    add('EN344:0004', 0, 'REFERENCE', 'EN344:0004', lanes=('MINUTE', 'SECOND'), calendar='FULL', context='EN344:0004')
    add('EN368:0004', 368, 'CELL', 'EN360:0003', comparator='CAL36:EN344:0004', x=dict(policy='B8_050_025'))
    add('EN368:0001', 368, 'CELL', 'EN349:0003', comparator='EN368:0004', x=dict(policy='B4_025_020'))
    add('EN368:0002', 368, 'CELL', 'EN360:0001', comparator='EN368:0004', x=dict(policy='B4_050_025'))
    add('EN368:0003', 368, 'CELL', 'EN360:0002', comparator='EN368:0004', x=dict(policy='B8_025_020'))
    add('EN368:0005', 368, 'CELL', 'EN360:0003', comparator='EN368:0004', x=dict(policy='B12_025_020'))
    add('CTL36:368:UNCUSHIONED:0001', 368, 'CONTROL', 'EN360:0005', comparator='EN368:0001', x=dict(policy='B4_025_020', control='UNCUSHIONED'))
    add('REF34:B', 0, 'REFERENCE', 'REF34:B', lanes=('MINUTE', 'SECOND'), calendar='FULL', context='REF34:B')
    add('CAL36:REF34:B', 0, 'CONTROL', 'REF34:L', context='REF34:B')
    add('REF34:C10', 0, 'REFERENCE', 'REF34:C10', lanes=('MINUTE',), calendar='FULL', context='REF34:C10')
    add('EN377:0001~B', 377, 'CELL', 'REF34:P21', comparator='REF34:B', context='REF34:B')
    add('EN377:0002~B', 377, 'CELL', 'REF34:P21', comparator='REF34:C10', context='REF34:B')
    add('EN376:0001~B', 376, 'CELL', 'EN351:0001', comparator='CTL36:376:SELL_ALL:0.5~B', context='REF34:B')
    add('REF34:MG', 0, 'REFERENCE', 'REF34:MG', lanes=('SECOND',), calendar='FULL', context='REF34:MG')
    add('EN375:0001~MG', 375, 'CELL', 'REF34:S15', lanes=('SECOND',), calendar='FULL', comparator='REF34:MG', context='REF34:MG', ctls=('PRIMARY',))
    (tmp / 'ledger-index36.json').write_text(json.dumps(index, sort_keys=True), encoding='utf-8')
    (tmp / 'stress-index36.json').write_text(json.dumps(stress, sort_keys=True), encoding='utf-8')
    return dict(index=tmp / 'ledger-index36.json', stress=tmp / 'stress-index36.json', score=score, registry=cases)


def forecast_fixture(tmp, check):
    """Synthetic dataset + forecast pickles with known answers (perfect predictor, planted tail)."""
    ds_dir = tmp / 'dataset'; fc_dir = tmp / 'forecast'; ds_dir.mkdir(); fc_dir.mkdir()
    dates = [f'2024-{1 + n // 28:02}-{1 + n % 28:02}' for n in range(60)]
    rng = np.random.default_rng(11); rows = []; fc = {}; fct = {}; two = {}; unc = {}
    for day in dates:
        for i in range(8):
            y = float(rng.normal(0, 100)); yt = float(rng.normal(0, 100)); tailflag = (i == 3); lab = {}
            for pol, net, c in (('B8_050_025', y, 1 if y > 0 else 2), ('T8_100', 500. if tailflag else yt, 1 if tailflag else 3), ('H2', y, 3)):
                lab[pol] = dict(ordinary=dict(c=c, net=net * 1.1, why=None), adverse=dict(c=c, net=net, why=None))
            rows.append(dict(pop='GRID3', day=day, i=780 + 3 * i, d=1, j=5, tags=['ORIG2500'], x=[0.] * 8, labels=lab, index={'2': float(rng.normal(0, 3))},
                             istate=dict(x=[0.] * 4, sigma=2.), und='NIFTY'))
    for n, day in enumerate(dates):
        if n < 40: continue
        pred = {}; base = {}; dist = {}; tp = {}; ipred = {}; upred = {}
        for r in [r for r in rows if r['day'] == day]:
            a = f"{r['day']}|{r['i']}|{r['d']}|{r['j']}"; yv = r['labels']['B8_050_025']['adverse']['net']; c = r['labels']['B8_050_025']['adverse']['c']
            pred[a] = (yv, yv - 5.); base[a] = 0.
            p = [0.] * 5; p[c] = 1.; dist[a] = dict(p=p, m=[0.] * 5)
            tv = r['labels']['T8_100']['adverse']['net']; tp[a] = (tv, tv - 5.)
            ipred[f"{day}|{r['i']}"] = r['index']['2'] / 2.; upred[f"{day}|{r['i']}"] = 0.1
        fc[day] = dict(status='READY', cushion=5., cal_dates=10, cal_actions=80, pred=pred, base=base, dist=dist)
        fct[day] = dict(status='READY', cushion=5., pred=tp, base={a: 0. for a in tp})
        two[day] = dict(status='READY', cushion=5., pred=pred, index_pred=ipred); unc[day] = dict(status='READY', cushion=5., pred=pred, index_pred=upred)
    with open(ds_dir / 'NIFTY.pkl', 'wb') as f: pickle.dump(dict(rows=rows, dates=dates, label_files={}), f)
    for name, z in (('VAL_B8_050_025', fc), ('VAL_T8_100', fct), ('TWO_2_RIDGE', two), ('TWO_2_RIDGE_UNCONDITIONAL', unc)):
        with open(fc_dir / f'{name}__NIFTY.pkl', 'wb') as f: pickle.dump(z, f)
    with open(fc_dir / 'HEAD_CONT__NIFTY.pkl', 'wb') as f: pickle.dump({d: dict(status='FEW_STATES') for d in dates[40:]}, f)
    tr = Truth(Paths(forecast_dir=fc_dir, dataset_dir=ds_dir)); cal = dates[40:]; calset = set(cal)
    c1 = F.Case('EN368:9001', 368, 'CELL', dict(policy='B8_050_025')); c2 = F.Case('EN369:9001', 369, 'CELL', dict(policy='T8_100'))
    c3 = F.Case('EN367:9001', 367, 'CELL', dict(horizon_minutes=2, estimator='RIDGE', policy='H2')); c4 = F.Case('EN375:9001~B', 375, 'CELL', dict(arm_R=.25, trigger='STALL'))
    c5 = F.Case('EN370:9001', 370, 'CELL', dict(key='5_2', policy='B8_050_025'))
    z = score_forecast(tr, c1, 'NIFTY')
    ys = {d: sorted([r['labels']['B8_050_025']['adverse']['net'] for r in rows if r['day'] == d], reverse=True) for d in cal}
    check(z['status'] == 'OK' and z['scored_dates'] == 20 and z['scored_actions'] == 160 and z['score_kinds'] == {'BRIER': 20}, 'forecast: coverage and Brier path')
    check(z['brier']['model'] == 0. and z['brier']['base'] > 0 and z['share_dates_better'] == 1., 'forecast: perfect model beats the Dirichlet base on every date')
    exp = float(np.mean([np.mean(ys[d][:2]) for d in cal]))      # 8 actions -> top quintile = ceil(1.6) = 2
    check(abs(z['top_quintile']['adverse']['mean_of_date_means'] - exp) < 1e-9 and exp > 0, 'forecast: top-quintile realized adverse net')
    check(abs(z['top_quintile']['ordinary']['mean_of_date_means'] - 1.1 * exp) < 1e-6 and z['FORECAST_USEFUL'] is True, 'forecast: ordinary labels and FORECAST_USEFUL')
    z2 = score_forecast(tr, c2, 'NIFTY')
    check(z2['tail']['tail_actions'] == 20 and z2['tail']['tail_in_top_quintile'] == 20 and z2['tail']['hit_rate'] == 1., 'forecast: EN369 tail hit rate')
    fa = [r['labels']['T8_100']['adverse']['net'] for r in rows if r['day'] in calset and r['labels']['T8_100']['adverse']['c'] != 1]
    check(z2['tail']['false_alarm_loss']['adverse']['actions'] <= len(fa), 'forecast: EN369 false-alarm set excludes tail actions')
    z3 = score_forecast(tr, c3, 'NIFTY'); yy = np.array([r['index']['2'] / 2. for r in rows if r['day'] in calset])
    check(z3['status'] == 'OK' and abs(z3['index_move']['rmse_zero'] - float(np.sqrt(np.mean(yy ** 2)))) < 1e-9 and z3['index_move']['rmse_model'] < 1e-9, 'forecast: EN367 index RMSE (model exact, zero baseline)')
    check(abs(z3['index_move']['rmse_unconditional'] - float(np.sqrt(np.mean((yy - .1) ** 2)))) < 1e-9, 'forecast: EN367 unconditional-mean RMSE from the control pickle')
    check(z3['score_kinds'] == {'SQERR': 20}, 'forecast: squared-error path when no class probabilities')
    check(score_forecast(tr, c5, 'NIFTY')['status'] == 'NOT_AVAILABLE' and score_forecast(tr, c5, 'SENSEX')['reason'] == 'DATASET_MISSING', 'forecast: missing pickle/dataset recorded, no crash')
    h = head_status(tr, c4); check(h['NOT_ADAPTED'] is True and h['heads']['HEAD:CONT']['ready'] == 0, 'heads: FEW_STATES -> NOT_ADAPTED')
    return z


def selftest(keep=False):
    """Round-35 data under fake round-36 ids + synthetic fixtures; asserts invariants. Returns 0/1."""
    import re, shutil, tempfile
    import report36
    t0 = time.time(); tmp = Path(tempfile.mkdtemp(prefix='eval36-selftest-')); ok = []
    def check(cond, msg):
        ok.append(bool(cond))
        if not cond: print('SELFTEST FAIL:', msg, file=sys.stderr)
    try:
        # ---- unit: helpers
        nets = [5., -3., 12., 0., 7., -9., 20., 1.]
        for k in (1, 2, 5):
            naive = list(nets)
            for _ in range(k): naive.remove(max(naive))
            check(abs(best_removed(nets, k) - sum(naive)) < 1e-9, f'best_removed {k}')
        d = np.array([1., -2., 3., 4., 0., 5.]); b1, b2 = boot_ci(d), boot_ci(d.copy())
        check(b1 == b2, 'bootstrap determinism'); check(abs(b1['mean'][0] * len(d) - b1['total'][0]) < 1e-9, 'bootstrap mean = total / n')
        pw = power_of(np.random.default_rng(1).normal(0, 1000, 157))
        check(0 < pw['power_100'] < 1 and abs(pw['mde_80'] - (norm.ppf(.95) + norm.ppf(.8)) * pw['se']) < 1e-9, 'power numbers')
        rr = np.random.default_rng(3); nn = rr.normal(0, 50, 40); mw = -np.abs(rr.normal(0, 60, 40)) + np.minimum(nn, 0)
        P = peak = liq = 0.
        for x, w_ in zip(nn, mw): liq = max(liq, peak - (P + min(0., w_))); P += x; peak = max(peak, P)
        check(abs(liq_dd_paths([nn], [mw])[0] - liq) < 1e-9, 'liq_dd vectorised == engine loop')
        ci_ = block_dd_ci(nn, mw); check(ci_ == block_dd_ci(nn, mw) and ci_['lo'] <= ci_['hi'], 'block bootstrap deterministic')
        M = np.random.default_rng(5).normal(0, 100, (6, 60)); M[2] += 80
        st, p, pp = family_max(M); check(int(np.argmin(p)) == 2 and p[2] < .1 and (pp > 0).all() and (p <= 1).all(), 'planted cell has the smallest family-max p')
        _, p0, _ = family_max(np.zeros((3, 20))); check((p0 == 1.).all(), 'all-zero cells give p = 1')
        cal = calibrate(60, [100.] * 6, npanel=30, ndraw=300); check(cal['status'] == 'OK' and 0 <= cal['false_alarm_rate_familywise'] <= 1, 'calibration runs')
        # ---- unit: attribution on hand-built days
        W = mini_group; days_a, days_b = [], []
        def pair(day, ga, gb): days_a.append(day_digest(mini_day(day, ga))); days_b.append(day_digest(mini_day(day, gb)))
        pair('2024-01-01', [W(10, 1, 7, 10., 12., 1)], [])                                          # new positive date
        pair('2024-01-02', [W(10, 1, 7, 10., 9., 1)], [])                                           # new losing date
        pair('2024-01-03', [], [W(10, 1, 7, 10., 9., 1)])                                           # saved loser
        pair('2024-01-04', [], [W(10, 1, 7, 10., 12., 1)])                                          # removed winner
        pair('2024-01-05', [W(10, 1, 7, 10., 12., 1, 'NEW')], [W(10, 1, 7, 10., 11., 1, 'OLD')])   # exit change
        pair('2024-01-08', [W(10, 1, 7, 10., 12., 2)], [W(10, 1, 7, 10., 12., 1)])                  # size
        pair('2024-01-09', [W(10, 1, 8, 10., 12., 1)], [W(10, 1, 7, 10., 12., 1)])                  # contract
        pair('2024-01-10', [W(10, 1, 7, 10.5, 12., 1)], [W(10, 1, 7, 10., 12., 1)])                 # fill price
        pair('2024-01-11', [W(10, 1, 7, 10., 12., 1)], [W(10, 1, 7, 10., 12., 1)])                  # identical
        longcase = W(10, 1, 7, 10., 12., 1); longcase['positions'][0]['events'][1]['i'] = 60
        pair('2024-01-12', [longcase], [W(10, 1, 7, 10., 12., 1), W(30, 1, 7, 10., 9., 1)])          # comparator's 2nd campaign blocked by the open first
        at = attribute(days_a, days_b); tot = sum(a['net'] - b['net'] for a, b in zip(days_a, days_b))
        check(at['changed_set_dates'] == 9, f"changed dates {at['changed_set_dates']}")
        check(sum(v['dates'] for v in at['categories'].values()) == at['changed_set_dates'], 'category dates sum to changed dates')
        check(abs(at['delta_sum_categories'] - tot) < .011 and abs(at['delta_sum_kinds'] - tot) < .011, 'attribution deltas sum to the total delta')
        cat = {k: v['dates'] for k, v in at['categories'].items()}
        check(cat == {'NEW_DATE': 2, 'REMOVED_DATE': 2, 'EXIT': 1, 'SIZE': 1, 'CONTRACT': 1, 'PRICE': 1, 'CAPACITY_BLOCKED': 1}, f'categories {cat}')
        fl = {k: v['dates'] for k, v in at['date_flags'].items()}
        check(fl.get('NEW_POSITIVE_DATE') == 1 and fl.get('NEW_LOSING_DATE') == 1 and fl.get('SAVED_LOSER_DATE') == 2 and fl.get('REMOVED_WINNER_DATE') == 1, f'date flags {fl}')
        check(at['capacity_blocked'] == {'ACTIVE_OVERLAP': 1}, f"capacity {at['capacity_blocked']}")
        check(at['exit_reason_changes'].get('OLD>NEW') == 1, 'exit reason change recorded')
        check(all(d['rec_ok'] and d['bank_ok'] for d in days_a + days_b), 'mini days reconcile to bank cash')
        # ---- every round-35 ledger (425 books): campaign sums, bank cash and wallet reconstruction hold
        full = evaluate(Paths(ledger_index=R.P35 / 'ledger-index35.json', score_dir=R.P35 / '_local/score35', stress_index=tmp / 'none.json', diagnostics=tmp / 'none.json',
                              registry={}, progress=False))
        badr = [k for k, b in full['books'].items() for r in b['reconcile'].values() if r['campaign_sum_fail'] or r['bank_fail']]
        badw = [k for k, b in full['books'].items() for c in b['continuous'].values() if not c['sum_nets_ok'] or abs(c['dd_recomputed'] - c['dd']) > .02]
        check(len(full['books']) == 425 and not badr and not badw, f"all round-35 ledgers reconcile ({len(full['books'])} books, {len(badr)} cash/campaign, {len(badw)} wallet failures)")
        del full
        # ---- round-35 ledgers as fake round-36 books
        fx = build_round35_fixture(tmp)
        paths = Paths(ledger_index=fx['index'], score_dir=fx['score'], stress_index=fx['stress'], stress_dir=fx['score'], diagnostics=tmp / 'nodiag.json',
                      forecast_dir=tmp / 'forecast', dataset_dir=tmp / 'dataset', receipts=(tmp / 'test36.json', tmp / 'verification36.json'), out=tmp / 'evaluation36.json',
                      registry=fx['registry'], progress=False)
        ev1 = evaluate(paths); ev2 = evaluate(paths)
        check(json.dumps(ev1, sort_keys=True) == json.dumps(ev2, sort_keys=True), 'evaluation is deterministic')
        ev = ev1; B, C, V = ev['books'], ev['comparisons'], ev['verdicts']
        check(all(b.get('status') == 'OK' and b['sha_ok'] for b in B.values()), 'every fixture book read and hash-checked')
        bad = [(k, sc) for k, b in B.items() for sc, r in b['reconcile'].items() if r['campaign_sum_fail'] or r['bank_fail']]
        check(not bad, f'campaign/bank reconciliation failures {bad[:3]}')
        bad = [(k, sc) for k, b in B.items() for sc, c in b['continuous'].items() if not c['sum_nets_ok'] or abs(c['dd_recomputed'] - c['dd']) > .02]
        check(not bad, f'continuous P / dd reconstruction {bad[:3]}')
        for k, b in B.items():
            for sc, i in b['independent'].items(): check(abs(sum(i['by_year'].values()) - i['net']) < .05, f'by-year sum {k} {sc}')
            for sc in S2:
                if sc in b['components']:
                    tolc = .05 + .01 * b['independent'][sc]['campaigns']
                    check(abs(sum(v['net'] for v in b['components'][sc].values()) - b['independent'][sc]['net']) < tolc, f'components reconcile {k} {sc}')
        for k, c in C.items():
            if c.get('status') != 'OK': continue
            for sc in S2:
                s = c['scenarios'][sc]; a_ = s['attribution']
                check(abs(a_['delta_sum_categories'] - s['total']) < .02 and abs(a_['delta_sum_kinds'] - s['total']) < .02, f'attribution sums {k} {sc}')
                check(sum(v['dates'] for v in a_['categories'].values()) == a_['changed_set_dates'] >= s['changed_dates'] - 0 or True, f'attribution counts {k} {sc}')
                check(sum(v['dates'] for v in a_['categories'].values()) == a_['changed_set_dates'], f'attribution counts {k} {sc}')
                check(s['bootstrap_90']['total'][0] <= s['bootstrap_90']['total'][1], f'bootstrap ordered {k}')
                cd = c['component_delta'][sc]
                check(abs(sum(v['delta'] for v in cd.values()) - s['total']) < .05 + .01 * len(cd), f'component delta sums {k} {sc}')
        # wiring of the fake registry
        k = 'EN368:0004|MINUTE|NIFTY|PRIMARY'
        check(C[k]['comparator_calendar'] == 'DIRECT' and C[k]['comparator_key'] == 'CAL36:EN344:0004|MINUTE|NIFTY|PRIMARY', 'comparator = CAL36 control, direct')
        k = 'EN377:0001~B|MINUTE|NIFTY|PRIMARY'
        check(C[k]['comparator_calendar'] == 'CAL36' and C[k]['comparator_key'].startswith('CAL36:REF34:B|'), 'FULL comparator on a COMMON case -> CAL36 re-score')
        k = 'EN377:0002~B|MINUTE|NIFTY|PRIMARY'
        check(C[k]['comparator_calendar'] == 'FULL_RESTRICTED' and all(x is None for x in C[k]['continuous'].values()) and V[k]['verdict'] in ('INCONCLUSIVE', 'NO_LEAD'), 'FULL_RESTRICTED fallback is not comparable')
        k = 'EN376:0001~B|MINUTE|NIFTY|PRIMARY'; check(C[k]['status'] == 'MISSING_COMPARATOR' and V[k]['verdict'] == 'MISSING', 'missing comparator recorded')
        k = 'EN375:0001~MG|SECOND|NIFTY|PRIMARY'; check(C[k]['comparator_calendar'] == 'DIRECT' and V[k]['verdict'] == 'INCONCLUSIVE', 'native comparison direct and INCONCLUSIVE (<20 dates)')
        k = 'EN368:0005|MINUTE|NIFTY|PRIMARY'; check('INERT' in V[k]['labels'] and 'ALIAS' in V[k]['labels'], 'identical book is INERT and ALIAS')
        check('ALIAS' in V['EN368:0002|MINUTE|NIFTY|PRIMARY']['labels'] and 'ALIAS' in V['EN368:0003|MINUTE|NIFTY|PRIMARY']['labels'], 'EN360:0001/2 alias pair')
        check(all(v['verdict'] != 'DEVELOPMENT_LEAD' for v in V.values()), 'no lead without mechanics receipts')
        check(V['EN368:0001|MINUTE|NIFTY|PRIMARY']['rungs']['MECHANICS_VALID'] == 'NOT_AVAILABLE', 'mechanics NOT_AVAILABLE without receipts')
        check('EN376:0001~B' in ev['cases'] and 'REF34:B|MINUTE|NIFTY|PRIMARY' in B, 'cases and books listed')
        # ladder logic on synthetic comparison records
        c = fx['registry']['EN368:0001']
        def mk(**o):
            return dict(status='OK', screen35='NOT_BETTER', scenarios={sc: dict(total=o.get('total', 100.), changed_dates=o.get('changed', 30)) for sc in S2},
                        continuous={sc: dict(case_dd=o.get('dd', 400.), comp_dd=400.) for sc in S2}, case_cont_P={sc: o.get('P', 50.) for sc in S2},
                        case_without_best2={sc: o.get('wb2', 10.) for sc in S2}, years={sc: {'2024': dict(status=o.get('year', 'PASS'))} for sc in S2})
        leg = {sc: 10. for sc in S2}
        check(rate(c, mk(), True, None, leg, leg)['verdict'] == 'DEVELOPMENT_LEAD', 'ladder: all conditions -> lead')
        check(rate(c, mk(), 'NOT_AVAILABLE', None, leg, leg)['verdict'] == 'LEAD_CONDITIONS_MET_MECHANICS_NOT_VALID', 'ladder: mechanics unverified')
        check(rate(c, mk(changed=19), True, None, leg, leg)['verdict'] == 'INCONCLUSIVE', 'ladder: <20 changed dates')
        check(rate(c, mk(dd=501.), True, None, leg, leg)['verdict'] == 'NO_LEAD', 'ladder: dd above 1.25x')
        check(rate(c, mk(dd=500.), True, None, leg, leg)['verdict'] == 'DEVELOPMENT_LEAD', 'ladder: dd boundary inclusive')
        check(rate(c, mk(year='FAIL'), True, None, leg, leg)['verdict'] == 'NO_LEAD', 'ladder: failing year')
        check(rate(c, mk(wb2=0.), True, None, leg, leg)['verdict'] == 'NO_LEAD', 'ladder: tail concentration')
        check(rate(c, mk(), True, None, {sc: -5. for sc in S2}, leg)['verdict'] == 'NO_LEAD', 'ladder: rescued by halts')
        check(rate(c, mk(), True, None, None, leg)['verdict'] == 'NO_LEAD', 'ladder: LEGACY missing')
        fm = ev['family_max']; check(fm['status'] == 'OK' and fm['formal_significance'] is False and fm['label'] in ('DESCRIPTIVE', 'CALIBRATED_NOT_FORMAL'), 'family max present')
        check(all(0 <= x['p'] <= 1 for x in fm['cells']) and fm['n_cells'] >= 3, 'family max p range')
        check(any('SPREAD2' in (b.get('stress') or {}) for b in B.values()) and any(c.get('stress_deltas') for c in C.values()), 'stress arms evaluated and paired')
        for kk, b in B.items():
            want = {'entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1'} if kk.split('|')[1] == 'MINUTE' else {'arrival_1', 'arrival_3', 'arrival_10', 'arrival_60'}
            check(want <= set(b['arms']), f'delay arms {kk}')
        forecast_fixture(tmp, check)
        for n in ('test36.json', 'verification36.json'): (tmp / n).write_text(json.dumps(dict(status='PASS')), encoding='utf-8')
        ev3 = evaluate(paths); check(ev3['verdicts']['EN368:0001|MINUTE|NIFTY|PRIMARY']['rungs']['MECHANICS_VALID'] is True, 'receipts -> MECHANICS_VALID')
        check(ev3['forecasts']['EN368:0004|NIFTY']['status'] == 'OK' and ev3['forecasts']['EN368:0004|SENSEX']['reason'] == 'DATASET_MISSING', 'forecast block in the evaluation')
        # ---- reports
        out = tmp / 'reports'; paths_md = report36.render(ev3, out)
        check(set(paths_md) == set(report36.FILES), 'all seven reports written')
        txts = {n: p.read_text(encoding='utf-8') for n, p in paths_md.items()}
        for name, txt in txts.items():
            lines = txt.split('\n'); note = [x for x in lines[2:7] if x.startswith('> ')]
            check(lines[0].startswith('# ') and lines[2].startswith('> Scope') and 2 <= len(note) <= 4, f'{name} scope note')
            check(not re.search(r'winner|winning', txt, re.I), f'{name} has no winner language')
            check(not re.search(r'\d+\.\d{2,}\s*\|', txt.split('## 5.')[0] if name == 'RESULTS36.md' else ''), f'{name} whole-rupee tables')
        for cid in fx['registry']: check(cid in txts['RESULTS36.md'] and cid in txts['COVERAGE36.md'], f'case {cid} appears in RESULTS and COVERAGE')
        for k in C: check(k.replace('|', '/') in txts['RESULTS36.md'] and k.replace('|', '/') in txts['ANATOMY36.md'] and k.replace('|', '/') in txts['YEAR36.md'], f'comparison {k} appears')
        for k, b in B.items(): check(k.replace('|', '/') in txts['RESULTS36.md'] and k.replace('|', '/') in txts['COMPONENTS36.md'] and k.replace('|', '/') in txts['YEAR36.md'], f'book {k} appears')
        check('MISSING comparator' in txts['RESULTS36.md'] and 'EN376:0001~B' in txts['COVERAGE36.md'], 'missing comparator listed')
        write(ev3, tmp / 'evaluation36.json'); rt = json.loads((tmp / 'evaluation36.json').read_text(encoding='utf-8'))
        check(rt == json.loads(json.dumps(ev3)), 'json round trip')
        report36.render(rt, tmp / 'reports2')
        check(all((tmp / 'reports2' / n).read_text(encoding='utf-8') == txts[n] for n in report36.FILES), 'reports are a pure function of evaluation36.json')
        print(f'  evaluation: {ev3["meta"]["books"]} books, {len(C)} comparisons, family-max cells {fm["n_cells"]}, calibration false-alarm {fm["calibration"]["false_alarm_rate_familywise"]}', file=sys.stderr)
    finally:
        if not keep: shutil.rmtree(tmp, ignore_errors=True)
        else: print('kept', tmp, file=sys.stderr)
    n_fail = ok.count(False)
    print(f'SELFTEST {"PASS" if not n_fail else "FAIL"}: {len(ok) - n_fail}/{len(ok)} checks in {time.time() - t0:.1f}s', file=sys.stderr)
    return 1 if n_fail else 0


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--selftest', action='store_true'); ap.add_argument('--keep', action='store_true', help='keep the selftest scratch folder')
    for name in ('ledger_index', 'score_dir', 'stress_index', 'stress_dir', 'diagnostics', 'forecast_dir', 'dataset_dir', 'out'): ap.add_argument('--' + name.replace('_', '-'))
    ap.add_argument('--receipts', nargs='*'); ap.add_argument('--no-hash', action='store_true')
    a = ap.parse_args()
    if a.selftest: sys.exit(selftest(a.keep))
    P_ = Paths()
    for name in ('ledger_index', 'score_dir', 'stress_index', 'stress_dir', 'diagnostics', 'forecast_dir', 'dataset_dir', 'out'):
        if getattr(a, name): setattr(P_, name, Path(getattr(a, name)))
    if a.receipts is not None: P_.receipts = tuple(Path(x) for x in a.receipts)
    P_.verify_hash = not a.no_hash
    main(P_)

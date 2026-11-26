"""Render the EVAL36 evaluation into plain markdown tables (post-score, descriptive only).

    python -B report36.py                 # evaluation36.json (+ diagnostics36.json) -> RESULTS36.md ... COVERAGE36.md
    python -B report36.py --selftest      # runs the combined evaluate36/report36 selftest

Every case, book, comparison, alias, INERT/BLOCKED row and missing date is listed, failures
included. There is no ranking and no single best-cell table. Rupees are whole numbers.
"""
from pathlib import Path
import json, sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

# data keys keep EVAL36's names; the markdown uses neutral wording (no 'winner' language)
DISPLAY = (('REMOVED_WINNER', 'REMOVED_POSITIVE'), ('NEW_WINNER', 'NEW_POSITIVE'), ('SAVED_LOSER', 'SAVED_LOSING'), ('NEW_LOSER', 'NEW_LOSING'))
FILES = ('RESULTS36.md', 'YEAR36.md', 'ANATOMY36.md', 'COMPONENTS36.md', 'TRADE_CASE36.md', 'FORECAST36.md', 'COVERAGE36.md')
S2 = ('ordinary', 'adverse')
SCEN = ('ordinary', 'adverse', 'catastrophe')


# ------------------------------------------------------------------ formatting
def m(x):
    """Whole rupees."""
    return '-' if x is None else str(int(round(x)))


def f(x, nd=3):
    return '-' if x is None else (f'{x:.{nd}f}' if isinstance(x, float) else str(x))


def pr(a, b, fn=m):
    return ' / '.join('-' if v is None else fn(v) for v in (a, b))


def esc(x):
    return str(x).replace('|', '/').replace('\n', ' ')


def tab(headers, rows):
    out = ['| ' + ' | '.join(headers) + ' |', '|' + '|'.join('---' for _ in headers) + '|']
    for r in rows: out.append('| ' + ' | '.join(esc(c) for c in r) + ' |')
    return out


def ci(x, fn=m):
    return '-' if not x else f'[{fn(x[0])}, {fn(x[1])}]'


def span(ev):
    cal = (ev.get('coverage') or {}).get('full_calendar') or {}
    return '; '.join(f"{k.replace('|', ' ').lower()} {v['first']}..{v['last']} ({v['dates']} dates)" for k, v in sorted(cal.items())) or 'dates per ledger'


def head(ev, title, lines):
    """Title plus a 2-4 line scope note."""
    scope = [f'> Scope: development evidence on fully exposed history only ({span(ev)}); no row qualifies anything for live trading and no formal significance is claimed.',
             '> Fees and charges are included in every rupee figure (whole rupees). Independent = each date a fresh 30,000 wallet; continuous = one chronological wallet under the named controller (PRIMARY unless stated).']
    scope += ['> ' + l for l in lines]
    assert 2 <= len(scope) <= 4
    return [f'# {title}', ''] + scope + ['']


def key_parts(k): return k.split('|')


def case_kind(ev, cid): return (ev['cases'].get(cid) or {}).get('kind', '?')


def ordered_books(ev): return sorted(k for k, b in ev['books'].items() if b.get('status') == 'OK')


# ------------------------------------------------------------------ RESULTS36
def results(ev):
    L = head(ev, 'RESULTS36: every case, book and paired comparison', [
        'Verdict rungs follow EVAL36 (mechanics, forecast, development lead); PROSPECTIVE_EVIDENCE is never awarded. Family-maximum p-values are descriptive unless the calibration table says otherwise.',
        'Delay and stress arms are sums of independent adverse nets (stress: ordinary/adverse independent, ordinary continuous). Attribution is in ANATOMY36, years in YEAR36.'])
    V, C, B = ev['verdicts'], ev['comparisons'], ev['books']
    # 1. case verdicts
    L += ['## 1. Verdict by case (primary book: NIFTY minute PRIMARY, else native NIFTY PRIMARY)', '']
    rows = []
    for cid, c in sorted(ev['cases'].items()):
        pk = next((k for k in (f'{cid}|MINUTE|NIFTY|PRIMARY', f'{cid}|SECOND|NIFTY|PRIMARY') if k in V), None)
        if c['kind'] == 'DIAGNOSTIC' or pk is None:
            rows.append([cid, c['family'], c['kind'], '-', '-', '-', '-', 'DIAGNOSTIC' if c['kind'] == 'DIAGNOSTIC' else 'NO_BOOK', '-', '-', '-', '-', '-', '-']); continue
        v = V[pk]; cp = C.get(pk) or {}; s = cp.get('scenarios') or {}
        rows.append([cid, c['family'], c['kind'], pk.split('|', 1)[1], c['comparator'] or '-', cp.get('comparator_calendar', '-'),
                     'NA' if v['rungs']['MECHANICS_VALID'] == 'NOT_AVAILABLE' else v['rungs']['MECHANICS_VALID'], v.get('verdict', '-'),
                     ','.join(v.get('labels') or []) or '-', v.get('screen35', '-'),
                     pr((s.get('ordinary') or {}).get('total'), (s.get('adverse') or {}).get('total')),
                     pr((s.get('ordinary') or {}).get('changed_dates'), (s.get('adverse') or {}).get('changed_dates'), str), ','.join(v.get('failed') or []) or '-',
                     ' ; '.join(f"{k2.split('|')[1]}/{k2.split('|')[2]}:{V[k2].get('verdict')}" for k2 in sorted(V) if k2.split('|')[0] == cid and k2.split('|')[3] == 'PRIMARY' and k2 != pk) or '-'])
    L += tab(['Case', 'Fam', 'Kind', 'Book', 'Comparator', 'Cal', 'Mechanics', 'Verdict', 'Labels', 'Round-35 screen', 'Paired total ord/adv', 'Changed dates ord/adv', 'Unmet conditions', 'SENSEX / native alongside'], rows) + ['']
    L += ['Rungs: FORECAST_USEFUL is in FORECAST36; PROSPECTIVE_EVIDENCE is never awarded here.', '']
    # 2. every book
    L += ['## 2. Every book: totals', '']
    rows = []
    for k in ordered_books(ev):
        b = B[k]; i, c = b['independent'], b['continuous']
        g = lambda d, sc, name: (d.get(sc) or {}).get(name)
        rows.append([k, pr(g(i, 'ordinary', 'net'), g(i, 'adverse', 'net')), m(g(i, 'catastrophe', 'net')), pr(g(c, 'ordinary', 'P'), g(c, 'adverse', 'P')), m(g(c, 'catastrophe', 'P')),
                     pr(g(c, 'ordinary', 'dd'), g(c, 'adverse', 'dd')), pr(g(c, 'ordinary', 'halted'), g(c, 'adverse', 'halted'), str),
                     f"{g(c, 'ordinary', 'first_halt') or '-'} / {g(c, 'adverse', 'first_halt') or '-'}", b.get('origin') or '-'])
    L += tab(['Book', 'Indep net ord / adv', 'Indep cat', 'Cont P ord / adv', 'Cont cat', 'Cont dd ord / adv', 'Halts ord / adv', 'First halt ord / adv', 'Origin'], rows) + ['']
    L += ['## 3. Every book: activity and concentration', '']
    rows = []
    for k in ordered_books(ev):
        i = B[k]['independent']; o, a = i.get('ordinary') or {}, i.get('adverse') or {}
        rows.append([k, pr(o.get('funded_dates'), a.get('funded_dates'), str), pr(o.get('campaigns'), a.get('campaigns'), str),
                     pr(o.get('campaigns_positive'), o.get('campaigns_nonpositive'), str), pr(a.get('campaigns_positive'), a.get('campaigns_nonpositive'), str),
                     pr(o.get('gross'), o.get('fees')), pr(a.get('gross'), a.get('fees')), pr(o.get('unresolved'), a.get('unresolved'), str),
                     ' / '.join(m(o.get(x)) for x in ('without_best1', 'without_best2', 'without_best5')), ' / '.join(m(a.get(x)) for x in ('without_best1', 'without_best2', 'without_best5'))])
    L += tab(['Book', 'Funded dates ord / adv', 'Campaigns ord / adv', 'Pos / nonpos ord', 'Pos / nonpos adv', 'Gross / fees ord', 'Gross / fees adv', 'Unresolved ord / adv',
              'Net without best 1/2/5 ord', 'Net without best 1/2/5 adv'], rows) + ['']
    L += ['## 4. Every book: delay and stress arms (independent adverse; stress = ord indep / adv indep / ord continuous)', '']
    rows = []
    for k in ordered_books(ev):
        b = B[k]; arms = ' ; '.join(f'{a}={m(b["arms"][a])}' for a in sorted(b.get('arms') or {})) or '-'
        st = ' ; '.join(f"{a}={m(s['independent'].get('ordinary'))}/{m(s['independent'].get('adverse'))}/{m((s['continuous'].get('ordinary') or {}).get('P'))}" for a, s in sorted((b.get('stress') or {}).items())) or '-'
        rows.append([k, arms, st])
    L += tab(['Book', 'Delay arms', 'Stress arms'], rows) + ['']
    # 5. comparisons
    L += ['## 5. Paired comparisons (case minus comparator; same lane, index, controller)', '']
    rows = []
    for k in sorted(C):
        c = C[k]
        if c.get('status') != 'OK': rows.append([k, c['comparator'], c.get('comparator_calendar', '-'), 'MISSING comparator', '-', '-', '-', '-', '-', '-', '-', '-']); continue
        s = c['scenarios']; o, a = s['ordinary'], s['adverse']; pw = lambda sc: s[sc].get('power') or {}
        cn = c['continuous']; dd = lambda sc: (cn.get(sc) or {}).get('dd_ratio')
        rows.append([k, c['comparator'], c['comparator_calendar'], pr(o['total'], a['total']) + f" (cat {m(s['catastrophe']['total'])})",
                     ci((o.get('bootstrap_90') or {}).get('total')) + ' / ' + ci((a.get('bootstrap_90') or {}).get('total')), pr(o['mean'], a['mean']),
                     pr(o['changed_dates'], a['changed_dates'], str), pr(o.get('changed_set_dates'), a.get('changed_set_dates'), str),
                     pr(pw('ordinary').get('mde_80'), pw('adverse').get('mde_80')), pr(f(pw('ordinary').get('power_100'), 2), f(pw('adverse').get('power_100'), 2), str),
                     pr(f(dd('ordinary'), 2), f(dd('adverse'), 2), str) + ' ' + ('/'.join('in' if (cn.get(sc) or {}).get('reduction25_inside_ci') else 'out' if (cn.get(sc) or {}).get('reduction25_inside_ci') is False else '-' for sc in S2)),
                     (ev['verdicts'].get(k) or {}).get('verdict', '-') + ' | ' + c.get('screen35', '-')])
    L += tab(['Book', 'Comparator', 'Cal', 'Total delta ord / adv', 'Bootstrap 90% total ord / adv', 'Mean delta ord / adv', 'Changed dates (delta) ord / adv', 'Changed dates (set) ord / adv',
              'Detectable mean 80% ord / adv', 'Power +100 ord / adv', 'dd ratio ord / adv; 25% cut inside block CI', 'Verdict | round-35 screen'], rows) + ['']
    L += ['Continuous comparison and delay/stress deltas:', '']
    rows = []
    for k in sorted(C):
        c = C[k]
        if c.get('status') != 'OK': continue
        cn = c['continuous']; g = lambda sc, n: (cn.get(sc) or {}).get(n)
        rows.append([k, pr(g('ordinary', 'dP'), g('adverse', 'dP')), pr(g('ordinary', 'case_dd'), g('adverse', 'case_dd')), pr(g('ordinary', 'comp_dd'), g('adverse', 'comp_dd')),
                     pr(g('ordinary', 'comp_dd_block_ci90') and ci([g('ordinary', 'comp_dd_block_ci90')['lo'], g('ordinary', 'comp_dd_block_ci90')['hi']]), g('adverse', 'comp_dd_block_ci90') and ci([g('adverse', 'comp_dd_block_ci90')['lo'], g('adverse', 'comp_dd_block_ci90')['hi']]), str),
                     ' ; '.join(f'{a}={m(v)}' for a, v in sorted((c.get('delay_deltas') or {}).items())) or '-',
                     ' ; '.join(f"{a}={m(v['independent'].get('ordinary'))}/{m(v['independent'].get('adverse'))}/{m(v.get('continuous_ordinary'))}" for a, v in sorted((c.get('stress_deltas') or {}).items())) or '-'])
    L += tab(['Book', 'Cont P delta ord / adv', 'Case dd ord / adv', 'Comparator dd ord / adv', 'Comparator dd block 90% ord / adv', 'Delay-arm deltas', 'Stress deltas ord / adv / cont-ord'], rows) + ['']
    # 6. family max
    fm = ev.get('family_max') or {}
    L += ['## 6. Family-maximum sign-flip (NIFTY minute PRIMARY, ordinary)', '']
    if fm.get('status') != 'OK': L += [f"Not available ({fm.get('status')}).", '']
    else:
        cal = fm['calibration']
        L += [f"Cells {fm['n_cells']}, dates {fm['n_dates']}, draws {fm['draws']}, seed {fm['seed']}. Label for every p-value: {fm['label']}. Formal significance: {fm['formal_significance']}.",
              f"Calibration ({cal.get('panels')} synthetic panels, {cal.get('cells')} cells, {cal.get('dates')} dates): family-wise false-alarm rate at p <= 0.10 = {f(cal.get('false_alarm_rate_familywise'))}, cell-wise {f(cal.get('false_alarm_rate_cellwise'))}, limit {f(cal.get('limit'), 2)}; descriptive: {cal.get('descriptive')}.", '']
        L += tab(['Cell', 'Mean delta per date', 'Family-max p', 'p (+1)', 'Dates padded with 0'], [[c['case'], m(c['mean_delta']), f(c['p'], 4), f(c['p_plus1'], 4), (fm.get('padded_cells') or {}).get(c['case'], 0)] for c in fm['cells']]) + ['']
    return L


# ------------------------------------------------------------------ YEAR36
def year(ev):
    L = head(ev, 'YEAR36: calendar-year nets and the year rule', [
        'A year with fewer than 10 funded-union dates (union over the case and its comparator) is INCONCLUSIVE; a supported year fails if the case loses money or falls more than max(500, 10% of the comparator year) below it.'])
    B, C = ev['books'], ev['comparisons']
    L += ['## 1. Every book by year (independent / continuous)', '']
    rows = []
    for k in ordered_books(ev):
        b = B[k]
        for sc in S2:
            i = (b['independent'].get(sc) or {}).get('by_year') or {}; c = (b['continuous'].get(sc) or {}).get('by_year') or {}
            ys = sorted(set(i) | set(c))
            rows.append([k, sc, ' ; '.join(f'{y}: {m(i.get(y))} / {m(c.get(y))}' for y in ys)])
    L += tab(['Book', 'Scenario', 'Year: independent / continuous'], rows) + ['']
    L += ['## 2. Every comparison by year', '']
    rows = []
    for k in sorted(C):
        c = C[k]
        if c.get('status') != 'OK': rows.append([k, '-', '-', '-', '-', '-', '-', 'MISSING comparator']); continue
        for sc in S2:
            for y, t in sorted((c['years'].get(sc) or {}).items()):
                rows.append([k, sc, y, f"{t['funded_union']} / {t['dates']}", m(t['case']), m(t['comparator']), m(t['delta']), t['status'] + (' ' + ','.join(t['reasons']) if t['reasons'] else '')])
    L += tab(['Book', 'Scenario', 'Year', 'Funded-union / dates', 'Case net', 'Comparator net', 'Delta', 'Status'], rows) + ['']
    return L


# ------------------------------------------------------------------ ANATOMY36
CATS = ('NEW_DATE', 'REMOVED_DATE', 'CAPACITY_BLOCKED', 'ENTRY_SET', 'CONTRACT', 'PRICE', 'SIZE', 'EXIT', 'OTHER', 'NET_ONLY')


def anatomy(ev):
    L = head(ev, 'ANATOMY36: where each comparison gained or lost, date by date', [
        'Changed date = campaign sets differ or the day delta is non-zero; each changed date has exactly one mechanism category and the category deltas sum to the total delta. Campaign kinds are exclusive; capacity blocks are a proxy (open overlap or day budget), not a ledger flag.'])
    C = ev['comparisons']
    L += ['## 1. Attribution summary: every comparison and scenario', '']
    rows = []
    for k in sorted(C):
        c = C[k]
        if c.get('status') != 'OK': rows.append([k, '-', 'MISSING comparator'] + ['-'] * 9); continue
        for sc in S2:
            at = c['scenarios'][sc]['attribution']; ct = at['categories']; fl = at['date_flags']; kd = at['kinds']
            rows.append([k, sc, m(c['scenarios'][sc]['total']), str(at['changed_set_dates'])] + [f"{ct.get(x, {}).get('dates', 0)}/{m(ct.get(x, {}).get('delta', 0))}" for x in CATS[:9]] +
                        [' ; '.join(f"{n}:{v['dates']}/{m(v['delta'])}" for n, v in sorted(fl.items())) or '-',
                         ' ; '.join(f"{n}:{v['campaigns']}/{m(v['delta'])}" for n, v in sorted(kd.items())) or '-',
                         f"{sum(at['capacity_blocked'].values())}/{m(at['capacity_blocked_delta'])} {at['capacity_blocked']}" if at['capacity_blocked'] else '0',
                         ' ; '.join(f'{a}={n}' for a, n in sorted(at['exit_reason_changes'].items())) or '-'])
    L += tab(['Book', 'Scenario', 'Total delta', 'Changed dates (set)'] + [f'{x} dates/delta' for x in CATS[:9]] + ['Date flags (dates/delta)', 'Campaign kinds (campaigns/delta)', 'Capacity-blocked', 'Exit reason changes (comparator>case)'], rows) + ['']
    L += ['Date flags: NEW_POSITIVE_DATE / NEW_LOSING_DATE (comparator had no campaign), SAVED_LOSER_DATE (comparator <0, case >=0), REDUCED_LOSS_DATE, REMOVED_WINNER_DATE (comparator >0, case <=0), REDUCED_GAIN_DATE. Campaign kinds: NEW_*, REMOVED_WINNER, SAVED_LOSER, CHANGED_CONTRACT/PRICE/SIZE/EXIT/OTHER.', '']
    L += ['## 2. Every changed date (PRIMARY controller)', '']
    for k in sorted(C):
        c = C[k]
        if c.get('status') != 'OK' or c['controller'] != 'PRIMARY': continue
        ro = {r[0]: r for r in c['scenarios']['ordinary']['attribution']['rows']}; ra = {r[0]: r for r in c['scenarios']['adverse']['attribution']['rows']}
        L += [f'### {k.replace("|", "/")} vs {c["comparator_key"].replace("|", "/")} ({c["comparator_calendar"]})', '']
        if not ro and not ra: L += ['No changed date (INERT in both scenarios).', '']; continue
        rows = []
        for d in sorted(set(ro) | set(ra)):
            a, b = ro.get(d), ra.get(d)
            rows.append([d, m(a[1]) if a else '-', f'{m(a[2])} / {m(a[3])}' if a else '-', a[4] if a else '-', m(b[1]) if b else '-', f'{m(b[2])} / {m(b[3])}' if b else '-', b[4] if b else '-'])
        L += tab(['Date', 'Delta ord', 'Case / comparator ord', 'Mechanism ord', 'Delta adv', 'Case / comparator adv', 'Mechanism adv'], rows) + ['']
    L += ['## 3. Every changed campaign (PRIMARY controller)', '']
    for k in sorted(C):
        c = C[k]
        if c.get('status') != 'OK' or c['controller'] != 'PRIMARY': continue
        rows = [[sc, *r[:4], m(r[4]), m(r[5]), f'{r[6][0]}+{r[6][1]}' if r[6] else '-', f'{r[7][0]}+{r[7][1]}' if r[7] else '-']
                for sc in S2 for r in c['scenarios'][sc]['attribution']['campaign_rows']]
        L += [f'### {k.replace("|", "/")}', '']
        L += tab(['Scenario', 'Date', 'Campaign (bar|side|role)', 'Kind', 'Capacity block', 'Case net', 'Comparator net', 'Case lots init+add', 'Comparator lots init+add'], rows) + [''] if rows else ['No changed campaign.', '']
    return L


# ------------------------------------------------------------------ COMPONENTS36
def components(ev):
    L = head(ev, 'COMPONENTS36: source, side and role components', [
        'Component key = position origin (source) | CALL/PUT | campaign role. Component net = realized net minus unresolved premium debit and must sum back to each book\'s independent net (reconciliation column).'])
    B, C = ev['books'], ev['comparisons']
    L += ['## 1. Every book: component totals', '']
    rows = []
    for k in ordered_books(ev):
        b = B[k]
        for sc in S2:
            comp = (b.get('components') or {}).get(sc) or {}; tot = sum(v['net'] for v in comp.values()); net = (b['independent'].get(sc) or {}).get('net')
            rc = b['reconcile'].get(sc) or {}
            if not comp: rows.append([k, sc, '(no campaigns)', '0', '-', '-', '-', '-', 'OK' if abs((net or 0) - tot) < .05 else 'MISMATCH']); continue
            for ck, v in comp.items():
                rows.append([k, sc, ck, v['campaigns'], m(v['realized']), m(v['debit']), m(v['net']), m(v['fees']),
                             f"sum {m(tot)} vs net {m(net)}: " + ('OK' if abs((net or 0) - tot) < .05 and not rc.get('campaign_sum_fail') else 'CHECK')])
    L += tab(['Book', 'Scenario', 'Component', 'Campaigns', 'Realized', 'Unresolved debit', 'Net', 'Fees', 'Reconciliation'], rows) + ['']
    L += ['## 2. Every comparison: component deltas (case minus comparator)', '']
    rows = []
    for k in sorted(C):
        c = C[k]
        if c.get('status') != 'OK': rows.append([k, '-', 'MISSING comparator', '-', '-', '-', '-']); continue
        for sc in S2:
            cd = c['component_delta'].get(sc) or {}
            if not cd: rows.append([k, sc, '(no components)', '-', '-', '-', '0']); continue
            for ck, v in cd.items():
                rows.append([k, sc, ck, f"{v['case_campaigns']} / {v['comparator_campaigns']}", m(v['case']), m(v['comparator']), m(v['delta'])])
    L += tab(['Book', 'Scenario', 'Component', 'Campaigns case / comparator', 'Case net', 'Comparator net', 'Delta'], rows) + ['']
    return L


# ------------------------------------------------------------------ TRADE_CASE36
def trade_cases(ev):
    L = head(ev, 'TRADE_CASE36: explanatory campaigns', [
        'Per PRIMARY book: the three lowest-net, three highest-net and up to three unresolved campaigns of each scenario, with their fills by market bar index. Illustrations only: not a selection and not an executable record.',
        'Buys/sells show contract index, bar, price, lots (and reason). Net includes fees and any unresolved premium debit.'])
    T = ev['trade_cases']
    for k in sorted(T):
        t = T[k]
        L += [f'## {k.replace("|", "/")}', '']
        for sc in S2:
            z = t.get(sc) or {}; L += [f"{sc}: {z.get('campaigns', 0)} campaigns.", '']
            if not z.get('shown'): continue
            rows = [[r['day'], r['key'], r['comp'], m(r['net']), m(r['gross']), m(r['fees']), m(r['debit']), m(r['R0']), f"{r['init_lots']}+{r['add_lots']}",
                     ' '.join(f'j{b[0]}@{b[1]}:{b[2]}x{b[3]}' for b in r['buys']), ' '.join(f'j{s[0]}@{s[1]}:{s[2]}x{s[3]}({s[4]})' for s in r['sells']) or 'open'] for r in z['shown']]
            L += tab(['Date', 'Campaign', 'Component', 'Net', 'Gross', 'Fees', 'Unresolved debit', 'R0', 'Lots init+add', 'Buys', 'Sells'], rows) + ['']
    return L


# ------------------------------------------------------------------ FORECAST36
def forecast(ev, diag):
    L = head(ev, 'FORECAST36: model-family scores and the EN366 waterfall', [
        'Scores are on the common calendar (each index from its 41st date), chronological fits, adverse training labels. Proper score = Brier when class probabilities were stored, else squared error of the expected net against the base prediction.',
        'FORECAST_USEFUL = proper score better than base on at least 60% of dates and positive top-quintile net under ordinary and adverse labels. Scores are labels of counterfactual engine outcomes, not fills.'])
    F_ = ev['forecasts']
    L += ['## 1. Forecast scores by case and index', '']
    rows = []
    for k in sorted(F_):
        z = F_[k]
        if z.get('status') != 'OK': rows.append([k, z.get('spec', '-'), z.get('status'), z.get('reason', '-')] + ['-'] * 10); continue
        tq = z['top_quintile']
        sc = z.get('brier') or z.get('sqerr') or {}
        ll = z.get('log_loss') or {}
        im = z.get('index_move') or {}
        rows.append([k, z['spec'], 'OK', f"{z['scored_dates']} / {z['test_dates']} dates, {z['scored_actions']} actions", ','.join(f'{a}:{b}' for a, b in sorted(z['score_kinds'].items())),
                     f(z['share_dates_better'], 3), f"{f(sc.get('model'), 4)} / {f(sc.get('base'), 4)}", f"{f(ll.get('model'), 4)} / {f(ll.get('base'), 4)}",
                     pr(tq['ordinary']['mean_of_date_means'], tq['adverse']['mean_of_date_means']), str(z.get('cushion_known_dates')),
                     ','.join(f'{a}:{b}' for a, b in sorted(z['status_counts'].items(), key=lambda t: str(t[0]))),
                     f"{f(im.get('rmse_model'), 3)} / {f(im.get('rmse_zero'), 3)} / {f(im.get('rmse_unconditional'), 3)}" if im else '-',
                     (f"{(z['tail'] or {}).get('tail_in_top_quintile')}/{(z['tail'] or {}).get('tail_actions')}; false-alarm net ord {m(z['tail']['false_alarm_loss']['ordinary']['mean'])} adv {m(z['tail']['false_alarm_loss']['adverse']['mean'])}" if z.get('tail') else '-'),
                     str(z.get('FORECAST_USEFUL', '-'))])
    L += tab(['Case|index', 'Pickle spec', 'Status', 'Coverage', 'Score kinds', 'Share of dates better than base', 'Score model / base', 'Log loss model / base', 'Top-quintile net ord / adv (mean of date means)',
              'Dates with cushion', 'Pickle status counts', 'Index-move RMSE model / zero / unconditional (sigma)', 'EN369 tail hits; false-alarm net', 'FORECAST_USEFUL'], rows) + ['']
    L += ['## 2. Held-state heads (EN375-EN378)', '']
    rows = [[cid, ' ; '.join(f"{n}: {v.get('ready', '-')}/{v.get('dates', '-')} ready ({v.get('status', '')}{v.get('status_counts', '')})" for n, v in sorted(h['heads'].items())), str(h['NOT_ADAPTED'])]
            for cid, h in sorted(ev['heads'].items())]
    L += tab(['Case', 'Heads (READY dates / test dates)', 'NOT_ADAPTED'], rows) + [''] if rows else ['No head pickles referenced.', '']
    L += ['## 3. EN366 forecast-to-fill waterfall (diagnostic, no book)', '']
    e = (diag or {}).get('EN366') or (ev.get('diagnostics') or {}).get('EN366')
    if not e: L += ['diagnostics36.json not available.', '']
    else:
        rows = []
        for k in sorted(e):
            z = e[k]
            for sc in S2:
                s = z[sc]; c = s['counts']; fc = s['forecasts']
                rows.append([k, z['H'], z['population'], sc, f"{c.get('actions')} / {c.get('filled', 0)} / {c.get('not_filled', 0)}", m(c.get('entry_slippage')), m(c.get('post_fill_move')), m(c.get('fees')), m(c.get('net')),
                             ','.join(f'{a}:{b}' for a, b in sorted(s['reasons'].items())) or '-', f"{s['funded_days']} / {s['calendar_days']} / {s['zero_trade_days']}",
                             ' ; '.join(f"{n}: mean pred {m(v['mean_pred'])} real {m(v['mean_real'])} rmse {m(v['rmse'])} n {v['n']}" for n, v in sorted(fc.items()) if v) or '-',
                             f"call {m((s['fixed_call'] or {}).get('total'))} (n {(s['fixed_call'] or {}).get('n')}); random {m((s['random_side'] or {}).get('total'))} (n {(s['random_side'] or {}).get('n')})",
                             ' / '.join(m(x) for x in s['best_two_days'])])
        L += tab(['Population|index', 'Horizon', 'Population', 'Scenario', 'Actions / filled / not filled', 'Entry slippage (ask to fill)', 'Post-fill move', 'Fees', 'Net', 'Management reasons', 'Funded / calendar / zero-trade dates',
                  'Forecast errors vs realized (EC2 velocity, zero, base rate)', 'Fixed-call and random-side action sets', 'Best two dates'], rows) + ['']
    return L


# ------------------------------------------------------------------ COVERAGE36
def coverage(ev, diag):
    L = head(ev, 'COVERAGE36: what was and was not scored', [
        'Every registered case with its expected and present books, comparator route, missing books and dates, aliases, INERT and blocked rows, mechanics receipts and the EN372 native diagnostic.',
        'MISSING means the file or comparator is absent from the index, not that a result was zero.'])
    cov, V, C = ev['coverage'], ev['verdicts'], ev['comparisons']
    L += [f"Books in index {cov['books_in_index']}; read OK {cov['books_ok']}; cases registered {cov['cases']}; hash failures {len(cov['hash_failures'])}; unregistered keys {len(cov['unregistered_keys'])}.", '']
    L += ['## 1. Every case', '']
    present = {}
    for k in ev['books']: present.setdefault(k.split('|')[0], []).append(k)
    mech = ev['mechanics']; rows = []
    for cid, c in sorted(ev['cases'].items()):
        ks = sorted(present.get(cid, [])); modes = sorted({C[k].get('comparator_calendar', '-') for k in ks if k in C}); miss = cov['missing_books'].get(cid, [])
        pk = next((k for k in (f'{cid}|MINUTE|NIFTY|PRIMARY', f'{cid}|SECOND|NIFTY|PRIMARY') if k in V), None)
        labs = (V.get(pk, {}).get('labels') or []) if pk else []
        rows.append([cid, c['family'], c['kind'], ','.join(c['lanes']) or '-', c['calendar'], ','.join(c['controllers']), c['comparator'] or '-', ','.join(modes) or '-', len(ks), len(miss),
                     ','.join(x.split('|', 1)[1] for x in miss[:6]) + (' ...' if len(miss) > 6 else ''), ','.join(labs) or '-', str(mech.get(str(c['family']), 'NA'))])
    L += tab(['Case', 'Fam', 'Kind', 'Lanes', 'Calendar', 'Controllers', 'Comparator', 'Comparator route', 'Books present', 'Books missing', 'Missing (first)', 'Labels', 'Mechanics'], rows) + ['']
    L += ['## 2. Comparisons without a comparator book', '']
    rows = [[k, c['comparator'], ' ; '.join(c.get('tried') or [])] for k, c in sorted(C.items()) if c.get('status') != 'OK']
    L += tab(['Book', 'Comparator', 'Keys tried'], rows) + [''] if rows else ['None.', '']
    L += ['## 3. Missing dates (book dates against the expected calendar)', '']
    rows = [[k, len(v), ','.join(v[:8]) + (' ...' if len(v) > 8 else '')] for k, v in sorted(cov['date_gaps'].items())]
    L += tab(['Book', 'Missing dates', 'First missing'], rows) + [''] if rows else ['None.', '']
    mm = [[k, c['date_mismatch']['common'], ','.join(c['date_mismatch']['only_case'][:5]) or '-', ','.join(c['date_mismatch']['only_comparator'][:5]) or '-'] for k, c in sorted(C.items())
          if c.get('status') == 'OK' and (c['date_mismatch']['only_case'] or c['date_mismatch']['only_comparator'])]
    L += ['Date mismatches between a case and its comparator:', ''] + (tab(['Book', 'Common dates', 'Only in case', 'Only in comparator'], mm) if mm else ['None.']) + ['']
    L += ['## 4. Aliases (identical ordinary and adverse day nets)', '']
    rows = [[k, ','.join(v['with_']), 'all-zero' if v['all_zero'] else 'non-zero'] for k, v in sorted(cov['alias_groups'].items())]
    L += tab(['Book', 'Identical to', 'Type'], rows) + [''] if rows else ['None.', '']
    L += ['## 5. INERT, BLOCKED, NOT_ADAPTED and other labels (every labelled book)', '']
    rows = [[k, ','.join(v['labels']), v.get('verdict', '-')] for k, v in sorted(V.items()) if v.get('labels')]
    L += tab(['Book', 'Labels', 'Verdict'], rows) + [''] if rows else ['None.', '']
    L += ['## 6. Verdict detail for every book with a comparator', '']
    rows = [[k, v.get('verdict', '-'), v.get('changed_dates', '-'), ','.join(v.get('failed') or []) or '-', ','.join(v.get('not_evaluable') or []) or '-', ','.join(v.get('year_failures') or []) or '-',
             ','.join(v.get('inconclusive_years') or []) or '-', ','.join(v.get('flags') or []) or '-', str(v.get('lead_conditions_met', '-'))] for k, v in sorted(V.items()) if v.get('conditions') is not None and v.get('verdict') not in ('REFERENCE', 'DIAGNOSTIC')]
    L += tab(['Book', 'Verdict', 'Changed dates (min ord/adv)', 'Unmet conditions', 'Not evaluable', 'Year failures', 'Inconclusive years', 'Flags', 'All lead conditions met'], rows) + ['']
    L += ['## 7. Calendars found in the index', ''] + tab(['Lane|index', 'Dates', 'First', 'Last'], [[k, v['dates'], v['first'], v['last']] for k, v in sorted(cov['full_calendar'].items())]) + ['']
    L += ['## 8. Mechanics receipts by family', ''] + tab(['Family', 'MECHANICS_VALID'], [[k, str(v)] for k, v in sorted(mech.items(), key=lambda t: int(t[0]))]) + ['']
    L += ['## 9. EN372 native feasibility (diagnostic, no book)', '']
    e = (diag or {}).get('EN372') or (ev.get('diagnostics') or {}).get('EN372')
    if not e: L += ['diagnostics36.json not available.', '']
    else:
        L += [f"Verdict {e.get('verdict')}; native dates {e.get('native_dates')}.", '']
        rows = [[k, v['events'], v['lost_to_latency'], v['data_absent']] for k, v in sorted((e.get('sessions') or {}).items())]
        L += tab(['Cohort|date|service s|receipt lag s', 'Events', 'Lost to latency (cap held at event, not at service)', 'Data absent'], rows) + ['']
    return L


# ------------------------------------------------------------------ driver
def render(ev, out_dir, diag=None):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    if diag is None: diag = ev.get('diagnostics')
    docs = dict(zip(FILES, (results(ev), year(ev), anatomy(ev), components(ev), trade_cases(ev), forecast(ev, diag), coverage(ev, diag))))
    paths = {}
    for name, lines in docs.items():
        txt = '\n'.join(lines).rstrip() + '\n'
        for a, b in DISPLAY: txt = txt.replace(a, b)
        p = out_dir / name; p.write_text(txt, encoding='utf-8', newline='\n'); paths[name] = p
    return paths


def main(eval_path=None, out_dir=None, diag_path=None):
    eval_path = Path(eval_path or HERE / 'evaluation36.json'); out_dir = Path(out_dir or HERE); diag_path = Path(diag_path or HERE / 'diagnostics36.json')
    ev = json.loads(eval_path.read_text(encoding='utf-8'))
    diag = json.loads(diag_path.read_text(encoding='utf-8')) if diag_path.exists() else None
    paths = render(ev, out_dir, diag)
    print('REPORT36 wrote', ', '.join(sorted(paths)), file=sys.stderr)
    return paths


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        import evaluate36
        sys.exit(evaluate36.selftest())
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--selftest', action='store_true'); ap.add_argument('--eval'); ap.add_argument('--out-dir'); ap.add_argument('--diagnostics')
    a = ap.parse_args()
    main(a.eval, a.out_dir, a.diagnostics)

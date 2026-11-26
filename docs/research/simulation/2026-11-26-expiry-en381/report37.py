"""Summarize all registered families, exact comparisons, and separately scored overlays."""
from collections import defaultdict

import evidence37 as Evidence
import replay37 as L
from replay37 import HERE, R

CORE = 'results.json'
DATA_FILES = ('volume-results.json', 'morning-results.json', 'residual-results.json',
              'book-results.json', 'portfolio-results.json')
FILL = ('ordinary', 'adverse')


def money(v):
    if v is None:
        return '—'
    return f"{v:+,.2f}"


def reports():
    core = R.read(HERE / CORE)
    all_books = {}
    for key, src in core['books'].items():
        out = core['books'][src['reuse']] if 'reuse' in src else src
        all_books[key] = out['arms']
    for name in DATA_FILES:
        studies = R.read(HERE / name)
        for key, row in studies.items():
            arms = row.get('arms', row.get('summary'))
            if arms is not None:
                all_books[key] = arms
    return core, all_books


def scorable(key, fid):
    if not key.split('|', 1)[1].startswith(fid + ':'):
        return False
    if fid in ('EN405',):
        return key.endswith('|MAIN')
    if fid == 'EN407':
        return key.endswith('|B|MATCHED_CONTRACT')
    if fid in ('EN409', 'EN410'):
        return True
    return '|FIT' in key and ('|BASE_LEASE37|' in key or '|H_SAFE37|' in key)


def list_entries(all_books, family, u=None):
    result = []
    fid = family['id']
    for key, row in all_books.items():
        und = key.split('|')[0]
        if (u is None or und == u) and scorable(key, fid):
            result.append((key, row))
    return result


def best_standalone(rows):
    return max(rows, key=lambda z: (min(z[1][arm]['net'] for arm in FILL), z[0])) if rows else None


def forecast_table():
    forecast = R.read(HERE / 'forecast-results.json')['index']
    out = {}
    for family in ('EN399', 'EN401', 'EN402', 'EN403'):
        out[family] = {}
        for u in ('NIFTY', 'SENSEX'):
            candidates = [(k, v) for k, v in forecast.items() if k.startswith(f'{u}|{family}:') and len(k.split(':')) == 2]
            evidence = [(k, v) for k, v in candidates if all(v['stats'][a]['top_net'] is not None for a in FILL)]
            best = max(evidence, key=lambda x: min(x[1]['stats'][a]['top_net'] for a in FILL)) if evidence else None
            out[family][u] = dict(fitted=sum(bool(v['stats']['ordinary']['fit_days']) for k, v in candidates),
                                  cells=len(candidates), best=best,
                                  positive_both=sum(min(v['stats'][a]['top_net'] for a in FILL) > 0 for k, v in evidence))
    return out


def case_status(all_books, forecast):
    pending = {
        'EN391': 'No sealed historical weights, constituents and receipt clocks.',
        'EN392': 'No sealed dated sector and component contribution feed.',
        'EN393': 'No sealed original release/first-receipt/revision evidence.',
        'EN394': 'The inherited quote case lacks usable futures depth across independent expiries.',
        'EN395': 'A recorded option-depth case cannot meet the historical support floor.',
        'EN396': 'Both weighted-basket receipt clocks and synchronous depth are missing.',
        'EN397': 'Publication age for historical OI is unavailable.',
    }
    out = {}
    for f in L.proposal():
        fid = f['id']
        status = 'SCORED'
        why = 'See the per-cell books, controls and stress arms.'
        if fid in pending:
            status, why = 'BLOCKED_DATA', pending[fid]
        elif fid == 'EN404':
            status, why = 'BLOCKED_SUPPORT', 'B has six and three funded dates at most in the adverse 50-date fit windows for NIFTY and SENSEX respectively.'
        elif fid == 'EN406':
            status, why = 'BLOCKED_SUPPORT', 'Fixed B has too few independent funded dates for marginal payoff training. New-source marginal labels were not built.'
        elif fid == 'EN408':
            status, why = 'FIXED_CONTROL_REUSED', 'B/L matched fixed-cap controls are scored. The exact-quantity adaptive estimator is unsupported in those domains.'
        elif fid in forecast:
            status = 'ACTION_DIAGNOSTIC_FAIL' if any(v['fitted'] for v in forecast[fid].values()) else 'BLOCKED_SUPPORT'
            why = ('Every fitted setting lost in the top-ranked group under both fill proxies. Funded model admissions stayed gated.'
                   if status == 'ACTION_DIAGNOSTIC_FAIL' else 'The fixed EN381:0002 direction-source action pool did not support a chronological fit.')
        elif fid == 'EN400':
            status, why = 'PARTIAL_COVERAGE', '151 complete NIFTY morning sessions. SENSEX has zero complete morning sessions.'
        counts = {}
        for u in ('NIFTY', 'SENSEX'):
            candidates = list_entries(all_books, f, u)
            best = best_standalone(candidates)
            if best:
                k, a = best
                counts[u] = dict(selected_summary=k,
                    ordinary=a['ordinary']['net'], adverse=a['adverse']['net'],
                    ordinary_without_best_two=a['ordinary']['without_best_2'],
                    adverse_without_best_two=a['adverse']['without_best_2'],
                    positive_in_both=sum(min(r[a]['net'] for a in FILL) > 0 for _, r in candidates),
                    positive_without_two_in_both=sum(min(r[a]['without_best_2'] for a in FILL) > 0 for _, r in candidates))
        out[fid] = dict(title=f['title'], status=status, reason=why,
                        registered_cells=[c['id'] for c in f['cells']], book_summary=counts)
    return out


def payout_detail():
    tables = {}
    for bundle, key, path, h in Evidence.new_archives():
        if bundle not in ('core', 'volume', 'morning', 'book', 'residual', 'portfolio'):
            continue
        z = R.read(path)
        if bundle == 'core' or bundle == 'portfolio':
            source = z['arms']
        elif bundle == 'book':
            source = z['days']
        else:
            source = z
        result = {}
        for a in FILL:
            days = source[a]
            if isinstance(days, dict):
                days = days.get('days', days.get('rows'))
            values = [d['net'] for d in days]
            dated = sorted(((d['net'], d['day']) for d in days), reverse=True)
            biggest = sorted((d for d in days if d['orders']), key=lambda d: (-d['net'], d['day']))[:3]
            components = defaultdict(lambda: dict(net=0, gross=0, fees=0, orders=0))
            for d in days:
                for e in d['orders']:
                    role = e.get('role') or (e.get('action') or {}).get('source_id') or 'main'
                    sign = 1 if e['side'] == 'SELL' else -1
                    c = components[role]
                    c['gross'] += sign * e['premium']
                    c['net'] += sign * e['premium'] - e['fees']
                    c['fees'] += e['fees']
                    c['orders'] += 1
            assert abs(sum(c['net'] for c in components.values()) - sum(values) * 100) <= 1
            windows = [dict(first=days[i - 19]['day'], last=days[i]['day'], net=round(sum(values[i - 19:i + 1]), 2))
                       for i in range(19, len(days))]
            result[a] = dict(components_paise=components, rolling_20=windows, without_best_1_2_5={
                str(n): round(sum(values) - sum(v for v, _ in dated[:n]), 2) for n in (1, 2, 5)},
                largest_dates=[dict(day=d['day'], net=d['net'], orders=d['orders']) for d in biggest])
        tables[key] = result
    R.atomic(HERE / 'anatomy-and-components.json', R.clean(tables))
    return tables


def explain_b_size(lines, all_books, core, detail):
    u = 'NIFTY'
    key = 'NIFTY|EN407:0006|B|MATCHED_CONTRACT'
    s = all_books[key]
    b = core['references'][u]['B']
    lines += ['## What changed when B bought more', '',
              '| NIFTY comparison | Ordinary | Adverse |', '|---|---:|---:|',
              f"| Original B, modeled independent sessions | {money(b['ordinary']['independent'])} | {money(b['adverse']['independent'])} |",
              f"| EN407 fixed original contract, affordable lots at ₹5,000 | {money(s['ordinary']['net'])} | {money(s['adverse']['net'])} |",
              f"| EN407 net excluding its two best dates | {money(s['ordinary']['without_best_2'])} | {money(s['adverse']['without_best_2'])} |",
              f"| EN407 continuous ₹22,000-floor marked drawdown | {s['ordinary']['PRIMARY']['marked_drawdown']:,.2f} | {s['adverse']['PRIMARY']['marked_drawdown']:,.2f} |", '',
              f"On the studied 2026 dates, the comparable ordinary standalone results were ₹{b['ordinary']['net_2026']:,.2f} for B and ₹{s['ordinary']['years']['2026']:,.2f} in the larger initial-size cell. The entry-delay arm of that larger cell returned ₹{s['initial_plus1']['net']:,.2f}, the extra-half-spread arm ₹{s['spread_plus_half']['net']:,.2f}, and the adverse OHLC catastrophe proxy {money(s['catastrophe']['net'])}.",
              'The original contract is chosen at ₹2,500 in the matched lane. The higher initial reserve changes exact lot counts and fees. This result is a capital comparison with paid adds disabled. It does not show that a new entry process predicted more profitable dates.', '']
    ordinary = detail[key]['ordinary']['largest_dates']
    lines += ['Largest ordinary dates in that EN407 cell', '',
              '| Date | Net | Filled orders |', '|---|---:|---:|']
    for d in ordinary:
        lines.append(f"| {d['day']} | {money(d['net'])} | {len(d['orders'])} |")
    lines.append('')


def report():
    core, books = reports()
    forecasts = forecast_table()
    states = case_status(books, forecasts)
    R.atomic(HERE / 'family-status.json', R.clean(states))
    detail = payout_detail()
    base = core['references']['NIFTY']['B']
    lines = ['# Round 37 expiry research results', '',
             '**No tested shared-wallet policy earned successor status.** Every EN409 and EN410 PRIMARY wallet finished below B under both fill models on its own index. The fixed profiles spent capital on weak auxiliary entries. Reserving capital and using prior-only selection reduced some of the damage, with the loss of after-cost expectancy still dominating.',
             '',
             'Dev only. All monetary amounts are modeled rupees net of the frozen normalized charges. The main panel contains 197 NIFTY and 63 SENSEX expiry sessions. All dates were exposed to earlier research. The exact historical option lot, broker tariff, receipt depth and queue are unverified outside the documented evidence.', '',
             f"B is the NIFTY trend reference. Its full-panel ordinary book returned ₹{base['ordinary']['independent']:,.2f}; the ordinary 2026 slice returned ₹{base['ordinary']['net_2026']:,.2f}. L and P21 are separate archived comparisons.", '',
             '## Every planned family', '',
             'The displayed money is the cell selected for summary by larger minimum of ordinary and adverse after-cost net. It is descriptive on the exposed panel. The linked indexes retain every scored cell and control.', '',
             '| Family | Planned cells | Status | NIFTY O/A | SENSEX O/A |', '|---|---:|---|---:|---:|']
    for fid, state in states.items():
        b = state['book_summary']
        values = [' / '.join(money(b[u][a]) for a in FILL) if u in b else '—' for u in ('NIFTY', 'SENSEX')]
        lines.append(f"| {fid} {state['title']} | {len(state['registered_cells'])} | {state['status']} | {' | '.join(values)} |")
    lines += ['', 'The machine receipt identifies each displayed cell and every blocked reason. EN406 and EN408 were gated at the actual B/L policy support and exact-quantity requirements. Seven input-dependent families remain data-blocked. EN411–420 remain closed.', '',
              '## Forecast checks', '',
              '| Family and index | Fitted cells | Top-group net O/A | Cells positive under both |', '|---|---:|---:|---:|']
    for fam, rows in forecasts.items():
        for u, v in rows.items():
            got = v['best']
            net = '—' if not got else ' / '.join(money(got[1]['stats'][a]['top_net']) for a in FILL)
            lines.append(f"| {fam} {u} | {v['fitted']}/{v['cells']} | {net} | {v['positive_both']} |")
    lines += ['', 'The top group is a retrospective ranking check on one-lot actions. The minute-by-minute threshold is learned from older dates, and the forecast artifacts retain its proposed rows. Those rows can overlap and are evaluated before account scheduling.', '']
    explain_b_size(lines, books, core, detail)
    portfolio = R.read(HERE / 'portfolio-results.json')
    lines += ['## One account', '', '| NIFTY case | Aux-selected dates | PRIMARY continuous O/A | 2026 independent O/A | B order paths changed O/A |',
              '|---|---:|---:|---:|---:|']
    for k, row in portfolio.items():
        if not k.startswith('NIFTY|'):
            continue
        a = row['arms']
        result = ' / '.join(money(a[x]['PRIMARY']['net']) for x in FILL)
        year = ' / '.join(money(a[x]['years'].get('2026')) for x in FILL)
        changes = ' / '.join(str(len(a[x]['changed_B_dates'])) for x in FILL)
        lines.append(f"| {k.split('|')[1]} | {row['days_with_aux']} | {result} | {year} | {changes} |")
    lines.extend(['', 'Use the complete ledger for ordinary and adverse same-calendar comparisons and the separate sizing controllers. Prior selection uses preceding dates only. It does not promote an exact B alias into a new source.', '',
                  'SENSEX EN410:0003 under the legacy controller improved on the matched B comparison under both fills. It still lost ₹1,241.25 ordinary and ₹1,549.93 adverse. The same setting lost ₹6,306.66 and ₹6,045.18 under PRIMARY.',
                  '',
                  '## Lessons and remaining evidence', '',
                  '- More entries introduced many more losing dates. EN381 gained overall in one NIFTY setting while losing in the studied 2026 sessions. EN387 and the strongest EN386 reversal cell relied on rare winners. Every positive core source failed the two-best-date removal check under at least one fill model.',
                  '- EN401–403 all lost on their highest-ranked groups under both fill models. The bottleneck remained the option payoff after costs. EN399 and EN404 exposed actual support limits, which cannot be solved by counting overlapping action or state rows as independent campaigns.',
                  '- B sizing made a small number of profitable paths much larger. The higher marked drawdown, lost gains under delayed entry and negative catastrophe result make the capital trade-off material.',
                  '- Seven data-dependent families require genuine point-in-time data. EN406 and adaptive EN408 require policy-matched quantity-specific support. Some registered controls and independent rechecks are missing. EN411–420 were not opened.',
                  '',
                  '## Evidence, execution and verification', ''])
    checks = core['checks']
    labels = R.read(HERE / 'action-label-index.json')
    archive = R.read(HERE / 'archive-restore.json')
    lines += [f"- Reconciled {checks['orders']:,} filled orders, {checks['days']:,} daily records and {checks['wallets']:,} wallet paths in {checks['unique_ledgers']} unique first-slice source books. Rebuilt 1,122,925 low/close valuation pairs separately.",
              f"- Built {sum(v['actions'] for v in labels.values()):,} distinct dated actions. Each uses six policy labels and two fill models. The fixed three-minute single-action hindsight bound and its missing coverage are documented.",
              '- B, L, P21 and V0 replayed by complete record equality on twelve books. Ancestral E03.2 daily net reproduced on 2024–25 NIFTY under three fills. The EN376–378 repair preserved former ledgers, checked original full-record parity and recomputed linear values from archived coefficients on actual supported reads. The additional EN375 audit checked 879 model-driven decisions across 44 archived minute books.',
              f"- Verified {sum(archive['counts'].values()):,} archive members by SHA-256 and restored a representative decoded ledger from each bundle.",
              '- Reports cover the registered controls and the available data tier. Some requested ablations, full action-path independent model reconstruction, inferential power calibration, exchange-order identity and forward qualification remain outside this run.',
              '', '## Evidence files', '',
              '- [Every family and cell status](family-status.json)',
              '- [Core source books and verification](results.json), [raw ledger index](ledger-index.json), [order, mark, picker and zero-premium audit](mark-and-risk-verification.json), [doubled synthetic spread](double-spread-results.json)',
              '- [Futures volume](volume-results.json), [morning coverage](morning-freeze.json), [morning outcomes](morning-results.json), [option residual](residual-results.json)',
              '- [B/L sizing and winner-stall](book-results.json), [held and allocation support](domain-support.json), [single-account results](portfolio-results.json)',
              '- [Policy repair](repair-results.json), [bank decision audit](bank-model-check.json), [comparator parity](reference-parity.json), [forecasts](forecast-results.json), [action labels](action-label-index.json), [hindsight opportunity bound](opportunity-gap.json)',
              '- [Rolling periods, components, and dated trade examples](anatomy-and-components.json), [archive restore](archive-restore.json), [commands and reproduction](COMMANDS.md)', '']
    (HERE / 'REPORT.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    report()

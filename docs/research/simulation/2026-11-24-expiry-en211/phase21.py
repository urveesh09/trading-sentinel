"""Phase zero (before any money is read): activation, exit precedence, affordability and duplicate paths.

Runs every cell and its registered comparator on ADVERSE independent sessions (and, for the delay-targeted
EN213/EN223, on the initial-only and joint one-bar delay arms) and keeps ONLY path identity and counts:
changed campaigns/days/years, activated changed states, mechanism counts, exit-precedence counts, entry-skip
reasons and cross-cell duplicate paths. No net, P&L, wallet or price figure is written or printed (asserted).
Labels are fixed before scoring: BASE_ALIAS / REFERENCE_ALIAS / NOT_IDENTIFIED / ACTIVATION_LIMITED /
BELOW_SUPPORT_FLOOR / ACTIVE. No cell is revised after these counts.
"""
from collections import Counter, defaultdict
import json
import round21 as V
import families21 as F, engine21 as E, evaluate21 as EV, run21 as Q
R = V.P18.R
COHORTS = ('NIFTY', 'SENSEX', 'SENSEX_TRANSPORT')
FORBIDDEN = ('net', 'pnl', 'wallet', 'price', 'cash', 'premium', 'profit', 'loss')
ARMS = dict(adverse={}, initial_plus1=dict(entry_delay=1, add_delay=0), joint_plus1=dict(entry_delay=1))


def no_money(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            assert path.endswith('/mechanisms') or path.endswith('/exit_reasons') or not any(w in k.lower() for w in FORBIDDEN), path + '/' + k
            no_money(v, path + '/' + k)
    elif isinstance(o, list):
        for v in o: no_money(v, path)


def main():
    books, _ = Q.load(); reg = F.registry(); by = {c.id: c for c in reg}; cells = [c for c in reg if c.kind == 'CELL']
    refs = {F.signature(by['REF21:' + k]) for k in ('P21', 'LEAD18', 'NO_ADD')}; memo = {}

    def days(c, u, arm='adverse'):
        k = (u, F.signature(c), arm)
        if k not in memo:
            b = Q.budget0(F.settings(c)); memo[k] = [E.run_day(t, c, 'adverse', 30000, b, **ARMS[arm]) for t in books[u]]
        return memo[k]

    def counts(c, u, arm):
        a = days(c, u, arm); b = days(by[c.comparator], u, arm); p = EV.pair(a, b)
        mech = Counter(m['kind'] for d in a for g in d['groups'] for m in g['mechanisms'])
        exits = Counter(next((m['kind'] for m in g['mechanisms'] if m['kind'].startswith('EXIT_')), 'NONE') for d in a for g in d['groups'])
        skip = Counter(z['reason'] for d in a for z in d.get('diag20', []) if z['kind'] == 'ENTRY_SKIP')
        resc = Counter(z['kind'] + ':' + z.get('reason', '') for d in a for z in d.get('diag21', []))
        eligible_tail = sum(1 for d in a for g in d['groups'] if len(g['positions']) > 1 and any(m['kind'] in ('EXIT_TIME', 'EXIT_TARGET') for m in g['mechanisms']))
        base_targets = sum(1 for d in b for g in d['groups'] if any(m['kind'] == 'EXIT_TARGET' for m in g['mechanisms']))
        return dict(campaigns=sum(len({g['cid'] for g in d['groups']}) for d in a), comparator_campaigns=sum(len({g['cid'] for g in d['groups']}) for d in b),
                    add_tranches=mech['ADD_FILLED'], changed_campaigns=p['changed_parents'], changed_days=p['changed_days'], changed_years=p['changed_years'],
                    activated_states=p['management_states'], state_days=p['state_days'], state_years=p['state_years'],
                    mechanisms=dict(sorted(mech.items())), exit_reasons=dict(sorted(exits.items())), entry_skips=dict(sorted(skip.items())),
                    rescue_events=dict(sorted(resc.items())), tranches_open_at_core_time_or_target=eligible_tail, comparator_target_exits=base_targets)

    out = {}; dup = defaultdict(list)
    for c in cells:
        row = {}
        arms = ('adverse', 'initial_plus1', 'joint_plus1') if c.family in (213, 223) else ('adverse',)
        for u in COHORTS:
            row[u] = {arm: counts(c, u, arm) for arm in arms}
        dup[tuple((u, d['day'], tuple(EV.sig(d).values())) for u in COHORTS for d in days(c, u))].append(c.id)
        label_arm = 'initial_plus1' if c.family in F.DELAY_PRIMARY else 'adverse'; nifty = row['NIFTY'][label_arm]
        n = nifty['activated_states'] if EV.management(c) else nifty['changed_campaigns']; floor = 10 if EV.management(c) else 20
        s = F.signature(c)
        row['label_arm'] = label_arm; row['support_kind'] = 'STATES' if EV.management(c) else 'CAMPAIGNS'
        row['label'] = ('BASE_ALIAS' if s == F.signature(by[c.comparator]) else 'REFERENCE_ALIAS' if s in refs else
                        'NOT_IDENTIFIED' if nifty['changed_campaigns'] == 0 else 'ACTIVATION_LIMITED' if n < 5 else
                        'BELOW_SUPPORT_FLOOR' if n < floor or nifty['state_days' if EV.management(c) else 'changed_days'] < (10 if EV.management(c) else 0) or len(nifty['state_years' if EV.management(c) else 'changed_years']) < 2 else 'ACTIVE')
        out[c.id] = row
        print(json.dumps(dict(cell=c.id, label=row['label'], nifty_changed=nifty['changed_campaigns'], nifty_states=nifty['activated_states'], arm=label_arm)), flush=True)
    groups = [sorted(v) for v in dup.values() if len(v) > 1]
    for g in groups:
        for cid in g: out[cid]['path_duplicates'] = [x for x in g if x != cid]
    # Allowance and one-lot affordability at the opening day allowance (no outcome).
    afford = {}
    for c in [c for c in reg if c.family in (218, 220) or c.kind == 'REFERENCE']:
        s = F.settings(c); D0 = Q.budget0(s); rows = {}
        for u in ('NIFTY', 'SENSEX'):
            sp = V.L4.SPECS[u]; plans = [p for t in books[u] for p in V.P18.D.plans(t, s['parent']).values()]
            lots = [R.fit(sp, p['limit'], R.paise(min(D0, s['initial_cap'])), 3000000) for p in plans]
            rows[u] = dict(opening_allowance_rupees=D0, plan_minutes=len(plans), zero_lot_minutes=sum(n == 0 for n in lots),
                           median_lots_at_open=sorted(lots)[len(lots) // 2] if lots else None,
                           room_for_two_adds=bool(D0 >= s['initial_cap'] + 2 * s['add_cap']) if s['add'] else None)
        afford[c.id] = rows
    res = dict(financial_results_inspected=False, cells=out, duplicate_groups=groups, allowance_affordability=afford,
               labels=dict(Counter(v['label'] for v in out.values())),
               note='Adverse independent sessions (EN213/EN223 also initial-only and joint delay arms); path identity and counts only. Labels fixed before scoring.')
    no_money({k: v for k, v in res.items() if k != 'allowance_affordability'})
    V.atomic(V.HERE / 'phase0-21.json', res); print('PHASE0 DONE', res['labels'], len(groups), flush=True)


if __name__ == '__main__':
    main()

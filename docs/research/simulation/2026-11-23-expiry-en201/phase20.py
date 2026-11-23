"""Phase zero (before any money is read): activation, affordability and duplicate paths.

Runs every cell and its matched comparator(s) on ADVERSE independent sessions and keeps ONLY path
identity and counts: changed campaigns/days/years against the comparator, activated management states,
mechanism counts, entry-skip reasons, cutoff-blocked additions and cross-cell duplicate paths. No net,
P&L, wallet or price figure is written or printed (asserted below). Decisions this may produce are
registered in IMPL20.md: labels (ACTIVATION-LIMITED / NOT IDENTIFIED / DUPLICATE) only, no revisions.
"""
from collections import Counter, defaultdict
import hashlib, json, sys
import round20 as V
import families20 as F, engine20 as E, evaluate20 as EV, run20 as Q
R = V.P18.R
COHORTS = ('NIFTY', 'SENSEX', 'SENSEX_TRANSPORT')
FORBIDDEN = ('net', 'pnl', 'wallet', 'price', 'cash', 'premium', 'profit', 'loss')


def no_money(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            # Mechanism names (e.g. REPRICE_ALLOWED20) are labels, not money fields.
            assert path.endswith('/mechanisms') or not any(w in k.lower() for w in FORBIDDEN), path + '/' + k
            no_money(v, path + '/' + k)
    elif isinstance(o, list):
        for v in o: no_money(v, path)


def main():
    books, _ = Q.load(); reg = F.registry(); by = {c.id: c for c in reg}; cells = [c for c in reg if c.kind == 'CELL']
    memo = {}
    def days(c, u):
        k = u + '|' + F.signature(c)
        if k not in memo:
            s = F.settings(c); b = Q.budget0(s); memo[k] = [E.run_day(t, c, 'adverse', 30000, b) for t in books[u]]
        return memo[k]
    out = {}; dup = defaultdict(list)
    for c in cells:
        row = {}
        for u in COHORTS:
            a = days(c, u); b = days(by[c.comparator], u); p = EV.pair(a, b)
            mech = Counter(m['kind'] for d in a for g in d['groups'] for m in g['mechanisms'])
            skip = Counter(z['reason'] for d in a for z in d.get('diag20', []) if z['kind'] == 'ENTRY_SKIP')
            cut = Counter('+'.join(z['binding']) for d in a for z in d.get('diag20', []) if z['kind'] == 'CUTOFF_BLOCK')
            row[u] = dict(campaigns=sum(len({g['cid'] for g in d['groups']}) for d in a), add_tranches=mech['ADD_FILLED'],
                          changed_campaigns=p['changed_parents'], changed_days=p['changed_days'], changed_years=p['changed_years'],
                          activated_states=p['management_states'], state_days=p['state_days'], state_years=p['state_years'],
                          mechanisms=dict(sorted(mech.items())), entry_skips=dict(sorted(skip.items())), cutoff_blocked_adds=dict(sorted(cut.items())),
                          support_kind='STATES' if EV.management(c) else 'CAMPAIGNS')
        dup[tuple((u, d['day'], tuple(EV.sig(d).values())) for u in COHORTS for d in days(c, u))].append(c.id)
        nifty = row['NIFTY']
        n = nifty['activated_states'] if EV.management(c) else nifty['changed_campaigns']
        row['label'] = ('BASE_ALIAS' if c.comparator == c.id else 'NOT_IDENTIFIED' if nifty['changed_campaigns'] == 0
                        else 'ACTIVATION_LIMITED' if n < 5 else 'BELOW_SUPPORT_FLOOR' if n < (10 if EV.management(c) else 20) else 'ACTIVE')
        out[c.id] = row
        print(json.dumps(dict(cell=c.id, label=row['label'], nifty_changed=nifty['changed_campaigns'], nifty_states=nifty['activated_states'])), flush=True)
    groups = [sorted(v) for v in dup.values() if len(v) > 1]
    for g in groups:
        for cid in g: out[cid]['path_duplicates'] = [x for x in g if x != cid]
    # Independent-session allowance per EN201 cell (no outcome): opening D and one-lot affordability of the plan contracts.
    afford = {}
    for c in cells:
        if c.family not in (201, 210): continue
        s = F.settings(c); D0 = Q.budget0(s); rows = {}
        for u in ('NIFTY', 'SENSEX'):
            sp = V.L4.SPECS[u]; plans = [p for t in books[u] for p in V.P18.D.plans(t, s['parent']).values()]
            rows[u] = dict(opening_allowance_rupees=D0, plan_minutes=len(plans),
                           zero_lot_minutes=sum(R.fit(sp, p['limit'], R.paise(min(D0, s['initial_cap'])), 3000000) == 0 for p in plans),
                           median_lots_at_open=sorted(R.fit(sp, p['limit'], R.paise(min(D0, s['initial_cap'])), 3000000) for p in plans)[len(plans) // 2] if plans else None)
        afford[c.id] = rows
    # Sensitivity probe (counts only): would a lower aggregate-floor arm make EN209 identifiable on this parent?
    probe = {}; base = by['REF20:BASE']; orig = F.settings; ref = {u: days(base, u) for u in ('NIFTY', 'SENSEX')}  # before patching
    for arm in (.5, .75, 1.):
        for keep in (.25, .5, .75):
            F.settings = lambda c, arm=arm, keep=keep: dict(orig(base), agg20=dict(arm_R=arm, keep=keep)); sig = F.signature
            F.signature = lambda c: 'probe'
            try:
                for u in ('NIFTY', 'SENSEX'):
                    a = [E.run_day(t, base, 'adverse', 30000, 10000) for t in books[u]]; p = EV.pair(a, ref[u])
                    probe[f'{arm}|{keep}|{u}'] = dict(arms=sum(m['kind'] == 'AGG_ARM20' for d in a for g in d['groups'] for m in g['mechanisms']),
                                                       changed_campaigns=p['changed_parents'], activated_states=p['management_states'], state_years=p['state_years'])
            finally:
                F.settings = orig; F.signature = sig
    res = dict(financial_results_inspected=False, cells=out, duplicate_groups=groups, allowance_affordability=afford, agg_floor_arm_probe=probe,
               labels=dict(Counter(v['label'] for v in out.values())),
               note='Adverse independent sessions; path identity and counts only. Labels are fixed before scoring; no cell is revised.')
    no_money({k: v for k, v in res.items() if k != 'allowance_affordability'})
    V.atomic(V.HERE / 'phase0-20.json', res); print('PHASE0 DONE', res['labels'], len(groups), flush=True)


if __name__ == '__main__':
    main()

"""Post-score acceptance: evidence identity, every risk ceiling and matched references.

No financial settings are changed and no simulation is rerun.
"""
import ast
import re
import run31 as R
from verify30 import records


def main():
    R.verify_freeze()
    for name in ('verification31.json', 'stress31.json', 'input-audit31.json',
                 'test31.json', 'packet-tests31.json', 'quote-lifecycle-tests31.json',
                 'archive-test31.json'):
        assert R.Q.read(R.HERE / name)['status'] == 'PASS', name
    assert R.Q.read(R.HERE / 'completed31.json')['status'] == 'PASS'
    index = R.Q.read(R.HERE / 'ledger-index31.json')
    parents = R.Q.read(R.Q.HERE / 'ledger-index30.json')
    max_budget = max_commit = worst_loss = days = matched = 0
    for key, item in index.items():
        assert R.Q.sha(R.CACHE / item['file']) == item['sha256']
        z = R.Q.read(R.CACHE / item['file'])
        cid, u = key.rsplit('|', 1)
        c = R.REG[cid]
        ds = [('quote', z)] if c.family == 324 else records(z)
        for _, d in ds:
            b = d['bank']
            assert 0 <= b['max_committed'] <= b['budget'] <= 1000000
            assert b['min_cash'] >= 0 and d['net'] >= -b['budget'] / 100 - .001
            max_budget = max(max_budget, b['budget'])
            max_commit = max(max_commit, b['max_committed'])
            worst_loss = min(worst_loss, d['net'])
            days += 1
        if cid.startswith('REF31:'):
            p = parents[c.control + '|' + u]
            old = R.Q.read(R.Q.CACHE / p['file'])
            # Config labels/settings embedded in traces differ; compare actual financial
            # state and timing, not totals alone, across every model/delay/wallet.
            aa = {(sc, d['day']): d for sc, d in records(z)}
            bb = {(sc, d['day']): d for sc, d in records(old)}
            # The older archive may place catastrophe in wallet29 or omit that
            # continuous extension. Compare all original arms by identity, not
            # dictionary insertion order; new paths are independently rebuilt.
            assert bb.keys() <= aa.keys()
            for (sc, date), b in bb.items():
                a = aa[sc, date]
                for n in ('day', 'und', 'bank', 'marks', 'net', 'unresolved', 'marked_worst'):
                    assert a[n] == b[n], (key, sc, a['day'], n)
                matched += 1
    # Center policy identity: an independently scored family cell must match its parent.
    for u in ('NIFTY', 'SENSEX'):
        a = R.Q.read(R.CACHE / index['EN327:0006|' + u]['file'])
        b = R.Q.read(R.CACHE / index['REF31:EN319:0007|' + u]['file'])
        for (sc, x), (sc0, y) in zip(records(a), records(b)):
            assert sc == sc0
            for name in ('bank', 'marks', 'net', 'unresolved', 'marked_worst'):
                assert x[name] == y[name], (u, sc, name)
    for path in R.HERE.glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
    links = 0
    for path in R.HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding='utf-8')):
            if '://' in target or target.startswith('#'):
                continue
            base = R.HERE.parents[2] if path.name.endswith('BANNER.md') else path.parent
            assert (base / target.split('#')[0]).exists(), (path.name, target)
            links += 1
    archive = R.Q.read(R.HERE / 'stress31.json')['archive']
    assert R.Q.sha(R.HERE / '_local/ledgers31.zip') == archive['sha256']
    out = dict(status='PASS', score_files=len(index), audited_day_records=days,
               matched_reference_day_records=matched, max_daily_authorization=max_budget/100,
               max_committed=max_commit/100, worst_realized_day=worst_loss,
               local_markdown_links=links,
               scope='Acceptance of completed exposed-history research, not strategy qualification or live execution.',
               files={p.name: R.Q.sha(p) for p in sorted(R.HERE.iterdir())
                      if p.is_file() and p.name != 'acceptance31.json'})
    R.Q.atomic(R.HERE / 'acceptance31.json', out)
    print('ACCEPTANCE31 PASS', {k: v for k, v in out.items() if k != 'files'})


if __name__ == '__main__':
    main()

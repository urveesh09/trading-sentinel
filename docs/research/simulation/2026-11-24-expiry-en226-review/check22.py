"""Validate review receipts/design inventory without rescoring strategies."""
from pathlib import Path
import ast, hashlib, json, re

HERE = Path(__file__).resolve().parent


def main():
    read = lambda name: json.loads((HERE / name).read_text(encoding='utf-8'))
    a = read('audit22.json'); st = read('stress-audit22.json'); d = read('diagnostics22.json')
    assert a['status'] == st['status'] == d['status'] == 'PASS'
    assert (a['tests'], a['indexed'], a['unique'], a['fee_events'], a['marks'], a['rules'], a['wallets']) == (42, 808, 344, 166788, 643051, 30108, 688)
    assert (st['indexed'], st['unique'], st['archive_files_read_and_hash_checked']) == (1332, 684, 1028)
    assert len(a['fresh']) == 6 and a['nominees'] == []
    assert len(d['campaigns2026']) == 7 and round(sum(c['total_net'] for c in d['campaigns2026']), 2) == -6249.70
    signals = d['signals2026']; assert len(signals) == 10 and all(s['forward12'] is not None for s in signals)
    assert sum(s['forward12'] > 0 for s in signals) == 7
    assert sum(s['funded'] and s['forward12'] > 0 for s in signals) == 5
    assert sum(c['maximum_observed_campaign_net'] > 0 for c in d['campaigns2026']) == 3
    totals = {k: sum(v[k] for u, v in d['admission_funnel'].items() if u.startswith('NIFTY')) for k in ('raw_parent_bars', 'raw_parent_days', 'picked_plan_bars', 'picked_plan_days', 'funded_campaigns', 'funded_days')}
    assert list(totals.values()) == [65, 48, 46, 37, 37, 35]
    doc = (HERE / 'FAMILIES_EN226_EN240.md').read_text(encoding='utf-8')
    family_ids = re.findall(r'^## EN(\d+) ', doc, re.M)
    assert family_ids == list(map(str, range(226, 241)))
    counts = [int(n) for n in re.findall(r'^\| EN\d+ \|[^\n]*\| (\d+) \|$', doc, re.M)]
    assert len(counts) == 15 and sum(counts) == 97
    # All local Markdown links are resolvable. HTTP sources are explicit external links.
    links = []
    for p in HERE.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', p.read_text(encoding='utf-8')):
            if target.startswith(('https://', 'http://')): continue
            dest = (p.parent / target).resolve(); assert dest.exists(), (p.name, target); links.append(target)
    for p in HERE.glob('*.py'): ast.parse(p.read_text(encoding='utf-8'), filename=str(p))
    out = dict(status='PASS', families=list(range(226, 241)), proposed_variations=sum(counts),
               no_new_strategy_scored=True, local_links_checked=len(links), funnel=totals,
               source_audit_sha256=hashlib.sha256((HERE / 'audit22.py').read_bytes().replace(b'\r\n', b'\n')).hexdigest())
    (HERE / 'checks22.json').write_text(json.dumps(out, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(out))


if __name__ == '__main__': main()

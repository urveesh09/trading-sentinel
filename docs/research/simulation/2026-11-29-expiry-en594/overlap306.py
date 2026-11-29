"""EN599 added cues against every EN306 NIFTY buy intent (all arms, ordinary lane), admitted dates only."""
import zipfile, gzip, json, hashlib, sys
from pathlib import Path
S = Path('docs/research/simulation/2026-11-25-expiry-en299')
counts = json.load(open('docs/research/simulation/2026-11-29-expiry-en594/EN598-599-counts.json'))['indices']['NIFTY']['sessions']
table = json.load(open('docs/research/simulation/2026-11-29-expiry-en594/_local/table594.json'))['dates']
idx = json.load(open(S / 'ledger-index29.json')); z = zipfile.ZipFile(S / '_local/ledgers29.zip')
arms = [k for k in idx if k.startswith('EN306') and k.endswith('|MINUTE|NIFTY')]
buys = {}
for arm in arms:
    raw = z.read(idx[arm]['file']); assert hashlib.sha256(raw).hexdigest() == idx[arm]['sha256']
    for r in json.loads(gzip.decompress(raw))['wallet']['ordinary']['days']:
        if r['day'] not in counts or not r['result']:
            continue
        minutes = [row['m'] for row in table[f"NIFTY-{r['day']}"]['rows']]
        for e in r['result'].get('trace', []):
            if e.get('event') == 'BUY_INTENT' and not e.get('add'):
                buys.setdefault(r['day'], set()).add(minutes[e['i']])
cues = [(d, m) for d, v in counts.items() for m, _ in v['raw']['EN599_GRACE3']]
exact = [c for c in cues if c[1] in buys.get(c[0], ())]
near = [c for c in cues if any(abs(c[1] - b) <= 1 for b in buys.get(c[0], ()))]
out = dict(arms=len(arms), added_cues=len(cues), same_minute=len(exact), within_one_minute=len(near),
           note="Any EN306 arm's first-entry intent, parent entries included, so this is an upper bound; side not compared")
print(json.dumps(out))
Path(sys.argv[1]).write_text(json.dumps(dict(out, ledger_index_sha256=hashlib.sha256((S / 'ledger-index29.json').read_bytes()).hexdigest()), indent=2, sort_keys=True) + '\n', encoding='utf-8', newline='\n')

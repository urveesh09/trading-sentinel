# runs INSIDE Production python-engine, read-only, low priority: one day's per-second bid/ask for the nearest-expiry
# NIFTY options within +-450 of the morning future, plus the NIFTY front future (ltp, VWAP) and the index.
import json, sys, os
from datetime import datetime, timezone, timedelta
os.nice(19)
sys.path.insert(0, '/app')
import tick_recorder as tr
IST = timezone(timedelta(hours=5, minutes=30))
day = sys.argv[1]; d = f'/data/research/ticks/{day}'
inst = [json.loads(l) for l in open(f'{d}/instruments.jsonl')]
opts = [i for i in inst if i['type'] in ('CE', 'PE') and i['tradingsymbol'].startswith('NIFTY') and i.get('expiry') and i['expiry'] >= day]
near = min(i['expiry'] for i in opts)
opts = [i for i in opts if i['expiry'] == near]
fut = sorted([i for i in inst if i['type'] in ('FUT', 'FUTIDX') and i['tradingsymbol'].startswith('NIFTY')], key=lambda i: i['expiry'])[0]
spot = next((i for i in inst if i['type'] == 'INDEX' and i['tradingsymbol'] == 'NIFTY 50'), None)
chunks = sorted(f for f in os.listdir(d) if f.startswith('chunk-'))
ref = None
for f in chunks[:20]:
    try:
        for row in tr.read_chunk(f'{d}/{f}'):
            if row['token'] == fut['token'] and row.get('ltp'): ref = row['ltp']; break
    except Exception:
        continue
    if ref: break
tok = {i['token']: i['tradingsymbol'] for i in opts if abs(i['strike'] - ref) <= 450}
meta = {i['tradingsymbol']: dict(strike=i['strike'], type=i['type'], expiry=i['expiry']) for i in opts if i['token'] in tok}
tok[fut['token']] = 'FUT'
if spot: tok[spot['token']] = 'SPOT'
day0 = int(datetime(*map(int, day.split('-')), 9, 15, tzinfo=IST).timestamp())
out = {v: {} for v in tok.values()}
for f in chunks:
    try:
        rows = list(tr.read_chunk(f'{d}/{f}'))
    except Exception as exc:
        sys.stderr.write(f'skip {f}: {type(exc).__name__}\n'); continue
    for row in rows:
        k = row['token']
        if k not in tok: continue
        s = int(row['recv_ns'] / 1e9) - day0
        if s < 0 or s > 22600: continue
        name = tok[k]
        if name in ('FUT', 'SPOT'):
            out[name][s] = (row.get('ltp'), row.get('avg_price'))
        else:
            b = row['bids'][0]['price'] if row.get('bids') else None
            a = row['asks'][0]['price'] if row.get('asks') else None
            out[name][s] = (b, a)
json.dump(dict(day=day, day0=day0, expiry=near, ref=ref, meta=meta, series=out), sys.stdout, separators=(',', ':'))

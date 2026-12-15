# runs INSIDE Production python-engine, read-only, low priority: one day's per-second prices for the partner's options + index futures/spot
import json, sys, os, sqlite3
from datetime import datetime, timezone, timedelta
os.nice(19)
sys.path.insert(0, '/app')
import tick_recorder as tr
IST = timezone(timedelta(hours=5, minutes=30))
day = sys.argv[1]; d = f'/data/research/ticks/{day}'
c = sqlite3.connect('file:/data/cache.db?mode=ro', uri=True)
syms = {r[0] for r in c.execute("select distinct tradingsymbol from partner_watch_trips where session_date=?", (day,))}
inst = [json.loads(l) for l in open(f'{d}/instruments.jsonl')]
tok = {}
for i in inst:
    if i['tradingsymbol'] in syms: tok[i['token']] = i['tradingsymbol']
for root in ('NIFTY', 'SENSEX'):
    fs = sorted([i for i in inst if i['type'] in ('FUT', 'FUTIDX') and i['tradingsymbol'].startswith(root)], key=lambda i: i['expiry'])
    if fs: tok[fs[0]['token']] = root + '_FUT'
for i in inst:
    if i['type'] == 'INDEX': tok[i['token']] = 'IDX_' + i['tradingsymbol']
day0 = int(datetime(*map(int, day.split('-')), 9, 15, tzinfo=IST).timestamp())
out = {v: {} for v in tok.values()}
for f in sorted(os.listdir(d)):
    if not f.startswith('chunk-'): continue
    try:
        rows_ = list(tr.read_chunk(f'{d}/{f}'))
    except Exception as exc:
        sys.stderr.write(f'skip {f}: {type(exc).__name__}\n'); continue
    for row in rows_:
        k = row['token']
        if k not in tok: continue
        s = int(row['recv_ns'] / 1e9) - day0
        if s < -60 or s > 23500: continue
        b = row['bids'][0]['price'] if row.get('bids') else None
        a = row['asks'][0]['price'] if row.get('asks') else None
        out[tok[k]][s] = (b, a, row.get('ltp'), row.get('volume'), row.get('avg_price'))
json.dump(dict(day=day, day0=day0, series=out), sys.stdout, separators=(',', ':'))

"""Read only schema/date presence. Never read prices, strikes or trade outcomes."""
import json
import sqlite3
from pathlib import Path

source = Path('C:/Users/Urveesh/sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite')
reserved = {('NIFTY', '2026-11-23'), ('SENSEX', '2026-11-19')}
result = {'source': str(source), 'exists': source.exists(), 'scope': 'metadata only; no outcome or eligibility claim'}
if source.exists():
    with sqlite3.connect(source.resolve().as_uri() + '?mode=ro', uri=True) as conn:
        conn.execute('PRAGMA query_only=ON')
        result['schema'] = [list(r) for r in conn.execute('PRAGMA table_info(candles)')]
        rows = list(conn.execute("""SELECT underlying, substr(datetime,1,10), count(*)
            FROM candles WHERE kind='option' AND interval='1second'
            AND datetime >= '2024-01-01' AND datetime < '2026-11-29'
            AND expiry=substr(datetime,1,10)
            GROUP BY underlying, substr(datetime,1,10) ORDER BY underlying, substr(datetime,1,10)"""))
        result['presence'] = [{'index': u, 'date': d, 'rows': n, 'reserved': (u,d) in reserved} for u,d,n in rows]
        result['presence_counts'] = {u: sum(x[0] == u for x in rows) for u in ('NIFTY','SENSEX')}
        result['reserved_present'] = [f'{u}|{d}' for u,d,n in rows if (u,d) in reserved]
out = Path(__file__).with_name('metadata-presence.json')
out.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k in ('exists','presence_counts','reserved_present','scope')}))

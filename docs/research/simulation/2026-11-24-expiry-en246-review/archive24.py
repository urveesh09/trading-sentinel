"""Counts/identity-only archive QA. No prices, signals or returns are exposed or scored."""
from collections import Counter
from pathlib import Path, PurePosixPath
import hashlib
import json
import sqlite3
import zipfile
from datetime import datetime

HERE = Path(__file__).resolve().parent
SOURCE = Path('C:/Users/Urveesh/sentinel-operations/breeze-history-20261029/data/full-seconds-20261124.zip')


def sha_file(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(2 ** 20), b''): h.update(b)
    return h.hexdigest()


def main():
    local = HERE / '_local'; local.mkdir(exist_ok=True)
    with zipfile.ZipFile(SOURCE) as z:
        names = z.namelist()
        assert len(names) == len(set(names))
        for n in names:
            p = PurePosixPath(n)
            assert not p.is_absolute() and '..' not in p.parts and '\\' not in n
        checks = json.loads(z.read('checksums.json')); hashes = {}
        for n in names:
            h = hashlib.sha256()
            with z.open(n) as f:
                for b in iter(lambda: f.read(2 ** 20), b''): h.update(b)
            hashes[n] = h.hexdigest()
            if n != 'checksums.json': assert hashes[n] == checks[n], n
        assert set(checks) == set(names) - {'checksums.json'}
        assert z.read('manifest.sha256').decode().strip() == hashes['manifest.json']
        coverage = json.loads(z.read('coverage.json'))
        manifest = json.loads(z.read('manifest.json'))
        contracts = {n: json.loads(z.read(n)) for n in names if n.startswith('contracts-')}
        db = local / 'candles-1second.sqlite'
        if db.exists(): assert sha_file(db) == hashes['candles-1second.sqlite']
        else:
            with z.open('candles-1second.sqlite') as src, db.open('xb') as dst:
                for b in iter(lambda: src.read(2 ** 20), b''): dst.write(b)
    con = sqlite3.connect(db.as_uri() + '?mode=ro&immutable=1', uri=True)
    integrity = con.execute('PRAGMA integrity_check').fetchall(); assert integrity == [('ok',)]
    schema = con.execute("SELECT name,sql FROM sqlite_master WHERE type='table'").fetchall()
    sessions = []
    for s in coverage['sessions']:
        rows = []
        for i in s.get('instruments', []):
            keep = ('name','kind','expiry','strike','leg','interval','start','end','rows','first','last','missing_seconds')
            row = {k: i.get(k) for k in keep}
            row['gap_count'] = len(i.get('gap_mask_half_open', []))
            row['longest_gap_seconds'] = max((__import__('datetime').datetime.fromisoformat(b) - __import__('datetime').datetime.fromisoformat(a)).total_seconds() for a,b in i.get('gap_mask_half_open', [])) if i.get('gap_mask_half_open') else 0
            # Recount the stored observations independently; an omitted candle is not an observed unchanged price.
            query = '''SELECT datetime FROM candles WHERE kind=? AND underlying=? AND expiry=?
                       AND strike=? AND opt=? AND interval=? AND datetime>=? AND datetime<? ORDER BY datetime'''
            times = [r[0] for r in con.execute(query, (i['kind'], i['name'], i['expiry'], i['strike'],
                     i['leg'], i['interval'], i['start'], i['end']))]
            assert len(times) == i['rows'] and (not times or (times[0] == i['first'] and times[-1] == i['last'])), row
            expected = int((datetime.fromisoformat(i['end']) - datetime.fromisoformat(i['start'])).total_seconds())
            assert expected - len(times) == i['missing_seconds'], row
            start = datetime.fromisoformat(s['date'] + ' 13:00:00')
            # 13:00 through 15:13:59: preserves the existing 15:14 hard-exit boundary.
            lo = s['date'] + ' 13:00:00'; hi = s['date'] + ' 15:14:00'
            seconds = {int((datetime.fromisoformat(v) - start).total_seconds()) for v in times if lo <= v < hi}
            row['pre_exit_observed_seconds'] = len(seconds)
            row['pre_exit_window_seconds'] = 8040
            if i['kind'] in ('index', 'future'):
                row['asof_observation_coverage'] = {}
                for age in (0, 2, 5, 20):
                    extended = set()
                    for stamp in times:
                        dt = int((datetime.fromisoformat(stamp) - start).total_seconds())
                        if -age <= dt < 8040: extended.update(range(max(0, dt), min(8040, dt + age + 1)))
                    row['asof_observation_coverage'][str(age)] = round(len(extended) / 8040, 6)
            rows.append(row)
        sessions.append(dict(identity={k:v for k,v in s.items() if k != 'instruments' and not isinstance(v,(list,dict))},
                             instrument_count=len(rows), kinds=dict(Counter(r['kind'] for r in rows)),
                             instruments=rows))
    validation = con.execute('''SELECT COUNT(*), SUM(open IS NULL OR high IS NULL OR low IS NULL OR close IS NULL),
             SUM(high < low OR high < open OR high < close OR low > open OR low > close),
             SUM(open<0 OR high<0 OR low<0 OR close<0), SUM(volume<0), SUM(oi<0)
             FROM candles''').fetchone()
    assert validation[0] == coverage['native_rows'] and all(v == 0 for v in validation[1:]), validation
    out = dict(status='PASS_CHECKSUMS_SQLITE_INTEGRITY_AND_COUNTS', source=str(SOURCE), zip_sha256=sha_file(SOURCE),
               zip_bytes=SOURCE.stat().st_size, members=len(names), member_hashes=hashes,
               schema=schema, source_summary={k:v for k,v in coverage.items() if k not in ('sessions','rejected_attempts')},
               contracts=contracts, sessions=sessions, sample_requested_order=manifest['sessions'][:5],
               sql_validation=dict(zip(('rows','null_ohlc','invalid_ohlc','negative_price','negative_volume','negative_oi'),validation)),
               limitations=['Counts/identity QA only; no strategy score or price-pattern inspection.',
                            'Native one-second OHLC is not tick-by-tick trades or bid/ask depth.',
                            'Download contract list is not an official dated exchange master.',
                            'Completed request coverage is distinct from complete observed seconds.'])
    (HERE / 'archive24.json').write_text(json.dumps(out,indent=2,sort_keys=True),encoding='utf-8')
    print(json.dumps(dict(status=out['status'], members=len(names), schema=[r[0] for r in schema],
                         source_summary=out['source_summary'],
                         sessions=[dict(identity=s['identity'],instrument_count=s['instrument_count'],kinds=s['kinds']) for s in sessions]),indent=2))


if __name__ == '__main__': main()

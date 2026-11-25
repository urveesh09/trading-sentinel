"""Counts/identity-only QA of the owner-supplied immutable archive.

No strategy, prices, returns, provider calls or Production state are emitted.
"""
from collections import Counter
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path, PurePosixPath
import sqlite3
import sys
import unittest
import zipfile

HERE = Path(__file__).resolve().parent
SOURCE = Path('C:/Users/Urveesh/sentinel-operations/breeze-history-20261029/data/full-seconds-20261125.zip')


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda: f.read(2**20), b''):
            h.update(b)
    return h.hexdigest()


def gaps(times, start, end):
    """Independent half-open missing intervals, including unrequested periods."""
    cursor = datetime.fromisoformat(start)
    stop = datetime.fromisoformat(end)
    out = []
    for stamp in times:
        at = datetime.fromisoformat(stamp)
        assert cursor <= at < stop, ('duplicate/out-of-order/out-of-window timestamp', stamp)
        if cursor < at:
            out.append([cursor.isoformat(sep=' '), at.isoformat(sep=' ')])
        cursor = at + timedelta(seconds=1)
    if cursor < stop:
        out.append([cursor.isoformat(sep=' '), stop.isoformat(sep=' ')])
    return out


def aged_coverage(times, day, age):
    """Observation-age coverage only, never interpolation or a valid-fill assertion."""
    begin = datetime.fromisoformat(day + ' 13:00:00')
    covered = bytearray(8040)  # 13:00:00 through15:13:59, before fixed hard exit
    for stamp in times:
        k = int((datetime.fromisoformat(stamp) - begin).total_seconds())
        lo, hi = max(0, k), min(8040, k + age + 1)
        if lo < hi:
            covered[lo:hi] = b'\1' * (hi - lo)
    return round(sum(covered) / len(covered), 6)


class AuditTests(unittest.TestCase):
    def test_half_open_gaps_and_empty_tail(self):
        a, b = '2026-11-09 13:00:00', '2026-11-09 13:00:04'
        self.assertEqual(gaps([a, '2026-11-09 13:00:02'], a, b),
                         [['2026-11-09 13:00:01', '2026-11-09 13:00:02'], ['2026-11-09 13:00:03', b]])
        self.assertEqual(gaps([], a, b), [[a, b]])

    def test_duplicates_refused(self):
        with self.assertRaises(AssertionError):
            gaps(['2026-11-09 13:00:00'] * 2, '2026-11-09 13:00:00', '2026-11-09 13:00:04')

    def test_age_never_fills_before_observation(self):
        self.assertEqual(aged_coverage(['2026-11-09 13:00:01'], '2026-11-09', 0), round(1/8040, 6))
        self.assertEqual(aged_coverage(['2026-11-09 12:59:59'], '2026-11-09', 0), 0)
        self.assertEqual(aged_coverage(['2026-11-09 12:59:59'], '2026-11-09', 2), round(2/8040, 6))


def main():
    assert HERE.parents[3] == Path('C:/Users/Urveesh/Desktop/trading-sentinel')
    assert not (HERE / 'archive32.json').exists(), 'Preserve completed receipt; do not overwrite'
    local = HERE / '_local'
    local.mkdir(exist_ok=True)
    db = local / 'candles-1second.sqlite'
    hashes = {}
    with zipfile.ZipFile(SOURCE) as z:
        names = z.namelist()
        assert len(names) == len(set(names))
        for name in names:
            p = PurePosixPath(name)
            assert not p.is_absolute() and '..' not in p.parts and '\\' not in name
        expected = json.loads(z.read('checksums.json'))
        assert set(expected) == set(names) - {'checksums.json'}
        for name in names:
            h = hashlib.sha256()
            # ZipExtFile validates CRC at EOF. Only the market SQLite is copied.
            target = db.open('xb') if name == 'candles-1second.sqlite' and not db.exists() else None
            try:
                with z.open(name) as f:
                    for chunk in iter(lambda: f.read(2**20), b''):
                        h.update(chunk)
                        if target is not None:
                            target.write(chunk)
            finally:
                if target is not None:
                    target.close()
            hashes[name] = h.hexdigest()
            if name != 'checksums.json':
                assert hashes[name] == expected[name], name
        assert sha(db) == hashes['candles-1second.sqlite']
        assert z.read('manifest.sha256').decode().strip() == hashes['manifest.json']
        coverage = json.loads(z.read('coverage.json'))
    sessions = []
    total_instruments = 0
    with sqlite3.connect(db.as_uri() + '?mode=ro&immutable=1', uri=True) as con:
        assert con.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        schema = con.execute("SELECT name,sql FROM sqlite_master WHERE type='table'").fetchall()
        validation = con.execute('''SELECT COUNT(*),SUM(open IS NULL OR high IS NULL OR low IS NULL OR close IS NULL),
            SUM(high<low OR high<open OR high<close OR low>open OR low>close),
            SUM(open<0 OR high<0 OR low<0 OR close<0),SUM(volume<0),SUM(oi<0) FROM candles''').fetchone()
        assert validation[0] == coverage['native_rows'] and all(v == 0 for v in validation[1:])
        for session in coverage['sessions']:
            rows = []
            for item in session['instruments']:
                stamps = [r[0] for r in con.execute('''SELECT datetime FROM candles WHERE kind=? AND underlying=?
                    AND expiry=? AND strike=? AND opt=? AND interval=? AND datetime>=? AND datetime<? ORDER BY datetime''',
                    tuple(item[k] for k in ('kind', 'name', 'expiry', 'strike', 'leg', 'interval', 'start', 'end')))]
                assert len(stamps) == item['rows']
                assert not stamps or (stamps[0] == item['first'] and stamps[-1] == item['last'])
                missing = gaps(stamps, item['start'], item['end'])
                assert missing == item['gap_mask_half_open'], (session['date'], item['kind'], 'gap mask')
                absent = sum(int((datetime.fromisoformat(b)-datetime.fromisoformat(a)).total_seconds()) for a, b in missing)
                assert absent == item['missing_seconds']
                row = {k: item[k] for k in ('kind','interval','rows','start','end','first','last','missing_seconds')}
                row['gap_intervals'] = len(missing)
                row['unrequested_intervals'] = len(item['unrequested_intervals'])
                row['pre_exit_observation_age_coverage'] = {str(age): aged_coverage(stamps, session['date'], age) for age in (0,2,5,20)}
                rows.append(row)
            total_instruments += len(rows)
            sessions.append(dict(name=session['name'], date=session['date'], option_expiry=session['option_expiry'],
                                 request_windows_complete=session['request_windows_complete'], full_second_grid=session['full_second_grid'],
                                 instrument_count=len(rows), kinds=dict(Counter(r['kind'] for r in rows)), instruments=rows))
            print('audited', session['name'], session['date'], len(rows), 'instrument masks', flush=True)
    out = dict(status='PASS_CHECKSUMS_INTEGRITY_COUNTS_AND_GAPS', source=str(SOURCE), zip_sha256=sha(SOURCE),
               zip_bytes=SOURCE.stat().st_size, member_hashes=hashes, members=len(names), schema=schema,
               source_summary={k:v for k,v in coverage.items() if not isinstance(v,(list,dict))},
               sessions=sessions, instrument_masks_checked=total_instruments,
               sql_validation=dict(zip(('rows','null_ohlc','invalid_ohlc','negative_price','negative_volume','negative_oi'), validation)),
               source_sha256=sha(Path(__file__)), financial_results_inspected=False,
               limitations=['Counts/identity-only audit; no prices, returns or strategy scores inspected.',
                            'One-second OHLC has no bid/ask depth, receipt clock or intrasecond path.',
                            'Source contract metadata is not an independently verified dated exchange master.',
                            'Completed request windows are not complete observed seconds.',
                            'Previous archives are not merged; overlap/revisions must be checked before any union.'])
    (HERE / 'archive32.json').write_text(json.dumps(out, indent=2, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    print('ARCHIVE32 PASS', validation[0], 'rows', total_instruments, 'masks;', len(names), 'members; no P&L inspected')


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        r = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(AuditTests))
        raise SystemExit(0 if r.wasSuccessful() else 1)
    main()

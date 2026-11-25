"""Final nonfinancial input/reuse audit; never computes strategy results."""
import json
import sys
from pathlib import Path
import run31 as R


def main():
    R.verify_freeze()
    lab = R.HERE.parent / '2026-11-18-expiry-en41'
    sys.path.insert(0, str(lab))
    import tr01
    coverage = R.Q.read(R.Q.HERE / 'coverage30.json')
    raw = tr01.verify()
    assert raw == coverage['export']
    cache = coverage['packet_cache']
    assert R.Q.sha(Path(cache['path'])) == cache['sha256']
    native = R.HERE.parent / '2026-11-24-expiry-en246-review'
    archived = R.Q.read(native / 'archive24.json')
    expected = archived['member_hashes']['candles-1second.sqlite']
    assert R.Q.sha(native / '_local/candles-1second.sqlite') == expected
    reuse = R.Q.read(R.HERE / 'reuse31.json')
    index = R.Q.read(R.HERE / 'ledger-index31.json')
    assert len(reuse) == 106 and len(index) == 112
    for key, item in reuse.items():
        assert index[key] == item
        for directory in ('score31', 'score31b', 'score31c'):
            assert R.Q.sha(R.HERE / '_local' / directory / item['file']) == item['sha256']
    for item in index.values():
        assert R.Q.sha(R.CACHE / item['file']) == item['sha256']
    out = dict(status='PASS', raw_export=raw, packet_cache=cache,
               native_sqlite_sha256=expected, original_minute_files_unchanged=106,
               complete_score_files=112,
               scope='Read-only existing exports/cache/Dev immutable SQLite. No Production/provider access or new acquisition. Final rehash closes input immutability check; it is not independent packet decoding.')
    R.Q.atomic(R.HERE / 'input-audit31.json', out)
    print('INPUT31 PASS:802 raw chunks, master/events/manifests, packet cache, native SQLite,106 reused and112 final score files')


if __name__ == '__main__':
    main()

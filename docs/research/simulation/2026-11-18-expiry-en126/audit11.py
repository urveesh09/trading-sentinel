"""Independent offline revalidation of round 10; archived files are read-only."""
from pathlib import Path
import hashlib
import json
import sys
import unittest

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / '2026-11-18-expiry-en111'
sys.dont_write_bytecode = True
sys.path.insert(0, str(OLD))
import round10  # activates network denial
import score10
import score9
import verify10
import test10_unit


def write(path, obj):
    target = HERE / ('fresh-' + Path(path).name)
    target.write_text(json.dumps(obj, indent=2, default=str) + '\n', encoding='utf-8')


def main():
    manifest, books = score10.verify_freeze()
    write('integrity11.json', dict(status='PASS', files=len(manifest['files']),
        data_files=len(manifest['data']['files']), dates={u: len(b) for u, b in books.items()},
        freeze_sha256=hashlib.sha256((OLD/'freeze10.json').read_bytes()).hexdigest()))
    print('Frozen sources, sealed data and arrays PASS', flush=True)
    result = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test10_unit))
    write('mechanics11.json', dict(status='PASS' if result.wasSuccessful() else 'FAIL', tests=result.testsRun,
        failures=len(result.failures), errors=len(result.errors)))
    assert result.wasSuccessful()
    original = score9.write
    score9.write = write
    try:
        verify10.main()
    finally:
        score9.write = original
    assert json.loads((HERE/'fresh-verification10.json').read_text())['status'] == 'PASS'
    print('Independent round-10 verification PASS', flush=True)


if __name__ == '__main__':
    main()

"""Restore/check both committed ledger archives; never execute a strategy."""
import sys
import run16 as X

sys.path.insert(0, str(X.R.HERE))
from restore14 import stream


def restore(module, version):
    module.verify_freeze()
    index = module.read(module.HERE / f'ledger-index{version}.json')
    archive = module.HERE / f'ledgers{version}.json.gz'
    assert module.sha(archive) == module.read(module.HERE / f'archive{version}.json')['sha256']
    module.CACHE.mkdir(parents=True, exist_ok=True)
    seen, restored = set(), 0
    for key, row in stream(archive):
        assert key in index and key not in seen
        seen.add(key)
        target = module.CACHE / index[key]['file']
        if not target.exists():
            module.atomic(target, row)
            restored += 1
        assert module.sha(target) == index[key]['sha256'], key
    assert seen == set(index)
    result = dict(status='PASS', records=len(seen), files_restored=restored,
                  policies_executed=False, archive_sha256=module.sha(archive))
    module.atomic(module.HERE / f'_local/restore-receipt{version}.json', result)
    print('RESTORE', version, result, flush=True)
    return result


if __name__ == '__main__':
    a = restore(X.A, 15)
    b = restore(X, 16)
    X.atomic(X.HERE / 'archive-portability16.json', dict(status='PASS', round15=a, round16=b))

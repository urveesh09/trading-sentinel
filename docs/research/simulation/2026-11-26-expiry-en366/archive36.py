"""Archive every primary and stress ledger, restore them into a fresh folder and check every hash.
Verification tooling written after the freeze; it reads and copies files only (no scoring)."""
import hashlib, json, shutil, zipfile
import round36 as R

HERE = R.HERE; Z = HERE / '_local/ledgers36.zip'; RESTORE = HERE / '_local/restore36'


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    items = []
    for ixn, folder in (('ledger-index36.json', '_local/score36'), ('stress-index36.json', '_local/stress36')):
        p = HERE / ixn
        if not p.exists(): continue
        for k, v in json.loads(p.read_text(encoding='utf-8')).items(): items.append((folder, v['file'], v['sha256']))
    with zipfile.ZipFile(Z, 'w', zipfile.ZIP_STORED) as z:
        for folder, f, h in items: z.write(HERE / folder / f, f'{folder}/{f}')
    if RESTORE.exists(): shutil.rmtree(RESTORE)
    with zipfile.ZipFile(Z) as z: z.extractall(RESTORE)
    bad = [f for folder, f, h in items if sha(RESTORE / folder / f) != h]
    R.atomic(HERE / 'archive36.json', dict(status='PASS' if not bad else 'FAIL', files=len(items), bad=bad[:50], zip_sha256=sha(Z)))
    print('ARCHIVE36', len(items), 'files restored', 'bad', len(bad))


if __name__ == '__main__':
    main()

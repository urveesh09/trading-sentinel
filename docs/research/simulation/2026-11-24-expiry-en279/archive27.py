"""Physical archive/restore proof for every indexed research ledger; outputs remain local."""
import zipfile
import run27 as Q

def main():
    ix=Q.read(Q.HERE/'ledger-index27.json');p=Q.HERE/'_local/ledgers27.zip';restore=Q.HERE/'_local/restore27'
    assert not p.exists() and not restore.exists()
    files={v['file']:v['sha256'] for v in ix.values()}
    with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_STORED) as z:
        for name,h in files.items():
            assert Q.sha(Q.CACHE/name)==h;z.write(Q.CACHE/name,name)
    restore.mkdir()
    with zipfile.ZipFile(p) as z:
        assert set(z.namelist())==set(files)
        for name,h in files.items():
            target=restore/name
            assert target.resolve().parent==restore.resolve()
            target.write_bytes(z.read(name));assert Q.sha(target)==h
    Q.atomic(Q.HERE/'archive27.json',dict(status='PASS',indexed=len(ix),unique_files=len(files),zip_sha256=Q.sha(p),bytes=p.stat().st_size,restored_all=True))
    print('archive/restore PASS',len(files))
if __name__=='__main__':main()

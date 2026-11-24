"""Portable archive of every official round-22 score ledger (post-score helper; never rescoring).

    python -B archive22.py pack      # _local/score22 -> ledgers22.zip, archive22.json
    python -B archive22.py probe     # restore into a fresh temporary folder and check every file hash
    python -B archive22.py restore   # recreate missing _local caches from the committed zip
"""
import hashlib, json, sys, tempfile, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def wanted():
    index = json.loads((HERE / 'ledger-index22.json').read_text())
    return dict(score22={v['file']: v['sha256'] for v in index.values()})


def pack():
    w = wanted(); out = {}
    for name, files in w.items():
        z = HERE / 'ledgers22.zip'
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_STORED) as f:
            for fn in sorted(files):
                p = HERE / '_local' / name / fn; assert sha(p) == files[fn], fn; f.write(p, fn)
        out[name] = dict(zip=z.name, sha256=sha(z), files=len(files))
    (HERE / 'archive22.json').write_text(json.dumps(out, indent=1, sort_keys=True)); print('PACKED', out)


def restore(target=None, probe=False):
    w = wanted(); meta = json.loads((HERE / 'archive22.json').read_text()); n = 0
    for name, files in w.items():
        z = HERE / meta[name]['zip']; assert sha(z) == meta[name]['sha256'], z
        dest = (Path(target) if target else HERE / '_local') / name; dest.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(z) as f:
            for fn in sorted(files):
                p = dest / fn
                if probe or not p.exists(): p.write_bytes(f.read(fn))
                assert sha(p) == files[fn], fn; n += 1
    print('RESTORED' if not probe else 'PROBE PASS', n); return n


if __name__ == '__main__':
    if sys.argv[1] == 'pack': pack()
    elif sys.argv[1] == 'probe':
        with tempfile.TemporaryDirectory() as d:
            n = restore(d, probe=True)
        (HERE / 'archive-probe22.json').write_text(json.dumps(dict(status='PASS', files_restored_and_hash_checked=n), indent=1))
    else: restore()

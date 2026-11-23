"""Portable archives of every official score and stress ledger (post-score helper; never rescoring).

    python -B archive20.py pack      # _local/score20 + _local/stress20 -> ledgers20.zip, stress20.zip, archive20.json
    python -B archive20.py probe     # restore both into a fresh temporary folder and check every file hash
    python -B archive20.py restore   # recreate missing _local caches from the committed zips
"""
import hashlib, json, sys, tempfile, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def wanted():
    index = json.loads((HERE / 'ledger-index20.json').read_text()); stress = json.loads((HERE / 'stress20.json').read_text())['index']
    score = {v['file']: v['sha256'] for v in index.values()}
    st = {v['file']: v['sha256'] for v in stress.values() if 'file' in v}
    return dict(score20=score, stress20=st)


def pack():
    w = wanted(); out = {}
    for name, files in w.items():
        z = HERE / ('ledgers20.zip' if name == 'score20' else 'stress20.zip')
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_STORED) as f:
            for fn in sorted(files):
                p = HERE / '_local' / name / fn; assert sha(p) == files[fn], fn; f.write(p, fn)
        out[name] = dict(zip=z.name, sha256=sha(z), files=len(files))
    (HERE / 'archive20.json').write_text(json.dumps(out, indent=1, sort_keys=True)); print('PACKED', out)


def restore(target=None, probe=False):
    w = wanted(); meta = json.loads((HERE / 'archive20.json').read_text()); n = 0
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
        (HERE / 'archive-probe20.json').write_text(json.dumps(dict(status='PASS', files_restored_and_hash_checked=n), indent=1))
    else: restore()

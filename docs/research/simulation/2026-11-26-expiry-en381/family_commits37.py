"""Record one results commit per family without changing shared execution freezes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LOCAL = HERE / '_local'
ROOT = HERE.parents[3]
DEST = HERE / 'family-results'
RESULTS = (
    'results.json', 'double-spread-results.json', 'volume-results.json', 'morning-results.json',
    'residual-results.json', 'forecast-results.json', 'book-results.json', 'portfolio-results.json',
    'domain-support.json',
)
BLOCKED = {
    391: 'No sealed point-in-time weighted components at the required independent-date support.',
    392: 'No sealed dated sector/component weights and receipt history.',
    393: 'No sealed official payload, first receipt, and revisions at the required event support.',
    394: 'The observed quote case has option depth and candle futures context. Historical received futures depth is unavailable.',
    395: 'One received option-depth case does not provide the required independent expiry dates.',
    396: 'No historical basket clocks matched to received futures and option depth.',
    397: 'Public OI values in the tape do not establish publication age.',
}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def read(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_rows(name, fid):
    src = read(name)
    if name == 'forecast-results.json':
        src = src['index']
    elif name == 'results.json':
        src = src['books']
    rows = {k: v for k, v in src.items() if '|' + fid + ':' in k}
    if name in ('results.json', 'double-spread-results.json'):
        rows = {k: dict(v, shared_result=src[v['reuse']]) if 'reuse' in v else v for k, v in rows.items()}
    return rows


def receipt(family):
    fid = family['id']
    n = int(fid[2:])
    status, explanation = 'SCORED', 'All economics use the sealed exposed Dev inputs.'
    selected = {}
    for name in RESULTS:
        if (HERE / name).exists():
            rows = source_rows(name, fid)
            if rows:
                selected[name] = dict(sha256=sha(HERE / name), rows=rows)
    if n in BLOCKED:
        status, explanation = 'BLOCKED_DATA', BLOCKED[n]
    elif n == 399:
        status, explanation = 'BLOCKED_SUPPORT', 'The fixed EN381:0002 action domain did not support an earlier-date fit.'
    elif n in (401, 402, 403):
        status, explanation = 'ACTION_DIAGNOSTIC_FAIL', 'Fitted top-ranked one-lot groups lost under both fill models. The funded-model path stays gated.'
    elif n in (404, 406, 408):
        selected['domain-support.json'] = dict(sha256=sha(HERE / 'domain-support.json'), rows=read('domain-support.json'))
        if n == 408:
            status, explanation = 'FIXED_CONTROL_REUSED', 'The exact-quantity adaptive model is unavailable on the supported B/L domains. Equivalent fixed-cap controls are scored.'
        elif n == 406:
            status, explanation = 'BLOCKED_SUPPORT', 'B cannot satisfy policy-domain support. New-source marginal labels remain unbuilt.'
        else:
            status, explanation = 'BLOCKED_SUPPORT', 'Earlier B-held states cannot satisfy the training and calibration date support.'
    elif n == 400:
        status, explanation = 'PARTIAL_COVERAGE', '151 complete NIFTY opening windows were scored. SENSEX had none.'
    if n in (409, 410) and 'portfolio-results.json' not in selected:
        return None
    if status == 'SCORED' and not selected:
        raise ValueError(f'Missing expected score for {fid}')
    return dict(family=fid, status=status, explanation=explanation, release='DEV_ONLY', proposal_cells=family['cells'],
                phase0_sha256=sha(HERE / 'phase0.json'), evidence=selected, recorded_without_rescoring=True)


def record(family):
    fid = family['id']
    p = DEST / (fid + '.json')
    rel = p.relative_to(ROOT).as_posix()
    if p.exists():
        if git('ls-files', '--', rel).strip():
            print(fid, 'already committed', flush=True)
            return
        raise FileExistsError(p)
    z = receipt(family)
    if z is None:
        print(fid, 'pending score', flush=True)
        return
    assert not git('diff', '--cached', '--name-only').strip(), 'Preserve pre-existing staged work'
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(z, indent=2, sort_keys=True, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    banner = LOCAL / (fid + '-result-banner.md')
    banner.write_text(f"""<!-- EXPIRY_{fid}_RESULT37 -->
## November 26 {fid} research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/{fid}.json. {z['status']}. {z['explanation']}

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.
""", encoding='utf-8')
    journal = fid + '-docs'
    helper = str(LOCAL / 'doc_cycle37.py')
    subprocess.run([sys.executable, '-B', helper, 'stage', journal, str(banner)], cwd=ROOT, check=True)
    git('add', '--', rel)
    git('diff', '--cached', '--check')
    print(git('commit', '-m', f'research: record {fid} family outcome').decode(errors='replace').splitlines()[0], flush=True)
    subprocess.run([sys.executable, '-B', helper, 'verify', journal], cwd=ROOT, check=True)
    assert sha(p) == hashlib.sha256(git('show', 'HEAD:' + rel)).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('families', nargs='*')
    args = parser.parse_args()
    plan = json.loads((HERE.with_name(HERE.name + '-plan') / 'grid37.json').read_text(encoding='utf-8'))['families']
    if set(args.families) - {f['id'] for f in plan}:
        parser.error('Use family IDs EN381 through EN410')
    for family in plan:
        if not args.families or family['id'] in args.families:
            record(family)


if __name__ == '__main__':
    main()

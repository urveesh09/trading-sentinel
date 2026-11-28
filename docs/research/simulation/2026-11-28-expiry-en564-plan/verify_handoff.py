"""Verify review provenance, proposal identity and local handoff links; no markets."""
from pathlib import Path
import json
import re
import subprocess
import sys

here = Path(__file__).resolve().parent
root = here.parents[3]
helpers = root/'docs/agents/family-research'
sys.path.insert(0, str(helpers))
from check_agents import validate_packets
from save_claude_review import extract

for n, name in ((1,'packet.json'),(2,'packet-r2.json')):
    packet = here/name
    review = here/f'claude-review-r{n}.json'
    check = validate_packets(packet, review)
    meta = json.loads((here/f'claude-verifier-run-r{n}.json').read_text())
    raw = json.loads(Path(meta['relay_result']).read_text())
    assert raw['status'] == 'completed' and raw['exitCode'] == 0
    assert raw['readOnly'] is True and raw['toolSurface'] == ['Read','Glob','Grep']
    assert raw['model'] == 'claude-opus-5-5' and raw['effort'] == 'high'
    assert raw['sessionId'] == '6286b6c6-1a92-432c-8e4c-aad5d79a4a77'
    assert (here/f'CLAUDE_REVIEW_R{n}.md').read_text() == extract(raw['finalMessage'], 'REVIEW_MD')
    assert json.loads(review.read_text()) == json.loads(extract(raw['finalMessage'], 'REVIEW_JSON'))
    assert raw['readOnlyViolation'] is (n == 1), 'R1 own concurrent note edit disclosed; R2 must be clean'
    print(f'R{n}: hash/10 IDs/verbatim review/actual relay mode and receipt verified')

missing = []
for file in here.glob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)', file.read_text()):
        if '://' in target or target.startswith('#'):
            continue
        target = target.split('#',1)[0].strip('<>')
        if target and not (file.parent/target).exists():
            missing.append((file.name,target))
assert not missing, missing

meta = json.loads((here/'metadata-presence.json').read_text())
assert meta['presence_counts'] == {'NIFTY':151,'SENSEX':127}
assert len(meta['reserved_present']) == 2
assert len(meta['presence']) == 278 and sum(x['reserved'] for x in meta['presence']) == 2

if '--committed' in sys.argv:
    for file in sorted(here.iterdir()):
        if not file.is_file():
            continue
        rel = file.relative_to(root).as_posix()
        assert subprocess.check_output(['git','show',f'HEAD:{rel}'],cwd=root) == file.read_bytes(), rel
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=root).strip()
    print('Every plan-file Git blob matches worktree; index empty')
print('Presence metadata, reserved flags and all local Markdown links verified; no profit validation claimed')

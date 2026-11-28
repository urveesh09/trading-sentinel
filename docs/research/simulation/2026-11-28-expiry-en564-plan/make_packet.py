"""Bind only the ten new families; carried designs retain their old review."""
from hashlib import sha256
from pathlib import Path
import argparse
import json

parser = argparse.ArgumentParser()
parser.add_argument('--document', default='PROPOSAL.md')
parser.add_argument('--out', default='packet.json')
args = parser.parse_args()
here = Path(__file__).resolve().parent
doc = here / args.document
text = doc.read_text(encoding='utf-8')
priors = {
    564: ['EN527', 'EN554', 'EN562'], 565: ['EN527', 'EN554', 'EN14', 'EN30', 'EN503'],
    566: ['EN553', 'EN437', 'EN562'], 567: ['EN555', 'EN202'],
    568: ['EN241', 'EN243', 'EN275'], 569: ['EN31', 'EN244', 'EN536', 'EN541'],
    570: ['EN558', 'EN476', 'EN502'], 571: ['EN304', 'EN305', 'EN559', 'EN560'],
    572: ['EN437', 'EN60'], 573: ['EN44', 'EN531', 'EN421', 'EN435'],
}
contrasts = {
    564: ['archived Q executor parity', 'causal R-S implementation and per-intent deadline', 'S/Q prefix diagnostic without new money'],
    565: ['plain return', 'first outward break', 'simultaneous opposite at return'],
    566: ['60s range setup', '10s rolling completed-range setup'],
    567: ['plain return', 'three pre-return outward closes', 'complementary episodes'],
    568: ['plain return', 'prior 0.60 persistent same-direction trend', 'complementary context'],
    569: ['R-S control reused', 'continuation at confirmed failure', 'opposite at same failure clock'],
    570: ['nearest observed', 'nearest OTM within four evidenced increments', 'nearest observed ATM-or-ITM'],
    571: ['C-S reused', 'causal stalled-index retreat', 'same stall with positive net mark'],
    572: ['fixed ATR directional-change continuation', 'opposite on identical observed events'],
    573: ['afternoon reused', 'morning', 'midday', 'all windows in one wallet'],
}
families = []
for number in range(564, 574):
    part = text.split(f'### EN{number} — ', 1)[1].split('\n### ', 1)[0].split('\n## 5.', 1)[0]
    title, body = part.split('\n', 1)
    families.append(dict(id=f'EN{number}', question=title,
        mechanism=body.strip(), nearest_prior=priors[number],
        difference=f'Exact new lane/source/stage contract in PROPOSAL.md EN{number}; no carried-family re-review',
        data_support='Exposed-only dated S roster; Q Nov17 separate. See common coverage, quantities and gates. No reserved reads.',
        contrasts=contrasts[number],
        falsification='Family-specific stop conditions in the substantive section; no profitable parameter rescue or prospective-profit claim.',
        evidence=['EVIDENCE.md', '../expiry_replay/README.md', '../expiry_replay/CHECKPOINT.md',
                  '../2026-11-28-expiry-en554/CHECKPOINT.md', '../2026-11-28-expiry-en554/source554.py']))
packet = dict(document=args.document, document_sha256=sha256(doc.read_bytes()).hexdigest(),
    wallet_rupees=30000, session_loss_rupees=10000, risk_scope='shared_session',
    candidate_fixed_ticket_cap_rupees=None, qualified_profit=False, families=families,
    carried_families=['EN554','EN555','EN561','EN562','EN563'],
    carried_review='../2026-11-28-expiry-en554-plan/claude-review-r2.json')
(here/args.out).write_text(json.dumps(packet, indent=2, ensure_ascii=False)+'\n', encoding='utf-8', newline='\n')
print(packet['document_sha256'], len(families), 'new families; five unchanged carries outside review packet')

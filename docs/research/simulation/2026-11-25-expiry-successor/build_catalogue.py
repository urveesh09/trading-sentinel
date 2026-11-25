"""Generate navigation and declared finite grids, not strategy code or P&L."""
from pathlib import Path
import hashlib
import itertools
import json
import re
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
SIM = HERE.parent

GRIDS = [
    (314, 'Persistent trend level', {'window_minutes': [5, 10, 15], 'entry_ER': [.45, .60]}),
    (315, 'Directional change confirmation', {'reversal_sigma': [1, 1.5, 2], 'extension_sigma': [0, .5]}),
    (316, 'Option response residual', {'horizon_minutes': [1, 2, 3], 'residual_z': [1, 2]}),
    (317, 'Confirmed regime reversal', {'confirmation_bars': [2, 3], 'excursion_sigma': [1, 2, 3]}),
    (318, 'Received quote execution', {'arrival_delay_seconds': [.25, 1, 3], 'original_limit_fraction': [.01, .02]}),
    (319, 'Winner exit interaction', {'parent': ['L_PROTECTED', 'EN313:0008'], 'exit': ['STALL4', 'HOLD2', 'FIRST_TRUE', 'BOTH_NOW']}),
    (320, 'Controller concurrency quota', {'controller': ['LEGACY', 'PROTECTED'], 'concurrent_campaigns': [1, 2], 'quota': ['INHERITED_RELEASE_1430', 'FIXED_ALL_DAY']}),
    (321, 'Dated contract affordability', {'contract_basis': ['NORMALIZED', 'DATED_VERIFIED'], 'initial_cap': [2500, 5000]}),
    (322, 'Protected auxiliary sources', {'source': ['LEVEL10_060', 'DC15_050', 'RESIDUAL2_Z2', 'REVERSAL2_K2'], 'exit': ['NATIVE', 'STALL4']}),
    (323, 'Fixed state composition', {'deployment': ['REPLACE_L', 'AUXILIARY_TO_L'], 'cost_gate': ['OFF', 'ON'], 'exit': ['NATIVE', 'FIRST_TRUE_319']}),
]

# Ranges identify navigation, not a claim that every historical source was audited today.
CHAPTERS = [
    ('Origin', 'A/B/C and E01 to E03.2', '2026-11-03-expiry-e032', 'PLAN.md', 'Read the original paper-book design and dated E03 reports first; policies and fees have changed.'),
    ('1/2', 'EN01-EN10', '2026-11-17-expiry-en', 'ANATOMY.md', 'Execution/recording fixes; fresh 2023 exam fails; looser gates and larger puts do not generalize.'),
    ('3', 'EN11-EN25', '2026-11-17-expiry-en', 'ANATOMY3.md', 'Faster/no stops, straddles, second pushes and patient entry; many costs exceed signals.'),
    ('4', 'EN26-EN40', '2026-11-17-expiry-en', 'ANATOMY4.md', 'Fresh 2026/SENSEX failure; two tail days dominate; combine only with proper separate budgets.'),
    ('5', 'EN41-EN55', '2026-11-18-expiry-en41', 'ANATOMY5.md', 'EN55 learned composition; packet estimates are not exchange fills; later adverse-selection qualification.'),
    ('6', 'EN56-EN70', '2026-11-18-expiry-en56', 'ANATOMY6.md', 'Hindsight opportunities versus entry economics; passive survival fragile; paper cannot confirm queue fills.'),
    ('7', 'EN71-EN85', '2026-11-18-expiry-en71', 'ANATOMY7.md', 'Option-side information does not cover costs; paired call/put accuracy correction; forward runner.'),
    ('8', 'EN86-EN95', '2026-11-18-expiry-en86', 'LESSONS8.md', 'EN87 OI lead on matched exposure, not qualified and not a native E03 all-metric winner.'),
    ('9', 'EN96-EN110', '2026-11-18-expiry-en96', 'ANATOMY9.md', '318 variants; low trade support blocks selectors; higher target/nearer strike/hold tail effects.'),
    ('10', 'EN111-EN125', '2026-11-18-expiry-en111', 'ANATOMY10.md', 'Runner giveback, nearer contracts, call-only OI and latency; comparator-sensitive nominations.'),
    ('11', 'EN126-EN135', '2026-11-18-expiry-en126', 'LESSONS11.md', 'Read component attribution and implementation limits before reusing apparent improvements.'),
    ('12', 'EN136-EN145', '2026-11-18-expiry-en136', 'LESSONS12.md', 'Positive development rows without durable superiority; data/controller and verification qualifications.'),
    ('13', 'EN146-EN160', '2026-11-20-expiry-en146', 'LESSONS13.md', 'Includes a versioned independent risk-budget dispatcher correction; no nomination.'),
    ('14', 'EN161-EN170', '2026-11-21-expiry-en161', 'LESSONS14.md', 'Modeled 7.70 to 149.10 tail exists, but one lot and best-day dependence are not wallet-wide skill.'),
    ('15', 'EN171-EN180', '2026-11-23-expiry-en171', 'ANATOMY15.md', 'Shared-slot/capital and management families; read subsequent corrected quote-availability ancestry.'),
    ('16', 'EN181-EN185', '2026-11-23-expiry-en181', 'ANATOMY16.md', 'Extra learning families and independent alias/reference/scenario audits.'),
    ('17 invalid /18 corrected', 'EN186-EN200', '2026-11-23-expiry-en186-corrected', 'IMPL18.md', 'Corrected one-lot quote eligibility and unknown progress; invalid round17 partial results stay preserved.'),
    ('19', 'EN196 capacity permutations', '2026-11-23-expiry-en196-capacity', 'ANATOMY19.md', 'Higher-capital/capacity structural contrasts; do not mix risk changes with entry alpha.'),
    ('20', 'EN201-EN210', '2026-11-23-expiry-en201', 'LESSONS20.md', 'Early 0.25R gain-only additions; many cushion/retry/target rules cannot act.'),
    ('21', 'EN211-EN225', '2026-11-24-expiry-en211', 'LESSONS21.md', 'Delay often removes one huge winner; wider limit costly at normal speed; entry quality ceiling.'),
    ('22', 'EN226-EN240', '2026-11-24-expiry-en226', 'LESSONS22.md', 'New impulses fade and cost money; persistent-trend gating is the useful lead.'),
    ('23', 'EN241-EN245', '2026-11-24-expiry-en241', 'LESSONS23.md', 'Strict trend auxiliary adds activity; shared slots and larger size change drawdown.'),
    ('24', 'EN246-EN260', '2026-11-24-expiry-en246', 'LESSONS24.md', 'Native-second studies; invalid depth diagnostic and corrected arrival evidence are separate.'),
    ('25', 'EN261-EN273', '2026-11-24-expiry-en261', 'LESSONS25.md', 'No-chase helps trend stream and harms P21; quote fills can alter whole campaign selection.'),
    ('26', 'EN274-EN278', '2026-11-24-expiry-en274', 'LESSONS26.md', 'L is a genuine development lead; thin tails, ordinary/adverse admission differences and latency remain.'),
    ('27', 'EN279-EN293', '2026-11-24-expiry-en279', 'LESSONS27.md', 'Cost/response/slots; preserve strict detector state; EARLY/LEASE mismatch quarantined.'),
    ('28', 'EN294-EN298', '2026-11-24-expiry-en294', 'LESSONS28.md', 'Full LEASE_V2 corrections, small C/A effects and independent wallet audit.'),
    ('29 proposal audit', 'EN299-EN313 pre-review', '2026-11-24-expiry-en299-proposal', 'FINDINGS29.md', 'Ordinary A continuous path halts despite positive fresh-session 2026; original disclosure.'),
    ('29 implemented', 'EN299-EN313', '2026-11-25-expiry-en299', 'LESSONS29.md', '95 cells; C+A protected and two thin exit leads; first-attempt failure and pre-freeze preview disclosed.'),
]


def write(name, x):
    text = json.dumps(x, indent=2, ensure_ascii=False) + '\n' if not isinstance(x, str) else x
    (HERE / name).write_text(text, encoding='utf-8', newline='\n')


def main():
    fams = []
    for n, title, axes in GRIDS:
        cells = [dict(id=f'EN{n}:{i:04d}', parameters=dict(zip(axes, values)))
                 for i, values in enumerate(itertools.product(*axes.values()), 1)]
        fams.append(dict(family=n, title=title, axes=axes, cells=cells))
    assert sum(len(f['cells']) for f in fams) == 66
    write('family-grids30.json', dict(status='PROPOSAL_NOT_EXECUTABLE_FREEZE', primary_cells=66, families=fams))
    tracked = set(subprocess.check_output(['git', 'ls-files'], cwd=REPO, text=True).splitlines())
    docs = []
    for p in sorted((REPO / 'docs').rglob('*.md')):
        if '_local' in p.parts or HERE in p.parents:
            continue
        rel = p.relative_to(REPO).as_posix()
        if 'expiry' not in rel.lower() and not p.name.startswith('EXPIRY_'):
            continue
        raw = p.read_bytes(); text = raw.decode('utf-8-sig', errors='replace')
        docs.append(dict(path=rel, tracked=rel in tracked, sha256=hashlib.sha256(raw).hexdigest(),
                         headings=[dict(line=i, text=line.lstrip('# ')) for i, line in enumerate(text.splitlines(), 1) if re.match(r'#{1,3} ', line)],
                         mentioned_EN=sorted(set(int(n) for n in re.findall(r'\bEN0*(\d{1,3})(?!\d)', text)))))
    chapters = []
    lines = ['# Expiry research history and navigation\n',
             'This is a navigation map, not a new independent verification of every old result. Read later correction/disclosure chapters before trusting an earlier figure. Historical readme status can be stale; current source, freeze and runtime evidence take precedence.\n',
             '## Origin before EN slots\n',
             '- [Original October 5 paper-book design](../../../2026-10-05-expiry-day-paper-book.md).\n',
             '- [Earlier November 2 succession](../../../EXPIRY_SUCCESSOR_HANDOVER_2026-11-02.md).\n',
             '- [E01](../../../EXPIRY_RESEARCH_E01.md), [E02](../../../EXPIRY_RESEARCH_E02.md), [E03](../../../EXPIRY_RESEARCH_E03.md), [E03.1](../../../EXPIRY_RESEARCH_E031.md), [E03.2](../../../EXPIRY_RESEARCH_E032.md), [structure](../../../EXPIRY_RESEARCH_E032_STRUCTURE.md), [puts](../../../EXPIRY_RESEARCH_E032_PUTS.md).\n',
             '\n## Round map\n', '| Round | Slots | Read first | Lesson / caution |', '|---|---|---|---|']
    for rnd, slots, folder, f, lesson in CHAPTERS:
        p = SIM / folder / f
        assert p.is_file(), p
        chapters.append(dict(round=rnd, slots=slots, first=p.relative_to(REPO).as_posix(), lesson=lesson))
        lines.append(f'| {rnd} | {slots} | [{f}](../{folder}/{f}) | {lesson} |')
    lines += ['\n## Available chapter inventory\n',
              'The machine-readable [history-index.json](history-index.json) includes every available expiry-named Markdown chapter outside ignored `_local` folders at inventory time, its SHA256, tracked/untracked status, headings with line numbers and EN mentions. An EN mention is a search lead, not proof that the file implements that slot. Untracked chapters are local context and will not arrive in a plain Git clone.\n',
              'To inspect a family, start at its round row, then read PLAN/IMPL, COMPONENTS, ANATOMY and all-cell tables, the registry/source freeze, failed-attempt disclosures, independent verification and stress/archive manifests. Inspect earlier/later reviews before reusing a component. Use `rg -n "EN205|add" <round folder>` rather than loading all archives into the conversation.\n',
              '## Corrections requiring special attention\n',
              '- [Round18 availability correction](../2026-11-23-expiry-en186-corrected/IMPL18.md).\n',
              '- [Round24 depth timing erratum](../2026-11-24-expiry-en246/DEPTH_ERRATA24.md).\n',
              '- [Round27 effective implementation](../2026-11-24-expiry-en279/IMPLEMENTATION27.md), then [round28 LEASE_V2 / wallet verification](../2026-11-24-expiry-en294/VERIFICATION27_28.md).\n',
              '- [Proposal29 ordinary continuity disclosure](../2026-11-24-expiry-en299-proposal/FINDINGS29.md).\n',
              '- [Round29 preview and failed-attempt recovery](../2026-11-25-expiry-en299/IMPL29.md), then [this targeted review](REVIEW29.md) for halt dates, SENSEX and campaign/date qualifications.\n']
    write('HISTORY.md', '\n'.join(lines) + '\n')
    write('history-index.json', dict(scope='Navigation inventory only; not a whole-history audit', chapters=chapters, documents=docs))
    print('CATALOGUE', len(chapters), 'chapters;', len(docs), 'documents; 10 families / 66 cells')


if __name__ == '__main__':
    main()

# Configuration and handoff verification

2026-11-28, Dev base `3c6da18f`. This change adds custom agent definitions and
shared research instructions, not a scored strategy. Delivery identity is the
commit containing this document; `git log -1 -- docs/agents/family-research`
returns it after commit. Prior budget amendment remains a separate commit.

## Checks

* Installed Codex CLI version 0.147.0; current official manual fetched through
  the openai-docs skill. Standalone personal/project TOML supported; required
  fields name/description/developer_instructions, model/effort supported.
* Installed UTF-8 model catalog contains `gpt-6.1-sol` and `gpt-6.2-astra`,
  both with high effort. No catalog credentials/identity or global config
  are copied into research artifacts.
* `python -B docs/agents/family-research/check_agents.py --install`: validates
  both definitions, shared-document links, model support and existing targets
  before writing. Exact personal copies installed. Repeating the normal check
  verifies byte identity; different pre-existing files are refused.
* `python -B -m unittest discover -s docs/agents/family-research -p test_packets.py -v`:
  13 tests, including stale proposal/review hashes, omitted/duplicate IDs,
  wrong risk scope/candidate cap, profit claims, verdict coverage, unsupported
  model effort, conflict-before-write and idempotent byte-exact installation.
* `codex debug prompt-input 'agent discovery diagnostic'`: exit0, no stderr;
  neither custom name is exposed in this command's three-message prompt list.
  This diagnostic does not confirm or refute role discovery in a new chat.
  No model run was launched and no independent family review was fabricated.
* `python scripts/build_system_code_atlas.py`: regenerate and check that the
  runtime source atlas has no unintended changes. Documentation Python helpers
  do not change live trading modules.

The Python used for local checks is
`C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B`. A new chat or client
reload may be needed for role discovery; use the invocation in README. Static
validation is not a behavioral benchmark of either model or a profit test.

## Preservation and limits

Canonical definitions are tracked in Dev `.codex/agents`; installed copies
are in the user's `.codex/agents`, outside either working tree. Global model,
provider, approval, sandbox, MCP and concurrency settings were not changed.
Shared knowledge points to current Dev artifacts and checks drift; the agents
do not magically inherit all historical chats or every unexamined old ledger.
The packet helper checks structural identity/coverage, not economic truth.
Risk implementation still needs independent executable checks.

Production tracked checkout was clean at `55b5e942`; runtime health/image was
not measured by this setup. Existing Dev edits and `.agents/skills` were
preserved. Only the new agents/documents and four isolated guide prefixes
are staged. Immediately after commit, doc_cycle37 verifies committed guide
prefixes and unchanged pre-existing working tails. No provider request,
Production export, reserved-outcome score, runtime change, push or deployment.

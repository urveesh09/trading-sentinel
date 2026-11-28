# Claude as family-verifier (Codex planner → Claude reviewer → owner)

Owner workflow since 2026-11-28: the Codex `family-planner` designs, a Claude
Code session acts as `family-verifier`, Codex resolves the feedback and reports
to the owner. The owner develops and tests. The Codex `family-verifier` role
stays installed, but the planner uses it only when the owner asks for it.

The bridge is the `claude-delegate` skill (`.agents/skills/claude-delegate`,
from `amelnagdy/delegate-skills`). It runs `claude -p` and writes a
`result.json` with `status`, `sessionId` and `finalMessage`.

## One persistent verifier session

The verifier is one named, resumable Claude session, not a new one per review.
Its id is stored locally (untracked, machine-specific) in
`.codex/claude-verifier-session.json`:

```json
{"sessionId": "…", "started": "2026-11-28", "reviews": ["<proposal sha256>", "…"]}
```

- First review (no file): dispatch without `--session`. The helper records
  the new `sessionId`.
- Every later review and every rebuttal: pass `--session <sessionId>`. Claude
  keeps what it has already read and rejected, so repeated ideas are easier
  to catch.
- Start a fresh session (delete the file) when the owner asks, when a new
  research campaign starts, or when a resume fails. Use `--autocompact 400k`
  so long sessions stay usable.
- Continuity is a convenience, not evidence. Each review still re-reads the
  current proposal, its hash and the nearest prior sources.

## Dispatch (Codex runs this)

Write the brief below to a file, then run (Git Bash syntax; it needs network,
so run it outside or above the Codex sandbox if Claude cannot authenticate):

Always use the owner's `claude2` account (`~/.claude-acct2`), never the
default `claude` login. `claude2` is a PowerShell function the relay cannot
call, so set the same variable it sets. The stored session id only resumes
under this account.

```bash
CLAUDE_CONFIG_DIR="$HOME/.claude-acct2" node .agents/skills/claude-delegate/scripts/relay.mjs --brief <brief.txt> \
  --cd C:/Users/Urveesh/Desktop/trading-sentinel --read-only \
  --model claude-opus-5-5 --effort high --autocompact 400k \
  --max-turns 120 --timeout 1h30m [--session <sessionId>]
```

PowerShell equivalent: `$env:CLAUDE_CONFIG_DIR = "$HOME\.claude-acct2"; node .agents/skills/claude-delegate/scripts/relay.mjs ...`

`--read-only` = Claude plan mode with Read/Glob/Grep only. It cannot edit,
write or run shell commands, and it does not load skills. That is why it
returns the review as text and the helper saves it verbatim. Leave out
`--read-only` only if the owner approves a review that needs to run a
reconstruction check. Native Windows does not sandbox Claude's shell.

Then save the outputs (verbatim, and validated against `check_agents.py`):

```bash
python docs/agents/family-research/save_claude_review.py \
  --result <relay out dir>/result.json --proposal <proposal packet.json> \
  --round 1
```

This writes `CLAUDE_REVIEW_R<n>.md`, `claude-review-r<n>.json` and
`claude-verifier-run-r<n>.json` (relay metadata) next to the proposal packet
and updates the session file. The planner must not edit these files. A
correction is a new round.

## Brief template (round 1)

```text
You are family-verifier for Trading Sentinel. Read and follow
.claude/agents/family-verifier.md as your complete role, including the
documents it says to read. You run read-only: you cannot write files, so
your final message is your deliverable.

Review: <absolute proposal document path>
Document SHA256: <sha256>
Packet: <proposal packet.json path>   Base HEAD: <git rev-parse HEAD>
Supporting paths: <nearest-prior artifacts, code, manifests>
Owner request this proposal answers: <one or two lines>

Do not approve because you were asked to. Independently check novelty
against the nearest prior work, feasibility, economics and detectability.

End your final message with exactly these two blocks and nothing after them:
<<<REVIEW_MD
(full review following docs/agents/family-research/REVIEW_TEMPLATE.md;
reviewer identity: Claude Code family-verifier, model + session)
REVIEW_MD>>>
<<<REVIEW_JSON
(review packet per docs/agents/family-research/PACKETS.md: proposal_document_sha256,
qualified_profit false, one entry per family with verdict from
PROCEED_RESEARCH|PROCEED_PILOT|REVISE|ALIAS_REUSE|DATA_BLOCKED|SUPPORT_BLOCKED|RETIRE)
REVIEW_JSON>>>
```

## Rebuttal (round 2, at most two exchanges by default)

Resume the same session with `--session <sessionId>` and a delta brief.
Include the revised proposal path and new SHA256 if it changed, and an issue
table with finding / accept or rebut / evidence (path:line or counterexample).
Ask Claude to reconsider each item, correct its own errors and return the
same two blocks. Save with `--round 2`. A changed proposal hash invalidates
the earlier verdict.

## Report to the owner

Codex reports: proposal path and hash; Claude's verdict per family; the
issue table and how each item was resolved; unresolved material choices for
the owner; relay status, session id and cost. Mark it as research approval
only. It is not a profit claim and not authorization to deploy. If Claude is
unavailable (`claude_unavailable`, timeout, empty review blocks), report the
review as pending. Do not write the verdict in the planner's voice.

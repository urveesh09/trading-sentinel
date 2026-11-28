# Codex as family-verifier (Claude planner → Codex reviewer → owner)

This mirrors [CLAUDE_VERIFIER.md](CLAUDE_VERIFIER.md). When the owner makes
families in Claude Code, the Claude `family-planner` designs them, one
persistent Codex session acts as `family-verifier` (`gpt-6.2-sol`, high,
read-only), and Claude resolves the feedback and reports to the owner. The
owner develops and tests.

The bridge is the `codex-delegate` skill (`.agents/skills/codex-delegate`).
It runs `codex exec` and writes a `result.json` with `status`, `threadId`
and `finalMessage`. Codex loads the repo's AGENTS.md automatically.

## One persistent verifier session

The Codex thread id is stored locally (untracked, machine-specific) in
`.claude/codex-verifier-session.json`:
`{"sessionId": "<threadId>", "started": "…", "reviews": ["<sha256>", …]}`.

- First review (no file): dispatch without `--session`.
- Every later review and every rebuttal: `--session <sessionId>`. Never
  `--resume-last`, because "last" is global and another Codex chat can take it.
- Delete the file to start fresh: when the owner asks, when a new campaign
  starts, or when a resume fails. Continuity is a convenience, not evidence.

## Dispatch (Claude runs this, Bash tool with `run_in_background: true`)

```bash
node .agents/skills/codex-delegate/scripts/relay.mjs --brief <brief.txt> \
  --cd C:/Users/Urveesh/Desktop/trading-sentinel --read-only \
  --model gpt-6.2-sol --effort high --timeout 1h30m [--session <sessionId>]
```

Pass `--read-only`, `--model` and `--effort` again on every resume, because
Codex does not carry them over. Codex's read-only sandbox enforces no
writes but allows read-only shell commands, so the verifier can run small
read-only checks. Then save the review verbatim:

```bash
python docs/agents/family-research/save_claude_review.py --reviewer codex \
  --result <relay out dir>/result.json --proposal <proposal packet.json> --round 1
```

This writes `CODEX_REVIEW_R<n>.md`, `codex-review-r<n>.json` and
`codex-verifier-run-r<n>.json` next to the packet, validates them with
`check_agents.py` and updates the session file. The planner never edits them.

## Brief template (round 1)

```text
You are family-verifier for Trading Sentinel. Read .codex/agents/family-verifier.toml
and follow its developer_instructions as your complete role, including the
documents it says to read. You run in a read-only sandbox: do not try to
write files. Your final message is your deliverable.

Review: <absolute proposal document path>
Document SHA256: <sha256>
Packet: <proposal packet.json path>   Base HEAD: <git rev-parse HEAD>
Supporting paths: <nearest-prior artifacts, code, manifests>
Owner request this proposal answers: <one or two lines>

Do not approve because you were asked to. Independently check novelty
against the nearest prior work, feasibility, economics and detectability.

End your final message with exactly these two blocks and nothing after them:
<<<REVIEW_MD
(full review per docs/agents/family-research/REVIEW_TEMPLATE.md;
reviewer identity: Codex family-verifier, gpt-6.2-sol high + thread id)
REVIEW_MD>>>
<<<REVIEW_JSON
(review packet per docs/agents/family-research/PACKETS.md: proposal_document_sha256,
qualified_profit false, one entry per family with verdict from
PROCEED_RESEARCH|PROCEED_PILOT|REVISE|ALIAS_REUSE|DATA_BLOCKED|SUPPORT_BLOCKED|RETIRE)
REVIEW_JSON>>>
```

Rebuttal (round 2, at most two exchanges): resume with `--session`, send the
revised path and new SHA256 if it changed plus an issue table (finding /
accept or rebut / evidence). Ask for the same two blocks. Save with
`--round 2`. A changed hash invalidates the earlier verdict.

## Report to the owner

Report the proposal and hash, Codex's per-family verdicts, the issue table
and how each item was resolved, unresolved owner choices, and relay status
and thread id. It is research approval only: not a profit claim and not
authorization to deploy. If Codex is unavailable or the blocks are missing,
report the review as pending. Do not write the verdict in the planner's voice.

# family-validator handoff (tester → validator → tester)

Every family-tester, Codex or Claude, runs the Claude **family-validator**
(`claude-opus-5-5`, medium, correctness only;
[role](../../../.claude/agents/family-validator.md)) itself after it finishes a
family. The owner never has to trigger it. A different model from the tester
gives an independent check, and medium effort keeps it cheap.

## How the tester invokes it

1. **Claude tester with the Agent tool available:** launch the
   `family-validator` subagent with the handoff below.
2. **Otherwise (Codex tester, or a Claude tester running as a subagent):**
   use the `claude-delegate` relay on the owner's `claude2` account, in
   write mode (not read-only, because the validator may fix things):

```bash
CLAUDE_CONFIG_DIR="$HOME/.claude-acct2" \
node .agents/skills/claude-delegate/scripts/relay.mjs --brief <brief.txt> \
  --cd C:/Users/Urveesh/Desktop/trading-sentinel \
  --model claude-opus-5-5 --effort medium --timeout 2h
```

PowerShell: `$env:CLAUDE_CONFIG_DIR = "$HOME\.claude-acct2"; node ...`.
Use a fresh session per family, which keeps context small. Use
`--session <sessionId>` only to re-check the same family after a fix. The relay
blocks `git commit` in the child, so in relay mode the validator leaves fixes
uncommitted and the tester commits them (see below). Native Windows does not
sandbox Claude's shell. Never point it at Production.

## Handoff / brief

```text
You are family-validator for Trading Sentinel. Read and follow
.claude/agents/family-validator.md as your complete role.
Checkpoint: <path>   Result commits: <shas>   Base HEAD: <sha>
Frozen plan/proposal: <path> (sha256 <hash>)
Commands run: <exact commands>   Result artifacts: <paths>
Reported totals: <trades, net P&L, fees, peak risk, per-day>
Mode: <subagent: commit fixes yourself | relay: do not commit, list every changed file>
Return your verdict PASS / FIXED / FAIL and report as the role specifies.
```

## After the verdict

- **PASS:** the tester reports the results as validated.
- **FIXED:** the tester reads the validator's diff, re-runs the gates, and
  commits relay-mode fixes as `validator: fix <what>` (checking no unrelated
  files are staged). Then it re-runs the validator once on the same session if
  a fix changed reported numbers, and reports with the fix commits.
- **FAIL:** the tester fixes the named defect or reports it to the owner as
  blocking. It must not report the results as validated.
- **Validator unreachable** (`claude_unavailable`, timeout, empty report): the
  tester reports "validation pending" with the relay result path.

Cap: at most two validator passes per family by default. Record the verdict,
session id and relay result path in the checkpoint.

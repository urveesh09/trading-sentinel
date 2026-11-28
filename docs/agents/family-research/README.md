# Persistent family research agents

Three Codex custom agents for research:

| Role | Model / effort | Responsibility |
|---|---|---|
| `family-planner` | `gpt-6.1-sol` / high | Investigate, design meaningful families, explain their incremental value |
| `family-verifier` | `gpt-6.2-sol` / high | Independently challenge novelty, feasibility, economics and evidence |
| Claude `family-tester` / `family-validator` | `claude-sonnet-5-5` xhigh / `claude-opus-5-5` medium | Tester builds and tests; validator then checks correctness only (gates, spec match, causality, recomputed money), fixes clear defects, returns PASS/FIXED/FAIL. Both testers invoke it themselves via [VALIDATOR.md](VALIDATOR.md) |
| Codex `family-verifier` for Claude-made families | `gpt-6.2-sol` / high, persistent thread | Claude planner dispatches via [CODEX_VERIFIER.md](CODEX_VERIFIER.md) and reports |
| Claude `family-verifier` (default reviewer) | `claude-opus-5-5` / high, persistent session | Same role, run by Claude via [CLAUDE_VERIFIER.md](CLAUDE_VERIFIER.md); Codex planner dispatches and reports |
| `family-tester` | `gpt-6.2-sol` / high | Implement, replay, reconcile and commit authorized family tests |

Versioned definitions: [planner](../../../.codex/agents/family-planner.toml),
[verifier](../../../.codex/agents/family-verifier.toml), [tester](../../../.codex/agents/family-tester.toml). Exact personal copies
are installed in `C:/Users/Urveesh/.codex/agents/`, so invocation from the
Production project can still direct research to Dev. They read these shared
documents by absolute Dev location. They do not inherit this entire chat
automatically. Knowledge comes from these sources and current checkout reads.

Start a new Codex chat and ask:

> Use family-planner to investigate the latest accepted expiry results and
> propose only worthwhile families. Then have family-verifier independently
> review the saved proposal, including prior duplicates and attainable support.
> Let the planner respond to objections before returning the final disposition.

To implement, ask: “Use family-tester to implement and test the supported
stages of the saved family plan, with one results commit per tested family.”
The tester follows the [execution playbook](TESTING_PLAYBOOK.md). Merely
planning or approving research does not deploy or alter a live strategy. A
parent agent must use its available orchestration; these files do not create
an automatic pipeline, a schedule, or a new chat. A client may need a new chat
to discover newly installed roles. Model/effort settings govern the custom
agent when it is launched, not the already-running parent chat.

Read [current state](CURRENT_STATE.md), [inheritance](INHERITANCE.md),
[workflow](WORKFLOW.md), [review rubric](REVIEW_RUBRIC.md),
[proposal template](PROPOSAL_TEMPLATE.md) and [review template](REVIEW_TEMPLATE.md).
Use [the packet contract](PACKETS.md) for machine-checkable review coverage.
An extra packet is optional for a small discussion; equivalent explicit fields
and exact proposal identity are still required. Do not let paperwork replace
actual research or an independent review.

Configuration procedure follows the current [official custom-agent guide](https://learn.chatgpt.com/docs/agent-configuration/subagents.md):
standalone TOML with name, description, developer_instructions and optional
model/effort. No speculative global registration, permissions or concurrency
settings are added. Local CLI/catalog support is checked separately from an
actual model trial. A stronger reviewer model is a choice for challenging
reasoning, not a guarantee of correctness.

From Dev, using Python 3.11+:

```powershell
python -B docs/agents/family-research/check_agents.py
python -B docs/agents/family-research/check_agents.py --install
python -B -m unittest discover -s docs/agents/family-research -p test_packets.py -v
```

Installation refuses any different existing personal file and never edits
global config. Updates should be reviewed in Dev first; explicitly reconcile
an older installed definition rather than silently replacing it. Rollback:
revert the Dev commit, and remove only personal copies whose hashes match the
definitions being rolled back. Keep unrelated personal agents and files.

The roles have no private credentials or magical market access. They inherit
the launching session's tools and permissions. Neither paper profits, a review
verdict nor static configuration checks establish a profitable successor.

**EN slot history:** [EN_LESSONS.md](EN_LESSONS.md) (hand-written good/bad and do-not-repeat list) and
[EN_REGISTRY.md](EN_REGISTRY.md) (one generated line per EN slot; regenerate with `build_en_registry.py`).

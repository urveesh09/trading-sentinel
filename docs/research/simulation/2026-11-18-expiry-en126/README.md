# Round 11 — audit and next-family handover

Start with [REVIEW11.md](REVIEW11.md), then the
[EN126–EN135 developer specification](../../../EXPIRY_RESEARCH_EN126_EN135.md).
The specification has140 proposed cells across10 families. No new family has
been implemented or scored. Source-gated cells are not invented simulations.

`audit11.py` independently revalidates the frozen round10; `claims11.py`
re-derives published contrasts; `defects11.py` demonstrates two research-clock/
controller defects; `proposal11.py` checks the successor's inventory and links.
Run with the isolated runtime stated in REVIEW11, offline. All outputs stay
here. Frozen EN111 sources/results and live E03.2/EN55 stay unchanged.

Receipts: `fresh-integrity11.json`, `fresh-mechanics11.json`,
`fresh-verification10.json`, `claims11.json`, `defects11.json`,
`families11-proposed.json`, `proposal-verification11.json`.

The previous round's unfinished COMPONENTS10/README/shared summaries remain
developer work; this handover does not silently complete or rewrite them.
Plan:PLAN11.md. Research sources:SOURCES11.md. Deployment/commit:STATUS11.md.

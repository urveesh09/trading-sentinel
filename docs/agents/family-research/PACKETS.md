# Optional machine-checkable handoff

Markdown is the substantive design/review. For multi-family handoff save a
small JSON packet alongside it so stale reviews and missing coverage are caught.
Use `check_agents.py --proposal packet.json --review review.json`. The helper
checks structure/identity only; it does not perform independent research.

Proposal fields:

```json
{
  "document": "proposal.md",
  "document_sha256": "64 lowercase hex characters from the saved document",
  "wallet_rupees": 30000,
  "session_loss_rupees": 10000,
  "risk_scope": "shared_session",
  "candidate_fixed_ticket_cap_rupees": null,
  "families": [
    {
      "id": "EN546", "question": "a falsifiable question",
      "mechanism": "why it can change paid outcomes or useful knowledge",
      "nearest_prior": ["EN201"],
      "difference": "the effective new premise",
      "data_support": "inputs, gaps, clocks and independent examples",
      "contrasts": ["full headroom", "staged commitment"],
      "falsification": "what result ends this premise",
      "evidence": ["path plus specific claim checked"]
    }
  ]
}
```

Review fields:

```json
{
  "proposal_document_sha256": "exact proposal document hash",
  "qualified_profit": false,
  "families": [
    {
      "id": "EN546", "verdict": "PROCEED_PILOT",
      "reason": "evidence-based reason for this stage",
      "checked_evidence": ["actual inspected source or artifact"],
      "unchecked": ["not a broker execution validation"],
      "next_action": "bounded supported experiment or required repair"
    }
  ]
}
```

Paths resolve relative to the packet. `nearest_prior` may say `NONE_FOUND`
only with a documented search in the evidence list. Lists are not substitutes
for actual inspected evidence. Helpers reject duplicate/omitted IDs, stale
hashes, invented verdicts, a fixed candidate ticket cap, or nonshared session
risk. Old capped controls may appear in the document; the top-level budget
describes candidates. New owner instructions require an explicit contract
revision, not silent bypass. Arithmetic/execution risk remains a separate
implementation audit.

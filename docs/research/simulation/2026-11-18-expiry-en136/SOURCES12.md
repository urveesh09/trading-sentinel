# Primary sources and what they justify

Consulted November18,2026. These sources motivate research and evidence
contracts, not a claim any Sentinel variation earns money. Numerical Sentinel
results are from the frozen round11 archive, not a public paper.

1. [ICICI official Python SDK](https://github.com/Idirect-Tech/Breeze-Python-SDK)
   documents historical-v2 one-second and minute intervals and a1,000-candle
   maximum. Its broad history-access wording does not guarantee specific
   expired contracts exist. The local16-minute second windows protect against
   silent truncation. Actual timestamps/returned expiry still need validation.

2. [Breeze API reference](https://api.icicidirect.com/breezeapi/documents/index.html)
   documents100 calls/minute and5,000/day. Local guarded cap4,800 and shared
   pre-call accounting remain stronger operational constraints. Its introductory
   exchange coverage language differs from locally observed BFO/SENSEX support;
   the existing validated route must pass its guards, not be inferred from a
   generic marketing paragraph.

3. [OIC: Gamma](https://www.optionseducation.org/advancedconcepts/gamma)
   explains changing directional sensitivity, especially near expiry/ATM.
   It motivates EN140's quantity/contract trade-off. It does not predict when
   the underlying moves or which affordable option is best. No Greek estimate
   replaces full-premium reserve or observed execution costs.

4. [Leung and Zhang: Optimal Trading with a Trailing Stop](https://arxiv.org/abs/1701.03960)
   studies acquisition and liquidation jointly under a specified diffusion and
   trailing constraint, including profit-taking. It motivates matched banking/
   runner controls and an incremental continuation question (EN136/138/141).
   It does not establish our target, time horizon, model or Indian expiry edge.

5. [Lehalle and Mounjid: Limit Order Strategic Placement with Adverse Selection
   Risk and the Role of Latency](https://arxiv.org/abs/1610.00261)
   relates order placement, adverse selection and delay. It motivates accounting
   for post-arrival capacity and deadline behaviour in EN143. Its findings do
   not verify our paper orders, exchange queue position or exact fill rates.

6. [Gibbs and Candes: Conformal Inference for Online Prediction with Arbitrary
   Distribution Shifts](https://www.jmlr.org/papers/v25/22-1218.html)
   addresses sequential predictive uncertainty under changing distributions.
   It motivates treating recent deterioration and uncertainty as actual research
   questions. We do NOT claim our simple bootstrap/controller implements this
   method, inherits its guarantees, or produces reliable per-trade confidence
   from sparse dependent expiry observations. A conformal wrapper cannot itself
   create a positive expected option payoff.

7. [Cawley and Talbot: On Over-fitting in Model Selection and Subsequent
   Selection Bias in Performance Evaluation](https://www.jmlr.org/papers/v11/cawley10a.html)
   shows that choosing models using a noisy finite evaluation set can overfit
   the selection criterion itself. It motivates preserving all variations,
   semantic deduplication, date-level support, immutable external/forward tests
   and restrained claims after many rounds. Freezing another round does not
   make already-inspected dates unseen again.

Local operational references, read without executing a downloader:

- C:/Users/Urveesh/.codex/skills/expiry-download/SKILL.md
- C:/Users/Urveesh/.codex/skills/expiry-download/references/afternoons-20261118.md
- C:/Users/Urveesh/.codex/skills/expiry-download/targets/afternoons-20261118.json
- C:/Users/Urveesh/.codex/skills/breeze-history-download/SKILL.md
- C:/Users/Urveesh/.codex/skills/breeze-history-download/references/new-target.md
- C:/Users/Urveesh/.codex/skills/breeze-history-download/references/api-and-storage.md

Receipt statements were read; the original database was not newly audited or
copied, and no API/authentication/session/account/broker operation was invoked.

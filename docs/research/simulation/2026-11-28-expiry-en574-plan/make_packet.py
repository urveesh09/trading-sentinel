"""Bind the EN574-EN583 proposal document to the review packet (docs/agents/family-research/PACKETS.md)."""
from hashlib import sha256
from pathlib import Path
import argparse
import json

parser = argparse.ArgumentParser()
parser.add_argument("--document", default="PROPOSAL.md")
parser.add_argument("--out", default="packet.json")
args = parser.parse_args()
here = Path(__file__).resolve().parent
COMMON = ["EVIDENCE.md", "derivation-results.json", "cohort-register.json"]
ENGINE = ["../expiry_replay/README.md", "../expiry_replay/bars.py", "../expiry_replay/bar_replay.py"]
EN564 = ["../2026-11-28-expiry-en564/retest.py", "../2026-11-28-expiry-en564/REPORT.md"]


def family(identity, question, mechanism, prior, difference, data, contrasts, falsification, evidence):
    return dict(id=identity, question=question, mechanism=mechanism, nearest_prior=prior,
                difference=difference, data_support=data, contrasts=contrasts, falsification=falsification,
                evidence=COMMON + evidence)


families = [
    family("EN574", "Can the shared engine read opening-ATM-only expiries causally and reproduce the S1 probe source exactly?",
           "Put-call parity U=K+CE-PE replaces the missing one-second index so about 170 exposed expiries become usable.",
           ["EN564", "EN70", "EN75", "EN107"],
           "Parity replaces a missing clock series; it is not a predictive synthetic-forward feature.",
           "Archive 1s expiry options plus 1-minute index; D0 parity witness; availability-only census; C1 sealed.",
           ["opt-in parity engine mode and mixed snapshot", "CPF module with exact D0 witness", "availability census and sealed register"],
           "Any witness mismatch, suffix dependence or legacy parity change blocks all later families.",
           ENGINE + ["derivation-episodes.json", "derivation_diagnostics.py", "cohorts.py"]),
    family("EN575", "On rule-unseen NIFTY expiries, do counter-day probe returns still precede day-direction movement beyond same-date drift?",
           "A failed move against the established day direction is followed by resumption of the day direction.",
           ["EN565", "EN30", "EN15", "EN244", "EN13", "EN32", "EN45", "EN385", "round-8 ALIGN_DAY"],
           "A 1s parity probe-and-return conditioned on day side, against a same-date null, on dates where it was never computed.",
           "T1: 52 NIFTY 2024-2025 dates; one-minute native outcome strictly after the cue; at least 30 cue dates.",
           ["counter-day T with circular-shift placebo", "unconditional continuation share", "with-day excess", "trailing-move matched excess T_pb"],
           "T<=0 retires the premise; T_pb<=0 forbids a probe claim and keeps C1 sealed.", ["derivation_diagnostics.py"] + EN564),
    family("EN576", "Does buying the day-direction leg after a failed counter-day probe pay after one-lot costs, and is it specific to that event?",
           "The day leg is usually in the money; the failed counter probe times it.",
           ["EN565", "EN569", "EN541", "EN244", "EN32"],
           "Conditional relative of EN565 opposite on a new underlying and new dates; the 2x2 isolates event from leg type.",
           "T1 parity sessions with dated 25/50/75 lots; at least 10 funded dates and 30 campaigns.",
           ["S1 counter-day fade", "with-day fade", "counter-day follow", "with-day follow (same leg as S1)"],
           "S1 net<=0 at .25s or at most the same-leg with-day follow arm.", ENGINE + EN564),
    family("EN577", "Is S1 just owning the day-direction leg in the afternoon?",
           "Same-leg bucket-matched and trailing-move-matched money nulls plus a two-clock carry separate probe value from day momentum and an ordinary pullback.",
           ["EN23", "round-8 ALIGN_DAY", "EN576"],
           "Explicit necessity control on the same leg, wallet and exits; carry cannot enter the confirmation.",
           "T1; two sets of 100 seeded nulls priced at both delays.",
           ["100-draw time-bucket null", "100-draw trailing-move pullback null", "13:30 day-leg carry", "14:00 day-leg carry"],
           "Below the 80th bucket-null percentile S1 has no usable timing; below the 80th pullback-null percentile no probe money claim.", ENGINE),
    family("EN578", "Does waiting for the return confirmation pay compared with fading the counter-day probe at the breach?",
           "Earlier entry is cheaper but includes probes that never return.",
           ["EN565", "EN555", "EN536", "EN541"],
           "Same probe detector and day condition, new fade side; EN565 compared the continuation side.",
           "T1; opens only if S1 .25s gross is positive.",
           ["return fade (S1 reused)", "breach fade"],
           "Breach fade not better at both delays keeps the return confirmation.", EN564),
    family("EN579", "Does S1 survive a ten-second cadence, and does the one-percent ceiling select bad fills?",
           "Latency decay and ceiling-driven adverse selection decide deployability.",
           ["EN562", "EN557", "EN275", "EN503"],
           "Arrival and ceiling decomposition on a new source's identical probes.",
           "T1; opens with EN578's gate.",
           ["arrival .25/1/3/10 s", "ceiling 1% and 3%"],
           "S1 net<=0 at 10s records the speed required; only a ceiling may be adopted.", ENGINE),
    family("EN580", "After a failed counter-day probe, should the position exit if the probe resumes, or be held longer?",
           "A thesis stop at a new probe extreme limits a wrong thesis; 900s mainly falsifies letting it run.",
           ["EN571", "EN561", "EN541", "EN560", "EN22", "EN11"],
           "Probe-extreme invalidation tied to this source, tested on identical purchases first.",
           "T1 funded S1 purchases; opens with EN578's gate.",
           ["C-S 480s reused", "probe-resumption invalidation", "900s maximum hold"],
           "No adoption unless matched and whole-book rules in section 6 pass.", ENGINE),
    family("EN581", "Which underlying defines a real failed probe on dates that have both series?",
           "Cash-only or parity-only probes could be microstructure noise rather than a tradeable failure.",
           ["EN75", "EN107", "EN15"],
           "Event-origin classification of probes, not a predictive feature; exploratory and in-sample.",
           "D0 42 dates only; no orders; at least 3 dates and 10 cues per class.",
           ["parity probes confirmed by native", "parity-only", "native-only"],
           "Cannot filter S1 or rescue a failed transfer; underpowered classes are reported as such.",
           ["derivation_diagnostics.py"]),
    family("EN582", "Does frozen S1 behave the same way on SENSEX?",
           "Replication on a different index, exchange and expiry weekday with the identical rule.",
           ["EN446", "EN460", "EN565"],
           "Parity makes up to 63 exposed SENSEX expiries readable; the rule is frozen from NIFTY.",
           "SX 63 exposed dates; opens if EN575 T>0; money needs the support gate.",
           ["direction T and placebo", "S1 money with with-day follow and matched null"],
           "SENSEX T<=0 forbids SENSEX use; never pooled and never replaces EN583.", ENGINE),
    family("EN583", "Does one frozen successor pass direction, cost, concentration, necessity and support on sealed NIFTY expiries?",
           "A single untouched confirmation after predeclared T1 selection.",
           ["EN501", "EN516", "EN476"],
           "The only confirmatory test; one score, no variants.",
           "C1 52 sealed NIFTY 2024-2025 dates; opens only on the three T1 triggers.",
           ["S-final versus its own 100-draw matched null"],
           "Failing any of five criteria means not qualified; direction failure retires the premise.",
           ["PROPOSAL.md"]),
]
doc = here / args.document
packet = dict(document=args.document, document_sha256=sha256(doc.read_bytes()).hexdigest(), wallet_rupees=30000,
              session_loss_rupees=10000, risk_scope="shared_session", candidate_fixed_ticket_cap_rupees=None,
              qualified_profit=False, families=families)
(here / args.out).write_text(json.dumps(packet, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print(packet["document_sha256"], len(families))

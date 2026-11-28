"""Bind PROPOSAL-R2.md: start from the reviewed R1 packet and apply only the R2 family changes."""
from hashlib import sha256
from pathlib import Path
import json

here = Path(__file__).resolve().parent
packet = json.loads((here / "packet.json").read_text(encoding="utf-8"))
families = {f["id"]: f for f in packet["families"]}


def change(identity, **fields):
    families[identity].update(fields)


change("EN574",
       nearest_prior=["EN564", "EN70", "EN75", "EN107", "EN15"],
       data_support="Archive 1s expiry options plus 1-minute index; D0 parity witness; availability-only census; "
                    "C1 copy-only sealed with hashes; minute-stamp gates (D0 index; T1 option bars).",
       contrasts=["parity engine mode, mixed snapshot, per-token width, NBLP rule and decision-close trace",
                  "CPF module with exact D0 witness", "availability census, seal register and blocking stamp tests",
                  "D0 probe origin (exploratory, no orders; former R1 EN581)"],
       falsification="Any witness mismatch, suffix dependence, legacy parity change or failed stamp test blocks all later families.")
change("EN575",
       nearest_prior=families["EN575"]["nearest_prior"] + ["EN89", "EN249", "EN283"],
       contrasts=["counter-day T with circular-shift placebo", "unconditional continuation share", "with-day excess",
                  "trailing-move matched excess T_pb (quintile primary, decile secondary)",
                  "parity-versus-cash direction check on T1 after freeze"])
change("EN576",
       contrasts=families["EN576"]["contrasts"] + ["every arm under no-better-than-last-print stress"],
       falsification="At .25s base or NBLP: S1 net<=0 or at most the same-leg with-day follow arm; C1 stays sealed.")
change("EN577",
       nearest_prior=["EN23", "round-8 ALIGN_DAY", "EN576", "EN89", "EN249", "EN283"],
       contrasts=["100-draw every-second time-bucket necessity null (gap-neutral reported)", "100-draw trailing-move pullback null",
                  "13:30:06 and 14:00:06 day-leg carry with a 15:00 clock exit"],
       falsification="Time-bucket percentile below 80 (base or NBLP) keeps C1 sealed; below 80 on the "
                     "pullback null forbids a probe-specific money claim.")
families["EN581"] = dict(
    id="EN581",
    question="Does S1's money survive when entry waits for the first minute close at or after the return?",
    mechanism="Decouples the fill from the prints that formed the cue and aligns money with the direction estimand.",
    nearest_prior=["EN579", "EN555", "EN89"],
    difference="Replaces R1 probe origin (moved to EN574). Entry at the estimand reference minute plus 6 s "
               "(past the minute-boundary premium), not a fixed latency. Reviewer-proposed hypothesis.",
    data_support="T1; runs whenever EN576 is supported; all scenarios including NBLP.",
    contrasts=["S1 at the return (reused)", "aligned entry 6 s after the first minute close at or after the return"],
    falsification="Aligned .25s net<=0 with S1 positive labels any later pass entry-microstructure dependent; never adoptable.",
    evidence=["EVIDENCE.md", "derivation-results.json", "cohort-register.json", "../expiry_replay/bar_replay.py"])
change("EN582", contrasts=["direction T, T_pb and placebo",
                           "S1 money with with-day follow, every-second necessity null and NBLP"])
change("EN583",
       contrasts=["S-final versus its own 100-draw every-second time-bucket null, base and NBLP",
                  "reported only: pullback null, gap-neutral percentile, with-day follow, aligned entry"],
       falsification="S1 itself must pass on T1 before any adoption can matter; failing any of five criteria means not "
                     "qualified; direction failure retires the premise.")

doc = here / "PROPOSAL-R2.md"
packet.update(document="PROPOSAL-R2.md", document_sha256=sha256(doc.read_bytes()).hexdigest(),
              families=[families[f"EN{n}"] for n in range(574, 584)])
(here / "packet-r2.json").write_text(json.dumps(packet, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8", newline="\n")
print(packet["document_sha256"], len(packet["families"]))

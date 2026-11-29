"""Bind AMENDMENT-A1-R2.md: start from the reviewed A1 packet and apply only the R1 repairs."""
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
PLAN = "../2026-11-28-expiry-en574-plan/"
packet = json.loads((HERE / "packet.json").read_text(encoding="utf-8"))
families = {f["id"]: f for f in packet["families"]}


def replace_text(identity, field, old, new):
    value = families[identity][field]
    if value.count(old) != 1:
        raise SystemExit(f"{identity} {field}: expected one match of {old!r}")
    families[identity][field] = value.replace(old, new)


# R2 condition C5: EN577 pricing wording and the governing proposal for EN583.
replace_text("EN577", "data_support", "two sets of 100 seeded nulls priced at both delays",
             "two sets of 100 seeded nulls: (A) priced at .25s base, 3s base and .25s NBLP; "
             "(B) at .25s base and NBLP")
families["EN576"]["data_support"] += " The G6 seal safeguard lands before batch J."
families["EN582"].update(
    data_support="SX 63 exposed expiries (22 in 2025, 41 in 2026), no calendar day shared with D0, T1 or C1; "
                 "recent-regime sample. Stamp test (a) on pooled complete minutes of the 8 one-second-index dates "
                 "(at least 300; 510 counted), test (b) per year; at least 30 dates with a counter-day cue.",
    contrasts=families["EN582"]["contrasts"][:3]
    + ["S1 money stage, only after SENSEX_PASS and a supported, unfalsified EN576, with its own freeze"],
    falsification="SENSEX_PASS needs T>0, p<=.05, T without two largest>0 and T_pb>0 under both arithmetics; a scored "
                  "result without it, or an underpowered count, closes the S1 line for this round. A failed or "
                  "unavailable stamp test only blocks the score. T<=0 also forbids SENSEX use.")
families["EN583"]["data_support"] += (" IEEE is primary for money; trigger (ii) also needs S1 .25s T1 net>0 base and "
                                      "NBLP under exact paise. The approval request always states SX 2025 and 2026 "
                                      "separately.")

added = ["CLAUDE_REVIEW_R1.md", "ISSUES_A1.md", "gate-power-r2.json"]
for row in families.values():
    row["evidence"] = [e for e in dict.fromkeys(added + row["evidence"]) if e != PLAN + "PROPOSAL.md"]

doc = HERE / "AMENDMENT-A1-R2.md"
packet.update(document=doc.name, document_sha256=sha256(doc.read_bytes()).hexdigest(),
              families=[families[f"EN{n}"] for n in range(576, 584)])
(HERE / "packet-a1r2.json").write_text(json.dumps(packet, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf-8", newline="\n")
print(packet["document_sha256"], len(packet["families"]))

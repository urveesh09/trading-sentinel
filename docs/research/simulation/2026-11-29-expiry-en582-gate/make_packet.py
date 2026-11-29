"""Bind AMENDMENT-A1.md: start from the reviewed R2 packet and restate the gated families."""
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
PLAN = HERE.parent / "2026-11-28-expiry-en574-plan"
base = json.loads((PLAN / "packet-r2.json").read_text(encoding="utf-8"))
families = {f["id"]: f for f in base["families"]}
RESULTS = "../2026-11-28-expiry-en574/"
EVIDENCE = [RESULTS + "TRANSFER.md", RESULTS + "VALIDATION.md", RESULTS + "BRIDGE.md", "gate-power.json",
            "../2026-11-28-expiry-en574-plan/PROPOSAL-R2.md", "../2026-11-28-expiry-en574-plan/REVIEW_RESOLUTION.md"]
GATE = "Opens only after SENSEX_PASS (A1 G2). "
CLOSED = " Without SENSEX_PASS it is NOT_OPENED, which is not a losing result."
STOP = " Also NOT_OPENED if EN576 is falsified or underpowered (G7)."


def change(identity, **fields):
    families[identity].update(fields)


for number in (576, 577, 578, 579, 580, 581):
    key = f"EN{number}"
    row = families[key]
    change(key, data_support=GATE + row["data_support"],
           falsification=row["falsification"] + CLOSED + ("" if number == 576 else STOP))

change("EN582",
       question="Does the frozen S1 direction sign hold on SENSEX strongly enough to justify pricing any trade?",
       mechanism="Rule-unseen direction replication on new calendar days, run before any order, as the gate on all pricing.",
       difference="Moved ahead of pricing. Direction stage first and alone; its frozen four-part result gates every later stage.",
       data_support="SX 63 exposed expiries (22 in 2025, 41 in 2026), no calendar day shared with D0, T1 or C1; "
                    "SENSEX stamp tests; at least 30 dates with a counter-day cue.",
       contrasts=["counter-day T with circular-shift placebo, under IEEE and exact paise",
                  "trailing-move matched T_pb", "2025 and 2026 separately (reported only)",
                  "S1 money stage, deferred until after SENSEX_PASS and the EN576 rules"],
       falsification="SENSEX_PASS needs T>0, p<=.05, T without two largest>0 and T_pb>0 under both arithmetics; "
                     "otherwise the S1 line closes for this round. T<=0 also forbids SENSEX use.")
change("EN583",
       data_support=GATE + "C1 52 sealed NIFTY 2024-2025 dates; all R2 triggers, plus T1 net without two best dates>0 "
                    "(base and NBLP) in triggers (ii) and (iii), the owner's explicit approval and the G6 safeguard.",
       falsification=families["EN583"]["falsification"] + CLOSED + STOP)

for key, row in families.items():
    row["evidence"] = list(dict.fromkeys(EVIDENCE + ["../2026-11-28-expiry-en574-plan/" + item
                                                     for item in row["evidence"] if "/" not in item]))

doc = HERE / "AMENDMENT-A1.md"
packet = dict(base, document=doc.name, document_sha256=sha256(doc.read_bytes()).hexdigest(),
              families=[families[f"EN{n}"] for n in range(576, 584)])
(HERE / "packet.json").write_text(json.dumps(packet, indent=2, ensure_ascii=False) + "\n",
                                  encoding="utf-8", newline="\n")
print(packet["document_sha256"], len(packet["families"]))

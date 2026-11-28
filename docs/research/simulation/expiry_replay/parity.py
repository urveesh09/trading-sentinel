"""Explicit, read-only regression on frozen EN527 and EN541. No new scores."""
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path
import json
import sys

from .audit import audit, check_equal_orders
from .engine import Cue, Intent, Settings, confirmed_boundary, replay_cues
from .evidence import Calendar, File, Session, Tape, Tariff

SIM = Path(__file__).resolve().parents[1]
FIELDS = ("opening", "cash", "realized_net", "open_lots", "risk_peak", "gross_premium_flow",
          "total_fees", "final_risk", "retained_cash", "sweep", "closed_campaigns",
          "drawdown", "observed_marks", "unknown_marks")
SCENARIOS = {"ordinary": 0.25, "adverse": 3}
PROFILES = ("one", "full")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def context():
    # Archive-only bridge. The engine and the normal CLI never import dated studies.
    prior = SIM / "2026-11-28-expiry-en553"
    sys.path.insert(0, str(prior))
    import study49

    from quotes46 import PACKET, ROOT_META, receipt

    settings = study49.OPTIONS | dict(inputs=receipt(), tariff={k: asdict(v) for k, v in study49.fees().items()})
    study49.guard("entry", settings)
    study49.guard("exit", settings)
    from deliver49 import check_files
    check_files()
    original = study49.Tape()
    digest = settings["inputs"]

    fee = study49.fees()["base"]
    session = Session(
        "2026-11-17", "NIFTY", "NIFTY 50", original.future, 65, 5, 50, 4,
        Calendar(), Tariff(fee.fixed, fee.buy_rate, fee.sell_rate, 65, "ARCHIVED_NIFTY_PROXY"),
        File(PACKET, digest["packet"]),
        File(ROOT_META / "instruments.jsonl", digest["instruments"]),
        File(ROOT_META / "manifest.json", digest["exported_manifest"]),
    )
    return prior, study49, original, session


def cues(theses):
    for thesis in theses:
        c = thesis.cue
        yield Cue(c.clock, c.packet, Intent(c.token, c.limit, c.reason, c.anchor,
                                            thesis.boundary, thesis.side))


def run():
    prior, study, original, session = context()
    retest = read(prior / "EN527-Q.json")
    boundary = read(prior / "EN541-Q.json")
    books = orders = 0
    for fee_label, fee in study.fees().items():
        tape = Tape(replace(session, tariff=replace(session.tariff, fixed=fee.fixed)))
        for source, arm, confirm in (("EN527", "retest", False), ("EN524", "reentry", True),
                                     ("EN527", "retest", True)):
            entries = list(cues(study.sources(source, original, fee, Counter())[arm]))
            for profile in PROFILES:
                for key, delay in SCENARIOS.items():
                    postfix = f"{profile}|{key}|{fee_label}"
                    old = (boundary[f"{source}|{postfix}"]["full"]["boundary_confirm"] if confirm
                           else retest[f"{arm}|{postfix}"])
                    settings = Settings(delay, profile, exit_same_receipt_batch=confirm)
                    kwargs = dict(exit_tokens=(tape.spot,), exit_policy=confirmed_boundary) if confirm else {}
                    result = replay_cues(tape, entries, settings, **kwargs)
                    audit(tape, settings, result)
                    result = json.loads(json.dumps(result))
                    tag = (source, arm, confirm, postfix)
                    try:
                        check_equal_orders(result["orders"], old["orders"])
                        for field in FIELDS:
                            if result[field] != old[field]:
                                raise ValueError(f"{field}: {result[field]} versus {old[field]}")
                        decisions = lambda row: [(x["decision"], x["result"],
                                                  x.get("exit", {}).get("decided"),
                                                  x.get("exit", {}).get("reason")) for x in row["trace"]]
                        if decisions(result) != decisions(old):
                            raise ValueError("Decision traces differ")
                    except ValueError as exc:
                        raise ValueError(f"{tag}: {exc}") from exc
                    books += 1
                    orders += len(result["orders"])
    return books, orders


if __name__ == "__main__":
    books, orders = run()
    print(f"Archive parity: {books} books, {orders} orders and all compared ledgers match")

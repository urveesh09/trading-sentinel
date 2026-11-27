"""Physical-volume and explicit fee-proxy sensitivities on matched minute data."""
from collections import Counter
from copy import copy
from itertools import product
from pathlib import Path
import sys

from common44 import ARMS, HERE, OLD, SOURCES, ancestors, freeze, guard, read, sha, write

ancestors()
import numpy as np
from economics43 import BASE_SPEC, FLOORS, isolated_tape, source_map, spec_for, wallet, verified_pdfs
from evidence43 import P, archived
from common43 import A, books

SETUP = dict(volume=["RAW_UNITS", "RAW_LOTS", "VERIFIED_ONLY"], lot="dated expiry cohort",
             rates="published exchange/statutory component proxy base; legacy other components",
             extra_rupees_per_order=5, uncertain_volume="unavailable in VERIFIED_ONLY",
             panel="common dated-tariff dates; separate continuous wallet for each arm and floor",
             cap_rupees=2500, fixed_control="order/clock/lot-count/price fixed; volume capacity only a diagnostic",
             fixed_capacity="20% of prior three-bar median, matched order units, no synthetic fill claim")


def physical(t, lot, basis):
    view = isolated_tape(t)
    if basis == "RAW_LOTS":
        view.q = t.q.copy()
        view.q[:, :, 4] *= lot
    elif basis != "RAW_UNITS":
        raise ValueError(basis)
    return view


def input_binding(tapes):
    digest = {}
    for tape in tapes:
        digest[tape.day] = A.run37.tape_receipt(tape)["sha256"]
    return digest


def fill_map(result):
    fill = {p["pid"]: p["j"] for group in result["groups"] for p in group["positions"]}
    return [(fill[o["pid"]], o) for o in result["bank"]["events"]]


def fixed_capacity(t, old, spec):
    counts = Counter()
    for j, order in fill_map(old):
        k = order["i"]
        raw = t.q[max(0, k - 3):k, j, 4]
        finite = raw[np.isfinite(raw) & (raw >= 0)]
        cap = float(np.median(finite)) * .20 if len(finite) else 0
        expected = spec.lot * order["lots"]
        counts["orders"] += 1
        counts["units_supported"] += cap >= expected
        counts["lots_supported"] += cap * spec.lot >= expected
    return dict(counts)


def activation(index, sources, panes):
    out = {}
    for source, (config, settings) in sources.items():
        for basis in ("RAW_UNITS", "RAW_LOTS"):
            pairs = [(physical(t, sp.lot, basis), sp) for t, sp in panes]
            maps = [source_map(t, config, settings, sp) for t, sp in pairs]
            out[f"{source}|{basis}"] = dict(
                dates=len(panes), source_dates=sum(bool(p) for p in maps),
                source_intents=sum(map(len, maps)),
                reference_cap_argument_ignored_by_sources34=True)
    write(HERE / f"economic-counts-{index}.json", out)
    return out


def series(index):
    return [(t, sp) for t in books()[index] if (sp := spec_for(t, "DATED", "DATED_PROXY")) is not None]


def config_rows():
    return {source: (P.REG[f"REF34:{source}"], P.F.settings(P.REG[f"REF34:{source}"]))
            for source in SOURCES}


def prepare():
    inputs = {}
    sources = config_rows()
    for index in ("NIFTY", "SENSEX"):
        panes = series(index)
        inputs[index] = input_binding([t for t, _ in panes])
        activation(index, sources, panes)
    files = [Path(__file__), OLD / "economics43.py", OLD / "evidence43.py", OLD / "sources43.json",
             OLD / "economics-coverage43.json", P.HERE / "sources34.py", P.HERE / "engine34.py",
             P.HERE / "ledger-index34.json", *(HERE / f"economic-counts-{index}.json" for index in inputs)]
    freeze("economics", files, SETUP | dict(tapes=inputs, effective={s: P.F.signature(row[1]) for s, row in sources.items()},
                                            public_source_documents=verified_pdfs()))


def matched(first, second):
    def orders(rows):
        out = {}
        for day in rows:
            occurrences = Counter()
            for order in day["orders"]:
                key = (day["day"], order["side"], order["decision_i"], order["i"], order["contract"], order["units"], order["price"])
                occurrences[key] += 1
                out[key, occurrences[key]] = (order["premium"] if order["side"] == "SELL" else -order["premium"]) - order["fees"]
        return out
    a, b = orders(first), orders(second)
    common = a.keys() & b.keys()
    delta = sum(b[key] - a[key] for key in common)
    left = sum(a[key] for key in a.keys()-common)
    right = sum(b[key] for key in b.keys()-common)
    assert sum(b.values()) - sum(a.values()) == delta + right - left
    return dict(common=len(common), common_cash_delta=delta, first_only=len(a)-len(common),
                second_only=len(b)-len(common), first_only_cash=left, second_only_cash=right)


def score(index, source):
    spec = guard("economics")
    panes = series(index)
    if input_binding([t for t, _ in panes]) != spec["tapes"][index]:
        raise ValueError("Minute input changed")
    configs = config_rows()
    config, settings = configs[source]
    assert P.F.signature(settings) == spec["effective"][source]
    verified_pdfs()
    old, ref = archived(source, index)
    report = dict(reference=ref, coverage=len(panes), lanes={}, fixed_volume={}, matched={},
                  volume_attestation=None, broker_tariff_attestation=None,
                  verified_only=dict(status="UNAVAILABLE_VOLUME_PROOF", valued_dates=0))
    for arm in ARMS:
        day_lookup = {z["day"]: z["result"] for z in old["wallet"][arm]["days"]}
        totals = Counter()
        for t, sp in panes:
            totals.update(fixed_capacity(t, day_lookup[t.day], sp))
        report["fixed_volume"][arm] = dict(totals)
    for basis in ("RAW_UNITS", "RAW_LOTS"):
        for fee_stress in (False, True):
            day_book = []
            for old_tape, base_spec in panes:
                t = physical(old_tape, base_spec.lot, basis)
                sp = copy(base_spec)
                if fee_stress:
                    object.__setattr__(sp, 'order', base_spec.order + SETUP['extra_rupees_per_order'])
                day_book.append((t, sp, source_map(t, config, settings, sp)))
            label = f"{basis}|{'STRESS' if fee_stress else 'BASE'}"
            report["lanes"][label] = {arm: {floor_id: wallet(day_book, config, settings, arm, floor)
                                              for floor_id, floor in FLOORS.items()} for arm in ARMS}
    a = report["lanes"]["RAW_UNITS|BASE"]
    controls = read(OLD / f"economics-{index}-{source}.json")["lanes"]["COMMON_TARIFF_DATES|DATED|DATED_PROXY"]
    for arm, floor in product(ARMS, FLOORS):
        for field in ("net", "orders", "campaigns", "ending_liquid"):
            if a[arm][floor]["summary"][field] != controls[arm]["wallets"][floor][field]:
                raise ValueError(f"RAW_UNITS did not reproduce the previous common-date control: {index} {source} {arm} {floor} {field}")
    for lane, values in report["lanes"].items():
        report["matched"][lane] = {arm: {floor: matched(a[arm][floor]["rows"], values[arm][floor]["rows"])
                                      for floor in FLOORS} for arm in ARMS}
    write(HERE / "_local" / f"economic-orders-{index}-{source}.json", report)
    report["raw_sha256"] = sha(HERE / "_local" / f"economic-orders-{index}-{source}.json")
    report["lanes"] = {lane: {arm: {floor: result["summary"] for floor, result in floors.items()}
                             for arm, floors in arms.items()} for lane, arms in report["lanes"].items()}
    write(HERE / f"economic-{index}-{source}.json", report)
    print(index, source, {lane: [arms[arm]["PRIMARY"]["net"] for arm in ARMS]
                          for lane, arms in report["lanes"].items()}, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        prepare()
    else:
        score(*sys.argv[2:])

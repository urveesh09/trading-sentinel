"""Freeze, parity, count-only, harness, ledger and score commands for EN554-EN563.

Usage: python -B -W error::RuntimeWarning study554.py <command> [family]
Commands: freeze-foundation, parity, count EN555|EN556|EN557,
witness EN558|EN559|EN560|EN561, harness, ledger, register,
freeze-family <REF|EN55x>, score <REF|EN55x>, verify <REF|EN55x>, compare
"""
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path
from statistics import median
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.with_name("2026-11-28-expiry-en516")
PARENT = HERE.with_name("2026-11-28-expiry-en553")
PLAN = HERE.with_name("2026-11-28-expiry-en554-plan")
for folder in (PRIOR, PARENT):
    if str(folder) not in sys.path:
        sys.path.append(str(folder))
sys.path.insert(0, str(HERE))

import numpy  # noqa: E402

from adapter554 import (HERE as _H, ROOT, ROUND45, Tape, ceiling, fee_arms, git, nov17, read,  # noqa: E402
                        receipt, sha, usable, write)
import book554 as B  # noqa: E402
import source554 as S  # noqa: E402

assert _H == HERE

DELAYS = {"ordinary": .25, "adverse": 3.0}
PROFILES = ("one", "full")
TREATMENTS = ("base", "pure5", "adaptive5")
ARMS558 = ("EN558-ATM", "EN558-ITM1")
PHASES = {"1s": (1, (0.0, 0.5)), "10s": (10, tuple(range(10)))}
PLAN_FILES = ("PROPOSAL-R2.md", "REVIEW_RESOLUTION.md", "CLAUDE_REVIEW_R2.md", "packet-r2.json")
OWN = ("PLAN.md", "RULES.md", "adapter554.py", "source554.py", "book554.py", "study554.py",
       "money554.py", "compare554.py", "witness554.py", "audit554.py", "harness554.py", "test554.py",
       "stage_docs554.py", ".gitattributes")
ANCESTORS = [PARENT / n for n in
             ("sources49.py", "book49.py", "study49.py", "audit49.py", "witness49.py", "compare49.py",
              "test49.py", "RULES.md", "preflight.json", "entry-freeze.json", "exit-freeze.json",
              "delivery49.json", "witness.json", "EN527-Q.json", "EN541-Q.json", "EN536-Q.json")] + [
    PRIOR / n for n in ("common46.py", "quotes46.py", "dispatch46.py", "reactive46.py", "distinct46.py",
                        "tests46.py", "delivery46.json")] + [
    ROUND45 / "feasibility45.json", ROUND45 / "same-ceiling45.json",
    HERE.with_name("2026-11-27-expiry-en476") / "received43.json",
    HERE.with_name("2026-11-24-expiry-en246-review") / "archive24.json",
    HERE.with_name("2026-11-26-expiry-en421") / "capital39.py",
    HERE.with_name("2026-11-26-expiry-en421") / "test_capital39.py",
    HERE.with_name("2026-11-27-expiry-en486") / "economic44.py"]
FOUNDATION = HERE / "foundation-freeze.json"


def rel(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def blobs(paths):
    """Working-tree blob ids, batched."""
    names = [rel(p) for p in paths]
    out = subprocess.run(["git", "hash-object", "--stdin-paths"], cwd=ROOT, check=True,
                         input="\n".join(names).encode(), capture_output=True).stdout.decode().split()
    return dict(zip(names, out, strict=True))


def head_blobs():
    listing = git("ls-tree", "-r", "--full-tree", "HEAD").decode().splitlines()
    return {line.split("\t", 1)[1]: line.split()[2] for line in listing}


def loaded_repo_modules():
    found = []
    for module in list(sys.modules.values()):
        name = getattr(module, "__file__", None)
        if not name:
            continue
        path = Path(name).resolve()
        if ROOT in path.parents and "site-packages" not in path.parts and "winvenv" not in path.parts:
            found.append(path)
    return sorted(set(found))


def environment():
    return dict(python=sys.version, numpy=numpy.__version__,
                numpy_path=rel(numpy.__file__) if ROOT in Path(numpy.__file__).resolve().parents
                else Path(numpy.__file__).as_posix())


def settings(spec):
    arms = fee_arms(spec)
    return dict(
        spec=spec.public(), inputs=receipt(spec), fees={k: asdict(v) for k, v in arms.items()},
        delays=DELAYS, profiles=list(PROFILES), treatments=list(TREATMENTS),
        opening_paise=B.OPENING, session_allowance_paise=B.ALLOWANCE, max_intents=B.MAX_INTENTS,
        ttl_seconds=2, cooldown_seconds=60, hold_seconds=B.HOLD, entry_window=S.WINDOW,
        position="one; FIFO confirmed principal; profits quarantined; 50 percent sweep when flat",
        ticket_cap=None, lot_clamp=None, pure_stress_paise=500,
        clarifications=["C1 secondary roster", "C2 retest_opposite", "C3 dated ATM",
                        "C4 latch lifecycle", "C5 excursion scope"],
        proposal_sha256=sha(PLAN / "PROPOSAL-R2.md"), rules_sha256=sha(HERE / "RULES.md"))


def context():
    spec = nov17()
    tape = Tape(spec)
    arms = fee_arms(spec)
    return spec, tape, arms


def sources_by_fee(tape, arms):
    return {name: S.generate(tape, fee) for name, fee in arms.items()}


# --- Freeze and guard ----------------------------------------------------------

def freeze(path, files, payload):
    note = dict(files=blobs(files), **payload, environment=environment())
    write(path, note)
    return note


def guard(path, current_settings=None):
    note = read(path)
    names = dict(note["files"])
    names |= blobs([path])
    head = head_blobs()
    working = blobs([ROOT / n for n in names])
    for name, expected in names.items():
        if working[name] != expected or head.get(name) != expected:
            raise ValueError(f"Changed or uncommitted frozen input: {name}")
    if note["environment"] != environment():
        raise ValueError("Interpreter or numpy identity differs from the freeze")
    if current_settings is not None and note["settings"] != json.loads(json.dumps(current_settings)):
        raise ValueError("Effective settings or inputs differ from the freeze")
    return note


def check_modules(*notes):
    frozen = set()
    for note in notes:
        frozen |= set(note["files"])
    extra = [rel(p) for p in loaded_repo_modules() if rel(p) not in frozen]
    if extra:
        raise ValueError(f"Imported repository modules missing from the freeze: {extra}")


def freeze_foundation():
    spec, tape, arms = context()
    S.generate(tape, arms["base"])
    import audit554, witness554, harness554, test554  # noqa: F401  bind their import chains
    import audit49, witness49, compare49  # noqa: F401
    files = [HERE / n for n in OWN] + [PLAN / n for n in PLAN_FILES] + ANCESTORS + loaded_repo_modules()
    files = sorted({Path(p).resolve() for p in files})
    note = freeze(FOUNDATION, files, dict(stage="foundation", base_head="4e3552be",
                                          settings=settings(spec), catalogue=tape.units))
    print("foundation files", len(note["files"]))


def guarded_context():
    spec, tape, arms = context()
    note = guard(FOUNDATION, settings(spec))
    return spec, tape, arms, note


# --- Parity -------------------------------------------------------------------

def rendered(data):
    return (json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def rebuild_en527(tape, arms):
    out = {}
    for stress, fee in arms.items():
        src = S.generate(tape, fee)
        for arm, seq in src.arms.items():
            if not seq:
                continue
            control = S.opposites(seq)
            lanes = [(arm, seq)] + ([(arm + "_opposite", control)] if control else [])
            for name, stream in lanes:
                for profile in PROFILES:
                    for scenario, delay in DELAYS.items():
                        out[f"{name}|{profile}|{scenario}|{stress}"] = B.replay(
                            tape, stream, fee, delay, profile)[0]
    return out


def preflight_counts(tape, src, fee):
    out = {}
    for arm, seq in src.arms.items():
        rows = []
        for t in seq:
            c = t.cue
            q = tape.at(c.token, c.clock)
            n = B.size(q, c.limit, fee, S.ROOM, "full")
            k = sum(1 for r in tape.events(c.token, c.clock + .25, c.clock + 2.25 + 1e-9)
                    if sum(x for p, x in r.ask if p <= c.limit) >= fee.lot)
            rows.append([t.episode, c.token, c.clock, c.anchor, c.limit, n, k, t.opposite is not None])
        out[arm] = dict(events=len(seq), distinct_tokens=len({t.cue.token for t in seq}),
                        possible_one_lot_arrival=sum(r[-2] > 0 for r in rows), witnesses=rows)
    return dict(stats=dict(src.stats), arms=out)


def en541_parity(tape, arms):
    """The ported confirmed-boundary exit must reproduce the archived EN527 EN541 books."""
    archive = read(PARENT / "EN541-Q.json")
    checked = Counter()
    for stress, fee in arms.items():
        src = S.generate(tape, fee)
        for profile in PROFILES:
            for scenario, delay in DELAYS.items():
                node = archive[f"EN527|{profile}|{scenario}|{stress}"]
                _, held = B.replay(tape, src.arms["retest"], fee, delay, profile)
                assert [[h["thesis"].episode, h["fill"][0].packet, h["lots"]] for h in held] == node["funded"]
                for mode in ("c0", "boundary_confirm"):
                    decisions = [B.decide(tape, h, fee, mode) for h in held]
                    assert json.loads(json.dumps(decisions)) == node["decisions"][mode]
                    checked["decision_rows"] += len(decisions)
                    pairs = [B.paired(tape, h, fee, delay, mode) for h in held]
                    assert json.loads(json.dumps(pairs)) == node["paired"][mode]
                    checked["paired_books"] += len(pairs)
                    full, _ = B.replay(tape, src.arms["retest"], fee, delay, profile, policy=mode)
                    assert json.loads(json.dumps(full)) == node["full"][mode]
                    checked["full_books"] += 1
    return dict(checked)


def run_check(folder, args):
    command = [sys.executable, "-B", "-W", "error::RuntimeWarning", *args]
    done = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=900)
    tail = (done.stdout + done.stderr).strip().splitlines()[-4:]
    tail = [line for line in tail if not line.startswith("Ran ")] + [
        line.split(" in ")[0] for line in tail if line.startswith("Ran ")]
    return dict(args=args, folder=rel(folder), exit_code=done.returncode, tail=tail)


def parity():
    spec, tape, arms, note = guarded_context()
    rows = rebuild_en527(tape, arms)
    mine = rendered(rows)
    archived = git("show", "HEAD:" + rel(PARENT / "EN527-Q.json"))
    from audit49 import audit as ancestor_audit
    from quotes46 import Tape as AncestorTape
    old = AncestorTape()
    orders = sum(ancestor_audit(old, row, arms[key.split("|")[-1]]) for key, row in rows.items())
    import audit554
    mine_orders = audit554.verify_rows(spec, rows, arms)
    archive = read(PARENT / "preflight.json")["EN527"]
    counts = preflight_counts(tape, S.generate(tape, arms["base"]), arms["base"])
    src = sources_by_fee(tape, arms)
    import witness554
    states = {name: S.serialized(value) for name, value in src.items()}
    witnesses = {name: witness554.sources(states[name], arms[name]) for name in src}
    entries = witness554.archived_retest_parity(rows, src)
    checks = [run_check(PARENT, ["-m", "unittest", "test49"]), run_check(PRIOR, ["tests46.py"]),
              run_check(PARENT, ["deliver49.py", "verify"]), run_check(PARENT, ["witness49.py"])]
    out = dict(
        stage="parity", rows=len(rows),
        retest_and_break_rows=sum(k.split("|")[0] in ("break", "retest") for k in rows),
        en527_bytes_identical=mine == archived,
        en527_sha256=__import__("hashlib").sha256(mine).hexdigest(),
        archived_sha256=__import__("hashlib").sha256(archived).hexdigest(),
        preflight_identical=json.loads(json.dumps(counts)) == archive,
        en541_exit_port=en541_parity(tape, arms),
        ancestor_audit_orders=orders, own_audit_orders=mine_orders,
        source_witness=witnesses, archived_cue_buy_parity=entries,
        ancestor_checks=checks)
    out["PASS"] = bool(out["en527_bytes_identical"] and out["preflight_identical"]
                       and all(c["exit_code"] == 0 for c in checks))
    check_modules(note)
    write(HERE / "source-states.json", states)
    write(HERE / "parity.json", out)
    print({k: out[k] for k in ("PASS", "rows", "en527_bytes_identical", "preflight_identical",
                               "en541_exit_port", "ancestor_audit_orders", "own_audit_orders")})
    for c in checks:
        print(c["args"], c["exit_code"], c["tail"])


def require_parity():
    guard_files = [HERE / "parity.json", HERE / "source-states.json"]
    head = head_blobs()
    for name, blob in blobs(guard_files).items():
        if head.get(name) != blob:
            raise ValueError("Parity receipt must be committed before a later stage")
    if not read(HERE / "parity.json")["PASS"]:
        raise ValueError("Parity failed: no later stage opens")


# --- Shared count helpers --------------------------------------------------------

def support(tape, theses, fee):
    """One-lot supported arrival per cue per delay, with fresh depth (count only)."""
    out = []
    for t in theses:
        row = dict(episode=t.episode, token=t.cue.token, clock=t.cue.clock, packet=t.cue.packet,
                   limit=t.cue.limit)
        q = tape.at(t.cue.token, t.cue.clock)
        row["decision_ask"] = q.ask[0][0]
        row["ask_within_limit"] = q.ask[0][0] <= t.cue.limit
        row["one_lot_affordable"] = B.size(q, t.cue.limit, fee, B.ALLOWANCE, "one") > 0
        row["full_lots_at_empty_book"] = (B.size(q, t.cue.limit, fee, B.ALLOWANCE, "full")
                                          if row["ask_within_limit"] else 0)
        for scenario, delay in DELAYS.items():
            got = B.first_fill(tape, t.cue, t.cue.clock, delay, fee.lot, t.cue.limit, B.Depth())
            row[scenario] = bool(got) and row["ask_within_limit"] and row["one_lot_affordable"]
        out.append(row)
    return out


def fingerprint(theses):
    return [(t.episode, round(t.cue.clock, 9), t.cue.token, t.cue.packet, t.cue.limit) for t in theses]


def entry_disposition(name, theses, supports, others):
    """ALIAS_REUSE, INACTIVE or ACTIVE from count-only evidence."""
    for other, value in others.items():
        if fingerprint(theses["base"]) == fingerprint(value["base"]) and (
                fingerprint(theses["extra_fee"]) == fingerprint(value["extra_fee"])):
            return f"ALIAS_REUSE:{other}"
    if not any(row[s] for row in supports["base"] for s in DELAYS):
        return "INACTIVE"
    return "ACTIVE"


def clock_text(seconds):
    if seconds is None:
        return None
    whole = int(seconds)
    return f"{whole // 3600:02}:{whole % 3600 // 60:02}:{seconds % 60:06.3f}"


# --- EN555 ----------------------------------------------------------------------

def count555(tape, arms, src):
    theses = {"A": {}, "break": {}, "EN555-B": {}, "EN555-C": {}}
    stats = {}
    for name, value in src.items():
        theses["A"][name] = value.arms["retest"]
        theses["break"][name] = value.arms["break"]
        b, sb = S.reclaim_arm(tape, value)
        c, sc = S.band_arm(tape, value)
        theses["EN555-B"][name], theses["EN555-C"][name] = b, c
        stats[name] = dict(B=dict(sb), C=dict(sc))
    supports = {arm: {n: support(tape, seq, arms[n]) for n, seq in value.items()}
                for arm, value in theses.items()}
    base = src["base"]
    rows = []
    cue_at = {arm: {t.episode: t for t in theses[arm]["base"]} for arm in theses}
    for ep in base.episodes.values():
        reclaim = S.reclaim_state(tape, ep)
        band, above, first_band = S.band_state(tape, ep)
        touches = [y for y in tape.events(tape.spot, ep.break_clock + 1e-9, ep.window_end)
                   if y.exch > ep.break_exch and y.trade != ep.break_price
                   and 0 <= ep.side * (y.trade - ep.range_edge) <= ep.K]
        row = dict(episode=ep.episode, side=ep.side, break_clock=ep.break_clock,
                   break_time=clock_text(ep.break_clock), K=ep.K,
                   realized_displacement=ep.realized_displacement,
                   returned=ep.return_clock is not None,
                   return_lag=None if ep.return_clock is None else ep.return_clock - ep.break_clock,
                   shallow_touch_states=len(touches),
                   reclaim_clock=None if reclaim is None else reclaim.recv,
                   a_to_b_lag=None if reclaim is None else reclaim.recv - ep.return_clock,
                   band_clock=None if band is None else band.recv,
                   band_lag_from_break=None if band is None else band.recv - ep.break_clock,
                   band_above_witness_clock=None if above is None else above.recv,
                   first_in_band_lacked_witness=bool(first_band is not None and band is not None
                                                     and first_band.packet != band.packet)
                   or bool(first_band is not None and band is None),
                   cues={arm: ep.episode in cue_at[arm] for arm in theses})
        if row["a_to_b_lag"] is not None:
            row["b_decides_after_a_arrival"] = {s: row["a_to_b_lag"] > d for s, d in DELAYS.items()}
        rows.append(row)
    summary = dict(
        breaks=len(base.crosses), episodes=len(rows),
        returns=sum(r["returned"] for r in rows),
        retest_cues=len(theses["A"]["base"]),
        shallow_touch_episodes=sum(r["shallow_touch_states"] > 0 for r in rows),
        reclaim_states=sum(r["reclaim_clock"] is not None for r in rows),
        reclaim_cues=len(theses["EN555-B"]["base"]),
        returns_without_reclaim_lost_window=sum(r["returned"] and r["reclaim_clock"] is None for r in rows),
        runaways_without_return=sum(not r["returned"] for r in rows),
        band_cues=len(theses["EN555-C"]["base"]),
        band_before_return=sum(r["band_clock"] is not None and r["returned"]
                               and r["band_clock"] < base.episodes[r["episode"]].return_clock for r in rows),
        band_same_receipt_as_return=sum(r["band_clock"] is not None and r["returned"]
                                        and r["band_clock"] == base.episodes[r["episode"]].return_clock
                                        for r in rows),
        band_without_any_return=sum(r["band_clock"] is not None and not r["returned"] for r in rows),
        first_in_band_lacked_witness=sum(r["first_in_band_lacked_witness"] for r in rows),
        a_to_b_lag_seconds=sorted(r["a_to_b_lag"] for r in rows if r["a_to_b_lag"] is not None),
        b_after_a_arrival={s: sum(bool(r.get("b_decides_after_a_arrival", {}).get(s)) for r in rows)
                           for s in DELAYS},
        supported_arrivals={arm: {s: sum(x[s] for x in value["base"]) for s in DELAYS}
                            for arm, value in supports.items()},
        generator_stats=stats["base"])
    dispositions = {}
    for arm in ("EN555-B", "EN555-C"):
        others = {k: theses[k] for k in theses if k != arm and (k in ("A", "break") or k < arm)}
        dispositions[arm] = entry_disposition(arm, theses[arm], supports[arm], others)
    return dict(summary=summary, episodes=rows, supports=supports, dispositions=dispositions,
                fingerprints={arm: {n: fingerprint(v) for n, v in value.items()}
                              for arm, value in theses.items()})


# --- EN556 ----------------------------------------------------------------------

def archived(arm, profile, scenario, stress="base"):
    return read(PARENT / "EN527-Q.json")[f"{arm}|{profile}|{scenario}|{stress}"]


def count556(tape, arms, src):
    base = src["base"]
    labels, anchors = S.excursion_labels(tape, base.crosses)
    restarts = []
    total = sum(1 for _ in tape.events(tape.spot, tape.spec.calendar.entry_open,
                                       tape.spec.calendar.entry_end))
    for split in (1, total // 4, total // 2, 3 * total // 4, total - 1):
        again, _ = S.excursion_labels(tape, base.crosses, split=split)
        restarts.append(dict(split_receipt=split, identical=again == labels))
    by_episode = S.episode_excursions(base, labels)
    books = {}
    for profile in PROFILES:
        for scenario in DELAYS:
            for stress in ("base", "extra_fee"):
                row = archived("retest", profile, scenario, stress)
                seen, campaigns = {}, []
                for intent in row["trace"]:
                    ident = by_episode[intent["episode"]]
                    funded = intent["result"] == "FUNDED"
                    campaigns.append(dict(key=intent["key"], episode=intent["episode"], excursion=ident,
                                          funded=funded, decision=intent["decision"],
                                          time=clock_text(intent["decision"]),
                                          merges_into_earlier_intent=seen.get(ident)))
                    seen.setdefault(ident, intent["key"])
                removed = [c for c in campaigns if c["funded"] and c["merges_into_earlier_intent"]]
                shared = Counter(c["excursion"] for c in campaigns)
                books[f"{profile}|{scenario}|{stress}"] = dict(
                    admitted=len(campaigns), funded=sum(c["funded"] for c in campaigns),
                    distinct_excursions=len(shared),
                    funded_distinct_excursions=len({c["excursion"] for c in campaigns if c["funded"]}),
                    funded_merges_dedup_would_remove=len(removed),
                    looser_funded_sharing_any_intent=sum(c["funded"] and shared[c["excursion"]] > 1
                                                         for c in campaigns),
                    campaigns=campaigns)
    gate = {s: any(books[f"{p}|{s}|base"]["funded_merges_dedup_would_remove"] > 0 for p in PROFILES)
            for s in DELAYS}
    emitted = [dict(excursion=labels[c.packet], side=c.side, clock=c.clock, time=clock_text(c.clock),
                    high=c.high, low=c.low, price=c.price) for c in base.crosses]
    return dict(
        scope="Labels only breaks emitted by the registered generator (one per minute, 120s refractory). "
              "Market crossings it suppresses are not enumerated.",
        emitted_breaks=len(base.crosses), breaks_without_quote=base.stats.get("no_cross_quote", 0),
        distinct_excursions=len(set(labels.values())),
        same_labels_under_adaptive_fee=S.excursion_labels(tape, src["extra_fee"].crosses)[0] == labels,
        crosses=emitted, anchors=anchors, restart=restarts, books=books, gate_by_arrival=gate,
        dispositions={"EN556-DEDUP": "ACTIVE" if all(gate.values()) and all(r["identical"] for r in restarts)
                      else "ALIAS_REUSE:no funded merge in both arrivals"})


# --- EN557 ----------------------------------------------------------------------

def count557(tape, arms, src):
    changed, tight = {}, {}
    for name, value in src.items():
        tight[name] = S.tight_arm(tape, value)
        changed[name] = [dict(episode=a.episode, break_limit=a.cue.limit, tight_limit=b.cue.limit,
                              changed=a.cue.limit != b.cue.limit,
                              return_ask=tape.at(a.cue.token, a.cue.clock).ask[0][0])
                         for a, b in zip(value.arms["retest"], tight[name], strict=True)]
    supports = {"A": {n: support(tape, v.arms["retest"], arms[n]) for n, v in src.items()},
                "EN557-B": {n: support(tape, v, arms[n]) for n, v in tight.items()}}
    packet_changes = {n: [dict(episode=a["episode"], scenario=s, a=a[s], b=b[s])
                          for a, b in zip(supports["A"][n], supports["EN557-B"][n], strict=True)
                          for s in DELAYS if a[s] != b[s]] for n in src}
    first_packet = []
    for profile in PROFILES:
        for scenario, delay in DELAYS.items():
            for stress in ("base", "extra_fee"):
                row = archived("retest", profile, scenario, stress)
                buys = {o["key"]: o for o in row["orders"] if o["side"] == "BUY"}
                for intent in row["trace"]:
                    cue = S.Cue(**intent["cue"])
                    packet = B.first_supported_ask(tape, cue, intent["decision"], delay)
                    units = intent["lots"] * arms[stress].lot
                    fills = bool(packet) and bool(B.Depth().walk(packet, True, units, intent["limit"]))
                    ttl_packet = buys[intent["key"]]["packet"] if intent["key"] in buys else None
                    mine = packet.packet if fills else None
                    first_packet.append(dict(book=f"{profile}|{scenario}|{stress}", key=intent["key"],
                                             lots=intent["lots"], ttl_fill_packet=ttl_packet,
                                             first_packet=None if packet is None else packet.packet,
                                             first_packet_fill=mine, identical=mine == ttl_packet))
    differs = sum(not r["identical"] for r in first_packet)
    all_cues = []
    for scenario, delay in DELAYS.items():
        for t in src["base"].arms["retest"]:
            ttl = B.first_fill(tape, t.cue, t.cue.clock, delay, arms["base"].lot, t.cue.limit, B.Depth())
            ioc = B.first_fill(tape, t.cue, t.cue.clock, delay, arms["base"].lot, t.cue.limit, B.Depth(),
                               "first_packet")
            all_cues.append(dict(scenario=scenario, episode=t.episode,
                                 ttl=None if ttl is None else ttl[0].packet,
                                 first=None if ioc is None else ioc[0].packet))
    dispositions = {
        "EN557-B": ("ACTIVE" if any(r["changed"] for r in changed["base"])
                    and any(x[s] for x in supports["EN557-B"]["base"] for s in DELAYS)
                    else "INACTIVE" if any(r["changed"] for r in changed["base"]) else "ALIAS_REUSE:A"),
        "EN557-C": ("ALIAS_REUSE:A first packet equals the 2s TTL result" if not differs else
                    "ACTIVE" if any(r["first"] is not None for r in all_cues) else "INACTIVE")}
    return dict(
        summary=dict(
            retest_cues=len(changed["base"]),
            cues_with_changed_limit={n: sum(r["changed"] for r in v) for n, v in changed.items()},
            one_lot_support_changes={n: len(v) for n, v in packet_changes.items()},
            supported_arrivals={a: {s: sum(x[s] for x in v["base"]) for s in DELAYS}
                                for a, v in supports.items()},
            admitted_intents_checked_for_first_packet=len(first_packet),
            admitted_intents_where_first_packet_differs=differs,
            all_cue_one_lot_first_packet_differs=sum(r["ttl"] != r["first"] for r in all_cues)),
        limits=changed, supports=supports, support_changes=packet_changes,
        first_packet_witness=first_packet, all_cue_one_lot=all_cues, dispositions=dispositions)


# --- EN558 ----------------------------------------------------------------------

def witness558(tape, arms, src):
    out, theses, supports = {}, {}, {}
    for route in S.ROUTES:
        arm = "EN558-" + route
        theses[arm], supports[arm] = {}, {}
        for name, value in src.items():
            seq, rows = S.route_arm(tape, arms[name], value, route)
            theses[arm][name] = seq
            supports[arm][name] = support(tape, seq, arms[name])
            if name == "base":
                lot = arms[name].lot
                for row in rows:
                    cue = next((t for t in seq if t.episode == row["episode"]), None)
                    if cue is None:
                        continue
                    n = next(x for x in supports[arm][name] if x["episode"] == row["episode"])
                    row["supported_arrival"] = {s: n[s] for s in DELAYS}
                    row["full_lots_at_empty_book"] = n["full_lots_at_empty_book"]
                    row["one_lot_full_alias"] = n["full_lots_at_empty_book"] == 1
                    row["one_lot_premium_at_limit"] = cue.cue.limit * lot
                    row["one_lot_reserve"] = arms[name].reserve(cue.cue.limit)
                original = {t.episode: t for t in value.arms["retest"]}
                for row in rows:
                    if row["episode"] in original:
                        t = original[row["episode"]]
                        ask = tape.at(t.cue.token, t.cue.clock).ask[0][0]
                        row["original_headroom_paise"] = t.cue.limit - ask
                        row["original_limit"] = t.cue.limit
                        row["original_return_ask"] = ask
                out[arm] = rows
    original = {n: v.arms["retest"] for n, v in src.items()}
    dispositions = {}
    for arm in theses:
        affordable = any(x["one_lot_affordable"] and any(x[s] for s in DELAYS)
                         for x in supports[arm]["base"])
        dispositions[arm] = ("UNSUPPORTED:no affordable supported lot" if not affordable else
                             entry_disposition(arm, theses[arm], supports[arm], {"A": original}))
    summary = {arm: dict(
        original_retest_episodes=len(rows),
        statuses=dict(Counter(r["status"] for r in rows)),
        cues=len(theses[arm]["base"]),
        supported_arrivals={s: sum(x[s] for x in supports[arm]["base"]) for s in DELAYS},
        one_lot_full_aliases=sum(bool(r.get("one_lot_full_alias")) for r in rows),
        headroom_paise=sorted(r["headroom_paise"] for r in rows if "headroom_paise" in r),
        original_headroom_paise=sorted(r["original_headroom_paise"] for r in rows
                                       if "original_headroom_paise" in r))
        for arm, rows in out.items()}
    return dict(summary=summary, routes=out, supports=supports, dispositions=dispositions)


# --- Exit witnesses -------------------------------------------------------------

def frozen_cohorts(tape, arms, src):
    """Frozen purchases of the plain-retest books, base and adaptive fee."""
    out = {}
    for stress, fee in arms.items():
        for profile in PROFILES:
            for scenario, delay in DELAYS.items():
                row, held = B.replay(tape, src[stress].arms["retest"], fee, delay, profile)
                assert json.loads(json.dumps(row)) == archived("retest", profile, scenario, stress)
                out[f"{profile}|{scenario}|{stress}"] = (held, fee, delay, row, src[stress].episodes)
    return out


def exit_decisions(tape, cohorts, policy):
    return {key: [B.decide(tape, h, fee, policy, episodes) for h in held]
            for key, (held, fee, _, _, episodes) in cohorts.items()}


def identity(decisions):
    return {k: [(d["decided"], d["reason"]) for d in v] for k, v in decisions.items()}


def exit_disposition(arm_decisions, others):
    mine = identity(arm_decisions)
    for name, value in others.items():
        if mine == identity(value):
            return f"ALIAS_REUSE:{name}"
    return "ACTIVE"


def witness559(tape, arms, src):
    cohorts = frozen_cohorts(tape, arms, src)
    c0 = exit_decisions(tape, cohorts, "c0")
    new = exit_decisions(tape, cohorts, "adverse_confirm")
    old = read(PARENT / "EN541-Q.json")
    archive = {key: old[f"EN527|{key}"]["decisions"]["boundary_confirm"] for key in cohorts}
    between, levels = [], []
    for key, (held, fee, _, _, episodes) in cohorts.items():
        for h, b, c, z in zip(held, archive[key], new[key], c0[key], strict=True):
            ep = episodes[h["thesis"].episode]
            level = B.adverse_level(ep)
            levels.append(dict(book=key, episode=ep.episode, side=ep.side, edge=ep.range_edge, K=ep.K,
                               return_price=ep.return_price, level=level,
                               looser_than_return=level != ep.return_price,
                               c0=[z["decided"], z["reason"]], b=[b["decided"], b["reason"]],
                               c=[c["decided"], c["reason"]]))
            if b["reason"] == "CONFIRMED_BOUNDARY":
                price = tape.at(tape.spot, b["decided"]).trade
                between.append(dict(book=key, episode=ep.episode, trigger_clock=b["decided"],
                                    trigger_price=price, return_price=ep.return_price, level=level,
                                    trigger_between_return_and_level=ep.side * (price - level) >= 0))
    never_acts = identity(new) == identity(c0)
    disposition = ("ALIAS_REUSE:C0 never acts" if never_acts
                   else exit_disposition(new, {"EN541 confirmed return price (B)": archive, "C0": c0}))
    return dict(
        summary=dict(
            purchases=len(levels),
            level_looser_than_return=sum(r["looser_than_return"] for r in levels),
            archived_confirmed_exits=len(between),
            archived_confirmed_triggers_between_return_and_level=sum(
                r["trigger_between_return_and_level"] for r in between),
            c_differs_from_b=sum(r["b"] != r["c"] for r in levels),
            c_differs_from_c0=sum(r["c0"] != r["c"] for r in levels),
            c_reasons=dict(Counter(r["c"][1] for r in levels)),
            b_reasons=dict(Counter(r["b"][1] for r in levels))),
        rows=levels, archived_confirmed=between, dispositions={"EN559-C": disposition})


def witness560(tape, arms, src):
    cohorts = frozen_cohorts(tape, arms, src)
    c0 = exit_decisions(tape, cohorts, "c0")
    runs = {"EN560-B": exit_decisions(tape, cohorts, "deadline_unproven"),
            "EN560-C": exit_decisions(tape, cohorts, "deadline_damaged")}
    rows, summary, dispositions = {}, {}, {}
    for arm, value in runs.items():
        rows[arm] = {key: [dict(episode=h["thesis"].episode, decided=d["decided"], reason=d["reason"],
                                c0=[z["decided"], z["reason"]], detail=d["detail"])
                           for h, d, z in zip(cohorts[key][0], value[key], c0[key], strict=True)]
                     for key in cohorts}
        flat = [r for v in rows[arm].values() for r in v]
        summary[arm] = dict(purchases=len(flat),
                            states=dict(Counter(r["detail"]["state"] for r in flat)),
                            states_base_by_book={k: dict(Counter(r["detail"]["state"] for r in v))
                                                 for k, v in rows[arm].items() if k.endswith("|base")},
                            deadline_requests=sum(r["reason"] == "DEADLINE_UNPROVEN" for r in flat),
                            differs_from_c0=sum([r["decided"], r["reason"]] != r["c0"] for r in flat))
        if not summary[arm]["deadline_requests"]:
            dispositions[arm] = "INACTIVE"
        else:
            others = {"C0": c0}
            if arm == "EN560-C":
                others["EN560-B"] = runs["EN560-B"]
            dispositions[arm] = exit_disposition(value, others)
    return dict(summary=summary, rows=rows, dispositions=dispositions)


def witness561(tape, arms, src):
    cohorts = frozen_cohorts(tape, arms, src)
    c0 = exit_decisions(tape, cohorts, "c0")
    runs = {"EN561-B": exit_decisions(tape, cohorts, "range_target"),
            "EN561-C": exit_decisions(tape, cohorts, "no_target")}
    attain = []
    for key, (held, fee, _, _, episodes) in cohorts.items():
        for h in held:
            ep = episodes[h["thesis"].episode]
            entry = h["fill"][0]
            level = B.range_target(ep)
            end = min(entry.recv + B.HOLD, tape.spec.calendar.flat)

            def reached(a, b):
                return next((y.recv for y in tape.events(tape.spot, a, b)
                             if ep.side * (y.trade - level) >= 0), None)

            before = reached(ep.break_clock, entry.recv + 1e-9)
            before_state = B.last_index(tape, entry.recv)
            previous = before_state.trade
            crossing = None
            for y in tape.events(tape.spot, entry.recv + 1e-9, end):
                if ep.side * (previous - level) < 0 and ep.side * (y.trade - level) >= 0:
                    crossing = y.recv
                    break
                previous = y.trade
            attain.append(dict(book=key, episode=ep.episode, level=level, width=ep.range_high - ep.range_low,
                               reached_before_fill=before is not None,
                               index_beyond_at_fill=ep.side * (before_state.trade - level) >= 0,
                               post_fill_crossing_within_hold=crossing))
    summary = dict(
        purchases=len(attain),
        reached_before_fill=sum(r["reached_before_fill"] for r in attain),
        beyond_level_at_fill=sum(r["index_beyond_at_fill"] for r in attain),
        post_fill_crossing_within_hold=sum(r["post_fill_crossing_within_hold"] is not None for r in attain),
        decisions={arm: dict(differs_from_c0=sum(a != b for k in v for a, b in
                                                 zip(identity(v)[k], identity(c0)[k], strict=True)),
                             reasons=dict(Counter(d["reason"] for x in v.values() for d in x)))
                   for arm, v in runs.items()})
    dispositions = {"EN561-B": exit_disposition(runs["EN561-B"], {"C0": c0}),
                    "EN561-C": exit_disposition(runs["EN561-C"], {"C0": c0, "EN561-B": runs["EN561-B"]})}
    rows = {arm: {k: [[d["decided"], d["reason"], d.get("detail")] for d in v[k]] for k in v}
            for arm, v in runs.items()}
    return dict(summary=summary, attainability=attain, decisions=rows,
                c0={k: [[d["decided"], d["reason"]] for d in v] for k, v in c0.items()},
                dispositions=dispositions)


# --- EN562 count-only phases ---------------------------------------------------

def phase_counts(tape, fee, src):
    """Account-independent monitoring classification of every retest cue."""
    rows = {}
    for group, (period, phases) in PHASES.items():
        for phase in phases:
            out = []
            for t in src.arms["retest"]:
                check = B.next_check(t.cue.clock, period, phase)
                row = dict(episode=t.episode, check=check, wait=check - t.cue.clock)
                q = tape.at(t.cue.token, check)
                if check >= tape.spec.calendar.entry_end:
                    row["status"] = "AFTER_ENTRY_WINDOW"
                elif check >= t.cue.anchor + S.WINDOW:
                    row["status"] = "EXPIRED_AT_CHECK"
                elif not usable(q):
                    row["status"] = "STALE_AT_CHECK"
                elif q.ask[0][0] > t.cue.limit:
                    row["status"] = "ABOVE_CEILING_AT_CHECK"
                else:
                    row["status"] = "SUBMITTABLE"
                    for scenario, delay in DELAYS.items():
                        later = replace(t.cue, clock=check, packet=q.packet)
                        row[scenario] = bool(B.first_fill(tape, later, check, delay, fee.lot,
                                                          t.cue.limit, B.Depth()))
                spot = tape.at(tape.spot, check)
                ep = src.episodes[t.episode]
                row["index_outside_range_again_at_check"] = (
                    None if spot is None else ep.side * (spot.trade - ep.range_edge) > 0)
                out.append(row)
            rows[f"{group}:p{phase:g}"] = out
    return {name: dict(counts=dict(Counter(r["status"] for r in v)),
                       supported={s: sum(bool(r.get(s)) for r in v) for s in DELAYS},
                       index_outside_again=sum(bool(r["index_outside_range_again_at_check"]) for r in v),
                       median_wait=median(r["wait"] for r in v), rows=v)
            for name, v in rows.items()}


def harness(tape, arms, src):
    import harness554
    report = harness554.run()
    return dict(synthetic=report, nov17_account_independent=phase_counts(tape, arms["base"], src["base"]),
                dispositions={"EN562-schedules": "ACTIVE" if report["PASS"] else "UNSUPPORTED:harness failed"})


# --- EN563 collision ledger ----------------------------------------------------

def ledger563(tape, arms, src):
    p21 = read(ROUND45 / "feasibility45.json")
    cues = []
    for z in p21["p21_clock"]:
        _, expiry, strike, side = z["contract"].split(":")
        token, = [k for k, m in tape.options.items() if m["strike"] == float(strike)
                  and m["type"] == ("CE" if side == "1" else "PE")]
        cues.append(dict(source="P21", clock=z["clock"], time=clock_text(z["clock"]), token=token,
                         contract=z["contract"], limit=round(z["ceiling"] * 100), lots=1, adds=0,
                         expiry_date=expiry))
    retest = [dict(source="EN527", clock=t.cue.clock, time=clock_text(t.cue.clock), token=t.cue.token,
                   limit=t.cue.limit, episode=t.episode, episode_expiry=t.cue.anchor + S.WINDOW)
              for t in src["base"].arms["retest"]]
    archive = read(ROUND45 / "same-ceiling45.json")
    ledgers = {}
    fee = arms["base"]
    for profile in PROFILES:
        for scenario, delay in DELAYS.items():
            row = archived("retest", profile, scenario)
            intents = []
            for intent in row["trace"]:
                sales = [o for o in row["orders"] if o["key"] == intent["key"] and o["side"] == "SELL"]
                end = sales[-1]["recv"] if sales else intent["ttl"]
                intents.append(dict(source="EN527", n=int(intent["key"]), decision=intent["decision"],
                                    time=clock_text(intent["decision"]), arrival=intent["arrival"],
                                    ttl=intent["ttl"], occupied_until=end,
                                    cooldown_until=end + 60 if sales else intent["ttl"],
                                    lots=intent["lots"],
                                    reserved_claim=intent["lots"] * (B.reserve(intent["lots"], intent["limit"], fee)
                                                                     + fee.fixed)))
            claims = []
            for cue in cues:
                used = [i for i in intents if i["decision"] <= cue["clock"]]
                open_now = [i["n"] for i in used if i["occupied_until"] > cue["clock"]]
                closed = {str(i["n"]) for i in used if i["occupied_until"] <= cue["clock"]}
                events = [e for e in row["journal"]["journal"] if e[1].split(".")[0][1:] in closed]
                bank = B.Ledger.restore(dict(config=row["journal"]["config"], journal=events,
                                             suspended=False))
                # Cash is reported only when every earlier campaign has been confirmed closed.
                amounts = bank.amounts() if not open_now else None
                room = None if amounts is None else min(amounts["free"], B.ALLOWANCE - amounts["used"])
                need = B.reserve(1, cue["limit"], fee) + fee.fixed
                cooling = [i["n"] for i in used if i["occupied_until"] <= cue["clock"] < i["cooldown_until"]]
                blockers = []
                if len(used) >= B.MAX_INTENTS:
                    blockers.append("SHARED_SIX_INTENT_CAP")
                if open_now:
                    blockers.append("POSITION_OCCUPIED")
                if cooling:
                    blockers.append("COOLDOWN")
                if room is not None and need > room:
                    blockers.append("ROOM")
                claims.append(dict(source="P21", clock=cue["clock"], time=cue["time"],
                                   retest_intents_before=len(used),
                                   sixth_retest_intent_time=intents[5]["time"] if len(intents) >= 6 else None,
                                   retest_open_at_cue=open_now, retest_cooling_at_cue=cooling,
                                   free_cash=None if amounts is None else amounts["free"],
                                   used_allowance=None if amounts is None else amounts["used"],
                                   room=room, p21_one_lot_claim=need,
                                   fits_room=None if room is None else need <= room,
                                   blockers=blockers,
                                   disposition="DISPLACED" if blockers else "ADMISSIBLE",
                                   displaced_only_by_cap=blockers == ["SHARED_SIX_INTENT_CAP"],
                                   claim_window=[cue["clock"], cue["clock"] + delay + 2],
                                   overlaps_retest_claim=[i["n"] for i in intents
                                                          if i["decision"] <= cue["clock"] + delay + 2
                                                          and cue["clock"] <= i["occupied_until"]]))
            later = [c for c in retest if intents and c["clock"] > intents[-1]["decision"]]
            old = archive[scenario]["SOURCE_LIMIT"]
            ledgers[f"{profile}|{scenario}"] = dict(
                retest_intents=intents, p21_claims=claims,
                p21_cue_first_among_first_six=any(c["clock"] < intents[min(5, len(intents) - 1)]["decision"]
                                                  for c in cues),
                retest_cues_after_last_intent=len(later),
                p21_archived_standalone=dict(
                    funded=any(o["side"] == "BUY" for o in old["orders"]),
                    buy_clock=next((p["recv"] for p in old["packet_fills"] if p["side"] == "BUY"), None),
                    sell_clock=next((p["recv"] for p in old["packet_fills"] if p["side"] == "SELL"), None),
                    lots=1))
    merged = sorted(retest + cues, key=lambda c: (c["clock"], 0 if c["source"] == "P21" else 1))
    return dict(
        stage="count-only; no combined book and no combined money",
        p21_cues=cues, p21_expression_refusals=p21["p21_expression_refusals"],
        retest_cues=retest, merged_causal_order=[[c["source"], c["time"]] for c in merged],
        ledgers=ledgers,
        integration=dict(status="SUPPORT_BLOCKED",
                         reasons=["Fewer than two newly eligible Q dates with funded retests (zero exist)",
                                  "No frozen P21 adapter proven on this quote lane for a combined account"]))


# --- CLI --------------------------------------------------------------------------

COUNTERS = {"EN555": (count555, "EN555-counts.json"), "EN556": (count556, "EN556-counts.json"),
            "EN557": (count557, "EN557-counts.json")}
WITNESSES = {"EN558": (witness558, "EN558-witness.json"), "EN559": (witness559, "EN559-witness.json"),
             "EN560": (witness560, "EN560-witness.json"), "EN561": (witness561, "EN561-witness.json")}


def staged(function, name):
    require_parity()
    spec, tape, arms, note = guarded_context()
    out = function(tape, arms, sources_by_fee(tape, arms))
    check_modules(note)
    write(HERE / name, out)
    print(json.dumps(out.get("summary", out.get("dispositions", {})), default=str)[:3000])
    if "dispositions" in out:
        print(out["dispositions"])


def main(command, argument=None):
    if command == "freeze-foundation":
        freeze_foundation()
    elif command == "parity":
        parity()
    elif command == "count":
        staged(*COUNTERS[argument])
    elif command == "witness":
        staged(*WITNESSES[argument])
    elif command == "harness":
        staged(harness, "EN562-harness.json")
    elif command == "ledger":
        staged(ledger563, "EN563-ledger.json")
    elif command in ("register", "freeze-family", "score", "verify", "compare"):
        import money554
        money554.main(command, argument)
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main(*sys.argv[1:])

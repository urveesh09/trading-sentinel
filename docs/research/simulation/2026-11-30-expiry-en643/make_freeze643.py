"""Write freeze643.json (EN643, EN647) and freeze644.json (EN644) before any figure of those families exists.

    python -B make_freeze643.py
"""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))
import common643 as C  # noqa: E402
import en643 as X643  # noqa: E402
import en644 as X644  # noqa: E402
import en647 as X647  # noqa: E402

PLAN = "docs/research/simulation/2026-11-30-expiry-en643-plan"
COMMON = ["common643.py", "make_freeze643.py", f"{PLAN}/AMENDMENT.md", f"{PLAN}/PROPOSAL.md", f"{PLAN}/packet.json"]
FILES_643 = ["en643.py", "test_en643.py", "check643.py", "en647.py", "test_en647.py", "check647.py"]
FILES_644 = ["en644.py", "test_en644.py", "check644.py"]


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def locate(name):
    return REPO / name if "/" in name else HERE / name


def hashes(names):
    return {n: sha(locate(n)) for n in names}


def digest_of(paths):
    h = sha256()
    for p in sorted(paths):
        h.update(f"{p.name}:{sha(p)}\n".encode())
    return h.hexdigest()


def head():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()


def main():
    nifty, sensex = C.used_days("NIFTY"), C.used_days("SENSEX")
    books = [C.EN584 / "_local/benchmark-books" / f"NIFTY-{d}.json" for d in nifty]
    pf_nifty = [C.PF / "_local/books" / f"NIFTY-{d}.json" for d in nifty]
    pf_sensex = [C.PF / "_local/books" / f"SENSEX-{d}.json" for d in sensex]
    snaps = [C.EN584 / "_local/benchmark-minute" / f"NIFTY-{d}.sqlite" for d in nifty]
    common_inputs = dict(counts=sha(C.EN584 / "benchmark-counts.json"), coverage=sha(C.COVERAGE))
    cues = [[d, c, s] for d in nifty for c, s in C.counts("NIFTY")[d]["clocks"]["E03.2_RAW"]]
    sensex_cues = [[d, c, s] for d in sensex for c, s in C.counts("SENSEX")[d]["clocks"]["E03.2_RAW"]]
    note = sha(HERE / "EN643.md")
    f643 = HERE / "freeze643.json"
    f644 = HERE / "freeze644.json"
    if f643.exists() or f644.exists():
        raise FileExistsError("A freeze already exists")
    C.write_json(f643, dict(
        family="EN643 (what E03.2 pays) and EN647 (E03.2 on SENSEX)", written="2026-11-30, before any EN643 or EN647 figure was read",
        git_head_at_freeze=head(), rule_note="EN643.md", rule_note_sha256_at_freeze=note,
        en643=dict(lanes={k: list(v) for k, v in X643.LANES.items()}, primary=list(X643.PRIMARY), brokerage_rupees=list(X643.BROKERAGE),
                   lots_per_order=list(X643.LOTS), stt_change=X643.STT_CHANGE, dates=len(nifty),
                   books_digest=digest_of(books + pf_nifty)),
        en647=dict(stale_share_threshold=X647.STALE_SHARE, book=X647.PROMPT_BOOK, dates=len(sensex), cues=len(sensex_cues),
                   cue_list_sha256=sha256(json.dumps(sensex_cues).encode()).hexdigest(), books_digest=digest_of(pf_sensex)),
        inputs=common_inputs, hashes=hashes(COMMON + FILES_643)))
    C.write_json(f644, dict(
        family="EN644 (where the one-minute dip comes from)", written="2026-11-30, before any EN644 figure was read",
        git_head_at_freeze=head(), rule_note="EN643.md", rule_note_sha256_at_freeze=note,
        authorisation="none needed: used dates only",
        constants=dict(fee_rupees=X644.FEE_RUPEES, share_dip=X644.SHARE_DIP, share_option_only=X644.SHARE_OPTION_ONLY,
                       floor_bp=X644.FLOOR_BP, draws_per_date=X644.DRAWS, seed=X644.SEED, draw_first_clock=X644.FIRST_DRAW,
                       draw_last_clock=X644.LAST_DRAW, reach_points=X644.REACH),
        routing=dict(INDEX_DIP="share of cues with index d1 < 0 >= 60% and median d1 < 0", OPTION_ONLY="share < 55%", MIXED="anything else"),
        decay_only="median cue opt1 in rupees per lot <= median baseline opt1 in rupees per lot + 23.60",
        useful_size="OLS (intercept) of opt1 rupees per lot on retrace points x units over matched cues; points = 23.60 / (slope x median units); "
                    "bp = points / median cue close x 1e4; floor 0.5 bp; slope not positive -> floor, stated",
        lanes=dict(A="fill_at_decision_open, delay 0 (open of bar T)", B1="default lane, delay 0.25 s (open of bar T+60)",
                   B2="same contract re-issued at T+60 with a fresh quote, delay 0.25 s (open of bar T+120); AMENDMENT A1"),
        cues=cues, cues_sha256=sha256(json.dumps(cues).encode()).hexdigest(), dates=len(nifty),
        inputs=dict(common_inputs, books_digest=digest_of(books + pf_nifty), snapshots_digest=digest_of(snaps)),
        read_before_freeze="timing and counts of rebuilt lanes (A 0 s, B1 60 s, B2 120 s; buys 33 / 25 / 28; A and B1 equal the saved books on all 23 cue dates) "
                           "and a one-date mechanics probe printing two orders (2025-04-17); no dip, d1, routing, baseline or break-even figure",
        hashes=hashes(COMMON + FILES_644)))
    print("freeze643.json and freeze644.json written", len(cues), "NIFTY cues", len(sensex_cues), "SENSEX cues")


if __name__ == "__main__":
    main()

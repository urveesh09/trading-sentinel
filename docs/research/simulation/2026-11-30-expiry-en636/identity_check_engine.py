"""Engine default-identity check (run once for commit 422f400f): old engine versus new on archived sessions.

Setup (the old engine is the parent of the engine commit, copied to a top-level package so both import):
    git archive 422f400f^ docs/research/simulation/expiry_replay | tar -x -C <scratch>/old
    mkdir <scratch>/old/old_expiry_replay && cp <scratch>/old/docs/research/simulation/expiry_replay/*.py *.json <scratch>/old/old_expiry_replay/
Run:  python -B identity_check_engine.py <scratch> <repo root>
Result at the time: 50 archived EN564 sessions have an index stream; 24 used x 2 settings = 48 books, 144 orders, every book
JSON identical and audited by both engines. Needs the ignored EN564 `_local/sessions` snapshots on this machine."""
import json, sys, glob, importlib, time
from pathlib import Path
from dataclasses import replace
SCR = Path(sys.argv[1]); ROOT = Path(sys.argv[2])
sys.path[:0] = [str(SCR / "old"), str(ROOT)]
old = {n: importlib.import_module(f"old_expiry_replay.{n}") for n in ("bar_replay", "bars", "engine", "audit")}
new = {n: importlib.import_module(f"docs.research.simulation.expiry_replay.{n}") for n in ("bar_replay", "bars", "engine", "audit")}
import sqlite3
allf = sorted(glob.glob(str(ROOT / "docs/research/simulation/2026-11-28-expiry-en564/_local/sessions/*.json")))
def has_index(f):
    db = sqlite3.connect("file:" + f.replace(".json", ".sqlite") + "?mode=ro", uri=True)
    return db.execute("select count(*) from candles where kind='index'").fetchone()[0] > 0
files = [f for f in allf if has_index(f)]
print("sessions with an index stream:", len(files), "of", len(allf))
step = max(1, len(files) // 24)
sel = files[::step][:24]

def make_policy(Intent):
    def enter(view):
        if view.clock in (36000, 39600):
            best = None
            for t in sorted(view.options):
                b = view.latest(t)
                if b is not None and 20 <= b.close <= 150 and (best is None or abs(b.close - 60) < abs(best[1] - 60)):
                    best = (t, b.close)
            if best:
                tick = view.tick
                lim = -(-int(best[1] * 100 * 1.3) // tick) * tick
                return Intent(best[0], lim, "identity")
    return enter

n = same = orders = 0
t0 = time.time()
for f in sel:
    for cfgkw in (dict(delay=0, hold=300, ttl=5), dict(delay=.25, hold=900, ttl=3, stop_percent=20, target_percent=30)):
        out = []
        for lib in (old, new):
            raw = json.loads(Path(f).read_text(encoding="utf-8"))
            raw.pop("format")
            if lib is new:
                pass
            dbf = raw["database"]
            File = importlib.import_module(("old_expiry_replay" if lib is old else "docs.research.simulation.expiry_replay") + ".evidence")
            spec = lib["bars"].BarSession(**(raw | dict(database=File.File(Path(f).parent / dbf["path"], dbf["sha256"]),
                                            calendar=File.Calendar(**raw["calendar"]), tariff=File.Tariff(**raw["tariff"]))))
            tape = lib["bars"].BarTape(spec)
            cfg = lib["engine"].Settings(**cfgkw)
            rules = lib["bar_replay"].BarRules(1, 1)
            row = lib["bar_replay"].simulate(tape, cfg, rules, make_policy(lib["engine"].Intent), period=1)
            lib["audit"].audit_bars(tape, cfg, rules, row)
            out.append(json.dumps(row, sort_keys=True, default=str))
        n += 1; same += out[0] == out[1]; orders += len(json.loads(out[0])["orders"])
print(f"sessions {len(sel)} books {n} identical {same} orders {orders} seconds {time.time()-t0:.0f}")

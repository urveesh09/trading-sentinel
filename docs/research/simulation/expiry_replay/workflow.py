"""Count, freeze, replay and audit an explicit offline family manifest."""
from argparse import ArgumentParser
from dataclasses import replace
from hashlib import file_digest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import NamedTemporaryFile
import json
import os
import platform
import subprocess
import sys

import numpy as np

from .audit import audit, audit_bars
from .bar_replay import BarRules, bar_cues, simulate
from .bars import BarSession, BarTape
from .cp_underlying import FORMAT as PARITY_FORMAT, ParityBarTape, ParitySession
from .engine import Settings, decisions, replay
from .evidence import Session, Tape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RESEARCH = HERE.parent
VERSION = 1


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_new(path, data):
    # Publish complete output without replacing an existing receipt or result.
    tmp = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as handle:
            tmp = Path(handle.name)
            json.dump(data, handle, indent=2, sort_keys=True, allow_nan=False)
            handle.write("\n")
        os.link(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink()


def permitted(path):
    path = Path(path).resolve()
    if not path.is_relative_to(RESEARCH):
        raise ValueError("Plans, policies, session manifests and results belong under Dev simulation")
    return path


def digest(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def committed(path):
    def git(*command):
        return subprocess.check_output(["git", *command], cwd=ROOT, text=True).strip()
    name = path.relative_to(ROOT).as_posix()
    if git("hash-object", "--", name) != git("rev-parse", "--verify", f"HEAD:{name}"):
        raise ValueError(f"Commit the exact freeze before scoring: {name}")


def read_session(path):
    kind = read(path).get("format")
    if kind == PARITY_FORMAT:
        return ParitySession.read(path)
    return (BarSession if kind == "breeze-sqlite-v1" else Session).read(path)


def tape_class(session):
    if isinstance(session, ParitySession):
        return ParityBarTape
    return BarTape if isinstance(session, BarSession) else Tape


def plan_at(path):
    path = permitted(path)
    row = read(path)
    if set(row) - {"family", "sessions", "arms", "dependencies", "registration"}:
        raise ValueError("Unknown experiment manifest fields")
    if not isinstance(row["registration"], str) or not row["registration"].strip():
        raise ValueError("State the proposal, comparisons and admission rule")
    if (not row["family"] or not row["sessions"] or not row["arms"]
            or any(not name or "|" in name for name in row["arms"])):
        raise ValueError("Declare a family, dated sessions and named arms")
    manifests = [permitted(path.parent / name) for name in row["sessions"]]
    sessions = [(p, read_session(p)) for p in manifests]
    ids = [(s.underlying, s.date) for _, s in sessions]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate sessions cannot supply independent evidence")
    if len({isinstance(spec, BarSession) for _, spec in sessions}) != 1:
        raise ValueError("Use separate studies for received depth and trade bars")
    if len({isinstance(spec, ParitySession) for _, spec in sessions}) != 1:
        raise ValueError("Use separate studies for a parity underlying and a native index")
    return path, row, sessions


def binding(plan, *, allow_prospective=False):
    from .protection import allow_session

    path, row, sessions = plan
    files = {path, *(p for p, _ in sessions)}
    files.update(p for p in HERE.glob("*.py") if not p.name.startswith(("test_", "parity")))
    files.add(HERE / "protected-sessions.json")
    files.update(permitted(path.parent / name) for name in row.get("dependencies", []))
    for arm in row["arms"].values():
        if set(arm) - {"policy", "settings", "schedule", "fee_add", "parameters", "exit_events", "bar_rules"}:
            raise ValueError("Unknown arm fields")
        Settings(**arm["settings"])
        files.add(permitted(path.parent / arm["policy"]))
    for _, session in sessions:
        allow_session(session, allow_prospective)
    for _, session in sessions:
        session.verify_files(allow_prospective=allow_prospective)
    return dict(version=VERSION, experiment=path.relative_to(ROOT).as_posix(),
                runtime=dict(python=platform.python_version(), numpy=np.__version__),
                files={p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(files)})


def token(tape, name):
    if name == "spot":
        return tape.spot
    if name == "future":
        return tape.future
    if type(name) is int and name in tape.meta:
        return name
    raise ValueError(f"Unknown event selector: {name}")


def arm_callbacks(path, arm, tape, bars):
    path = permitted(path.parent / arm["policy"])
    if path.suffix != ".py":
        raise ValueError("Expected a Python policy file")
    module_spec = spec_from_file_location("_expiry_rules_" + digest(path), path)
    module = module_from_spec(module_spec)
    sys.modules[module_spec.name] = module
    # Compile the verified source bytes, avoiding any pre-existing bytecode.
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    params = arm.get("parameters", {})
    enter = module.make_bar_entry(params) if bars else module.make_entry(params)
    schedule = dict(arm["schedule"])
    if bars:
        if set(schedule) - {"period", "phase", "first"} or "period" not in schedule or arm.get("exit_events"):
            raise ValueError("Trade bars need an explicit polling cadence and no quote callbacks")
        kwargs = {"exit_policy": module.make_bar_exit(params)} if hasattr(module, "make_bar_exit") else {}
        return enter, schedule, kwargs
    if "events" in schedule:
        schedule["tokens"] = tuple(token(tape, name) for name in schedule.pop("events"))
    if set(schedule) - {"tokens", "period", "phase", "first"}:
        raise ValueError("Unknown clock field")
    kwargs = dict(exit_tokens=tuple(token(tape, name) for name in arm.get("exit_events", [])))
    if hasattr(module, "make_exit"):
        kwargs["exit_policy"] = module.make_exit(params)
    elif kwargs["exit_tokens"]:
        raise ValueError("Exit events need an exit policy")
    return enter, schedule, kwargs


def check_imports(binding, before):
    declared = set(binding["files"])
    for key, module in sys.modules.copy().items():
        source = getattr(module, "__file__", None)
        if key not in before and source:
            path = Path(source).resolve()
            if path.is_relative_to(ROOT) and path.relative_to(ROOT).as_posix() not in declared:
                raise ValueError(f"Declare the local policy dependency in the freeze: {path.name}")


def execute(plan, *, count=False, allow_prospective=False):
    path, row, sessions = plan
    bound = binding(plan, allow_prospective=allow_prospective)
    loaded = set(sys.modules)
    results = {}
    for _, session in sessions:
        bars = isinstance(session, BarSession)
        tape = tape_class(session)(session, allow_prospective=allow_prospective)
        coverage = tape.coverage() if count else None
        for arm_name, arm in row["arms"].items():
            fee_add = arm.get("fee_add", 0)
            if type(fee_add) is not int or fee_add < 0:
                raise ValueError("Fee stress is a nonnegative number of paise")
            tape.spec = replace(session, tariff=replace(session.tariff, fixed=session.tariff.fixed + fee_add))
            if "bar_rules" in arm and not bars:
                raise ValueError("Bar execution rules cannot price received quotes")
            enter, schedule, kwargs = arm_callbacks(path, arm, tape, bars)
            settings = Settings(**arm["settings"])
            key = f"{session.underlying}|{session.date}|{arm_name}"
            if bars:
                rules = BarRules(**arm["bar_rules"])
                if count:
                    n = sum(1 for _ in bar_cues(tape, enter, rules, **schedule))
                    results[key] = dict(cues=n, registered_options=len(tape.options))
                else:
                    result = simulate(tape, settings, rules, enter, **schedule, **kwargs)
                    audit_bars(tape, settings, rules, result)
                    results[key] = result
            elif count:
                n = covered = 0
                for cue in decisions(tape, enter, **schedule):
                    n += 1
                    covered += cue.packet >= 0
                results[key] = dict(cues=n, cues_with_quote=covered, registered_options=len(tape.options))
            else:
                result = replay(tape, settings, enter, **schedule, **kwargs)
                audit(tape, settings, result)
                results[key] = result
            results[key]["fidelity"] = tape.fidelity
            if coverage is not None:
                results[key]["source_coverage"] = coverage
            check_imports(bound, loaded)
    return results


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("count", "freeze", "run"))
    parser.add_argument("input", type=Path, help="Study manifest for count/freeze, committed freeze for run")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--allow-prospective", action="store_true", help="Use an authorized future cohort outside the seals")
    args = parser.parse_args()
    source, out = permitted(args.input), permitted(args.out)
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite {out.name}")
    if args.action == "freeze":
        data = binding(plan_at(source), allow_prospective=args.allow_prospective)
    elif args.action == "count":
        if args.allow_prospective:
            raise ValueError("Count checks cannot open reserved or prospective outcomes")
        data = execute(plan_at(source), count=True)
    else:
        committed(source)
        sealed = read(source)
        plan = plan_at(ROOT / sealed["experiment"])
        if sealed != binding(plan, allow_prospective=args.allow_prospective):
            raise ValueError("Study inputs, code or runtime differ from the committed freeze")
        data = dict(freeze=source.relative_to(ROOT).as_posix(), freeze_sha256=digest(source),
                    family=plan[1]["family"], books=execute(plan, allow_prospective=args.allow_prospective))
    write_new(out, data)
    print(f"{args.action} complete: {out.name}")


if __name__ == "__main__":
    main()

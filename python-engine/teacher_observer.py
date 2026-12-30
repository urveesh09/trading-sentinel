"""Teacher Execution, phase 2: observe-only call ledger.

Takes channel events (new post, edit, delete), interprets each with
teacher_parser, links follow-ups to calls and records everything in a durable
SQLite ledger. Its only output is an interpretation per event and, for a
complete and admissible entry, one OBSERVE_ENTRY row per call revision. It has
no broker access and places no orders; nothing here imports broker code.

Guarantees (tested in tests/test_teacher_execution.py):
- the same delivery processed twice changes nothing the second time;
- commentary, updates, exits and noise never create an entry action;
- an edit, a re-entry, a stale or out-of-window post, an ambiguous reference
  or a second open call on the same contract is held, never admitted;
- a deletion is recorded and is never read as an exit;
- state survives a restart: replaying a stream gives the same ledger.

Replay a JSONL stream:  python teacher_observer.py replay events.jsonl --channel-id ID
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone

from teacher_parser import (
    ENTRY_KINDS, EXIT, CANCEL, STOP_CHANGE, UNCLEAR, UPDATE, NOISE, REENTRY,
    ContractRef, ParsedMessage, corrected_contract, parse_message,
)

IST = timezone(timedelta(hours=5, minutes=30))  # India has no daylight saving

# Decisions
ENTRY_CANDIDATE = "ENTRY_CANDIDATE"   # complete, admissible; observe mode shows it
HOLD = "HOLD"                         # needs a person; never acted on automatically
NO_ACTION = "NO_ACTION"               # commentary, noise, duplicates, deletions

# Outcome statuses
PROCESSED = "PROCESSED"
DUPLICATE = "DUPLICATE"               # exact redelivery: nothing written
CONFLICT = "CONFLICT"                 # same id and revision, different text
IGNORED_SOURCE = "IGNORED_SOURCE"     # not the authorized channel: nothing stored

# Call statuses
CALL_CANDIDATE = "CANDIDATE"
CALL_HELD = "HELD"
CALL_SOURCE_DELETED = "SOURCE_DELETED"

_HOLD_REASON = {
    EXIT: "exit_instruction_unsupported",
    CANCEL: "cancel_instruction_unsupported",
    STOP_CHANGE: "stop_change_unsupported",
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS te_events(
  event_id INTEGER PRIMARY KEY,
  channel_id INTEGER NOT NULL, message_id INTEGER NOT NULL,
  kind TEXT NOT NULL CHECK(kind IN ('new','edit','delete')),
  revision INTEGER NOT NULL,
  reply_to INTEGER, author TEXT,
  source_time TEXT NOT NULL, receipt_time TEXT NOT NULL,
  text_sha256 TEXT NOT NULL, text TEXT,
  UNIQUE(channel_id, message_id, kind, revision));
CREATE TABLE IF NOT EXISTS te_interpretations(
  event_id INTEGER PRIMARY KEY REFERENCES te_events(event_id),
  parser_version TEXT NOT NULL, kind TEXT NOT NULL, decision TEXT NOT NULL,
  reasons TEXT NOT NULL, call_id TEXT, fields TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS te_calls(
  call_id TEXT PRIMARY KEY,
  channel_id INTEGER NOT NULL, origin_message_id INTEGER NOT NULL,
  trading_day TEXT NOT NULL, revision INTEGER NOT NULL, status TEXT NOT NULL,
  qualifier TEXT, underlying TEXT, strike INTEGER, option_type TEXT, expiry TEXT, expiry_rule TEXT,
  entry_low TEXT, entry_high TEXT, targets TEXT NOT NULL, stop TEXT,
  prior_call_id TEXT, reasons TEXT NOT NULL, updated_event_id INTEGER NOT NULL,
  UNIQUE(channel_id, origin_message_id));
CREATE TABLE IF NOT EXISTS te_message_links(
  channel_id INTEGER NOT NULL, message_id INTEGER NOT NULL, call_id TEXT NOT NULL,
  PRIMARY KEY(channel_id, message_id));
CREATE TABLE IF NOT EXISTS te_actions(
  action_key TEXT PRIMARY KEY, call_id TEXT NOT NULL, call_revision INTEGER NOT NULL,
  action TEXT NOT NULL, event_id INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS te_state(
  key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS te_anomalies(
  anomaly_id INTEGER PRIMARY KEY, channel_id INTEGER NOT NULL, message_id INTEGER NOT NULL,
  kind TEXT NOT NULL, revision INTEGER NOT NULL, reason TEXT NOT NULL, detail TEXT);
"""


EXPIRY_EXPLICIT = "explicit"    # only a date written in the post
CORRECTION = "contract_correction"   # a direct reply to a call naming a different option
EXPIRY_NEAREST = "nearest"      # no date written: the nearest listed expiry, resolved at order time


@dataclass(frozen=True)
class TeacherPolicy:
    channel_id: int
    # Owner settings (18 Dec 2026): follow NIFTY and SENSEX; real posts carry
    # no expiry, so a missing one means the nearest; a complete call that
    # omits the word BUY is still a buy (the channel posts only buy calls).
    enabled_underlyings: frozenset[str] = frozenset({"NIFTY", "SENSEX"})
    expiry_rule: str = EXPIRY_NEAREST
    allow_implicit_buy: bool = True
    # 18 Dec, from 30 real posts: "Buy again" is an ordinary new call; it is
    # still held while a call on the same contract is open that day. A stop
    # written as a bare number alone on the last line is read as the stop.
    allow_reentry: bool = True
    accept_unlabeled_stop: bool = True
    max_signal_age_sec: float = 30.0
    max_clock_skew_sec: float = 5.0
    entry_window: tuple[time, time] | None = (time(9, 15), time(15, 30))  # None: any time (testing)
    allowed_authors: frozenset[str] | None = None   # None: the channel alone identifies the source
    repair_targets: bool = False                     # split one merged later target (TE_REPAIR_TARGETS)
    read_all: bool = False                           # read untidy calls too, not only the tidy ones (TE_READ_ALL)
    store_text: bool = False                         # keep only a hash unless told otherwise

    def __post_init__(self) -> None:
        if self.expiry_rule not in (EXPIRY_EXPLICIT, EXPIRY_NEAREST):
            raise ValueError(f"unknown expiry_rule {self.expiry_rule!r}")


@dataclass(frozen=True)
class ChannelEvent:
    channel_id: int
    message_id: int
    kind: str                      # "new" | "edit" | "delete"
    source_time: datetime          # post time; for an edit, the edit time
    receipt_time: datetime
    text: str = ""
    revision: int = 0              # 0 for the post; Telegram edit_date (epoch s) for an edit
    reply_to: int | None = None
    author: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in ("new", "edit", "delete"):
            raise ValueError(f"unknown event kind {self.kind!r}")
        for name in ("source_time", "receipt_time"):
            value = getattr(self, name)
            if not isinstance(value, datetime) or value.tzinfo is None:
                raise ValueError(f"{name} must be a timezone-aware datetime")
        if self.kind == "edit" and self.revision <= 0:
            raise ValueError("an edit needs a positive revision")
        if self.kind != "edit" and self.revision != 0:
            raise ValueError("only an edit carries a revision")


@dataclass(frozen=True)
class Outcome:
    status: str
    decision: str
    kind: str | None = None
    reasons: tuple[str, ...] = ()
    call_id: str | None = None
    action_created: bool = False
    parsed: ParsedMessage | None = field(default=None, compare=False)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _uniq(items) -> tuple[str, ...]:
    return tuple(dict.fromkeys(items))


class TeacherObserver:
    """Observe-only interpreter and ledger for one authorized channel."""

    def __init__(self, db_path: str, policy: TeacherPolicy) -> None:
        self.policy = policy
        self.conn = sqlite3.connect(db_path, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        if db_path != ":memory:":
            self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.executescript(SCHEMA)

    def close(self) -> None:
        self.conn.close()

    @contextmanager
    def _tx(self):
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            yield self.conn
        except BaseException:
            self.conn.execute("ROLLBACK")
            raise
        self.conn.execute("COMMIT")

    # ------------------------------------------------------------------ entry
    def process(self, ev: ChannelEvent) -> Outcome:
        if ev.channel_id != self.policy.channel_id:
            return Outcome(IGNORED_SOURCE, NO_ACTION, reasons=("unauthorized_source",))
        digest = _sha(ev.text)
        with self._tx() as db:
            seen = db.execute(
                "SELECT text_sha256 FROM te_events WHERE channel_id=? AND message_id=? AND kind=? AND revision=?",
                (ev.channel_id, ev.message_id, ev.kind, ev.revision)).fetchone()
            if seen is not None:
                if seen["text_sha256"] == digest:
                    return Outcome(DUPLICATE, NO_ACTION, reasons=("duplicate_delivery",))
                db.execute(
                    "INSERT INTO te_anomalies(channel_id,message_id,kind,revision,reason,detail) VALUES(?,?,?,?,?,?)",
                    (ev.channel_id, ev.message_id, ev.kind, ev.revision, "conflicting_redelivery", digest))
                return Outcome(CONFLICT, HOLD, reasons=("conflicting_redelivery",))
            event_id = db.execute(
                "INSERT INTO te_events(channel_id,message_id,kind,revision,reply_to,author,source_time,"
                "receipt_time,text_sha256,text) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (ev.channel_id, ev.message_id, ev.kind, ev.revision, ev.reply_to, ev.author,
                 ev.source_time.isoformat(), ev.receipt_time.isoformat(), digest,
                 ev.text if self.policy.store_text else None)).lastrowid
            if ev.kind == "delete":
                out = self._delete(db, ev)
            else:
                out = self._post_or_edit(db, ev, event_id)
            fields = json.dumps(out.parsed.to_dict() if out.parsed else {}, sort_keys=True)
            db.execute(
                "INSERT INTO te_interpretations(event_id,parser_version,kind,decision,reasons,call_id,fields)"
                " VALUES(?,?,?,?,?,?,?)",
                (event_id, out.parsed.parser_version if out.parsed else "-", out.kind or "-",
                 out.decision, json.dumps(list(out.reasons)), out.call_id, fields))
            if out.decision == ENTRY_CANDIDATE:
                rev = db.execute("SELECT revision FROM te_calls WHERE call_id=?", (out.call_id,)).fetchone()[0]
                key = f"observe_entry:{out.call_id}:r{rev}"
                created = db.execute(
                    "INSERT OR IGNORE INTO te_actions(action_key,call_id,call_revision,action,event_id)"
                    " VALUES(?,?,?,?,?)", (key, out.call_id, rev, "OBSERVE_ENTRY", event_id)).rowcount == 1
                out = Outcome(out.status, out.decision, out.kind, out.reasons, out.call_id, created, out.parsed)
            return out

    # -------------------------------------------------------------- handlers
    def _delete(self, db, ev: ChannelEvent) -> Outcome:
        call = self._origin_call(db, ev.message_id)
        if call is not None:
            db.execute("UPDATE te_calls SET status=? WHERE call_id=?", (CALL_SOURCE_DELETED, call["call_id"]))
            return Outcome(PROCESSED, NO_ACTION, "DELETE", ("deletion_is_not_exit",), call["call_id"])
        link = self._link_of(db, ev.message_id)
        return Outcome(PROCESSED, NO_ACTION, "DELETE", ("deleted_message",), link)

    def _post_or_edit(self, db, ev: ChannelEvent, event_id: int) -> Outcome:
        deleted = db.execute(
            "SELECT 1 FROM te_events WHERE channel_id=? AND message_id=? AND kind='delete'",
            (ev.channel_id, ev.message_id)).fetchone()
        if deleted:
            return Outcome(PROCESSED, NO_ACTION, None, ("message_deleted",))
        latest = db.execute(
            "SELECT MAX(revision) FROM te_events WHERE channel_id=? AND message_id=? "
            "AND kind IN ('new','edit') AND event_id<>?", (ev.channel_id, ev.message_id, event_id)).fetchone()[0]
        if latest is not None and ev.revision <= latest:
            return Outcome(PROCESSED, NO_ACTION, None, ("stale_revision",))
        if ev.kind == "edit":
            call = self._origin_call(db, ev.message_id)
            if call is not None:
                return self._edit_call(db, ev, event_id, call)
        return self._post(db, ev, event_id, via_edit=ev.kind == "edit")

    def _post(self, db, ev: ChannelEvent, event_id: int, via_edit: bool) -> Outcome:
        day = ev.source_time.astimezone(IST).date()
        parsed = parse_message(ev.text, day, repair_targets=self.policy.repair_targets, read_all=self.policy.read_all)
        corrected = self._corrects(db, ev, day)
        if corrected is not None:
            self._set_link(db, ev.message_id, corrected)
            return Outcome(PROCESSED, HOLD, parsed.kind, (CORRECTION,), corrected, parsed=parsed)
        if self._owner_ignores(parsed):
            call_id, _ = self._resolve_link(db, ev.reply_to, parsed.mentions, day)
            if call_id:
                self._set_link(db, ev.message_id, call_id)
            return Outcome(PROCESSED, NO_ACTION, parsed.kind, ("ignored_chatter",), call_id, parsed=parsed)
        if parsed.kind in ENTRY_KINDS:
            return self._entry(db, ev, event_id, parsed, day, via_edit)
        call_id, link_reasons = self._resolve_link(db, ev.reply_to, parsed.mentions, day)
        if call_id:
            self._set_link(db, ev.message_id, call_id)
        if parsed.kind in (UPDATE, NOISE):
            return Outcome(PROCESSED, NO_ACTION, parsed.kind, link_reasons, call_id, parsed=parsed)
        reasons = [*parsed.reasons, *([_HOLD_REASON[parsed.kind]] if parsed.kind in _HOLD_REASON else []),
                   *link_reasons]
        return Outcome(PROCESSED, HOLD, parsed.kind, _uniq(reasons), call_id, parsed=parsed)

    def _corrects(self, db, ev: ChannelEvent, day: date) -> str | None:
        """The call this direct reply corrects to another option. Recorded only: the trader asks an
        owner before anything changes, and the call's own row keeps what was posted."""
        call = self._origin_call(db, ev.reply_to) if ev.reply_to is not None else None
        if (call is None or call["status"] == CALL_SOURCE_DELETED or call["trading_day"] != day.isoformat()
                or call["underlying"] is None or call["strike"] is None):
            return None
        ref = corrected_contract(ev.text, call["underlying"], call["strike"], call["option_type"])
        return call["call_id"] if ref is not None else None

    def _admissible_reasons(self, parsed: ParsedMessage) -> list[str]:
        """Parser reasons after the owner's expiry and implicit-buy settings."""
        reasons = list(parsed.reasons)
        if self.policy.expiry_rule == EXPIRY_NEAREST:
            reasons = [r for r in reasons if r != "expiry_missing"]
        if parsed.implicit_buy and not self.policy.allow_implicit_buy:
            reasons.append("implicit_buy_not_allowed")
        if parsed.stop_unlabeled and not self.policy.accept_unlabeled_stop:
            reasons.append("stop_unlabeled_not_allowed")
        if parsed.kind == REENTRY and not self.policy.allow_reentry:
            reasons.append("reentry_not_allowed")
        return reasons

    @staticmethod
    def _owner_ignores(parsed: ParsedMessage) -> bool:
        """Owner rule (18 Dec): chatter such as "ALL TARGET DONE" or "Keep buying
        near 80" is ignored, not held. That is a buy word with no contract and no
        targets or stop, or trade words mixed only with unknown words and no
        instruction. A call-shaped post (targets or stop present) is still held."""
        if parsed.kind in ENTRY_KINDS:
            return (not parsed.has_contract and not parsed.targets and parsed.stop is None
                    and "contract_missing" in parsed.reasons)
        return parsed.kind == UNCLEAR and parsed.reasons == ("unrecognized_words",)

    def _entry(self, db, ev, event_id, parsed: ParsedMessage, day: date, via_edit: bool) -> Outcome:
        reasons = [*self._admissible_reasons(parsed), *self._gates(ev, parsed)]
        if via_edit:
            reasons.append("entry_via_edit")
        reply_call = self._link_of(db, ev.reply_to) if ev.reply_to is not None else None
        prior = None
        if parsed.kind == REENTRY:
            # Linked to the earlier call when one is identifiable; admitted like
            # a fresh call, under the same open-contract check below.
            prior, link_reasons = self._resolve_link(db, ev.reply_to, parsed.mentions, day)
            if "link_conflict" in link_reasons:
                reasons.append("link_conflict")
        elif reply_call is not None:
            prior = reply_call
            reasons.append("entry_replies_to_existing_call")
        if parsed.has_contract:
            same = [c["call_id"] for c in self._open_calls(db, day)
                    if ContractRef(parsed.underlying, parsed.strike, parsed.option_type).matches(
                        c["underlying"], c["strike"], c["option_type"])]
            if same:
                reasons.append("duplicate_contract_open")
            reasons = list(_uniq(reasons))
            call_id = f"{ev.channel_id}:{ev.message_id}"
            status = CALL_HELD if reasons else CALL_CANDIDATE
            db.execute(
                "INSERT INTO te_calls(call_id,channel_id,origin_message_id,trading_day,revision,status,"
                "qualifier,underlying,strike,option_type,expiry,expiry_rule,entry_low,entry_high,targets,stop,"
                "prior_call_id,reasons,updated_event_id) VALUES(?,?,?,?,1,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (call_id, ev.channel_id, ev.message_id, day.isoformat(), status, *self._call_values(parsed),
                 prior, json.dumps(reasons), event_id))
            self._set_link(db, ev.message_id, call_id)
        else:
            reasons = list(_uniq(reasons))
            call_id = prior
            if prior is not None:
                self._set_link(db, ev.message_id, prior)
        decision = HOLD if reasons else ENTRY_CANDIDATE
        return Outcome(PROCESSED, decision, parsed.kind, tuple(reasons), call_id, parsed=parsed)

    def _edit_call(self, db, ev, event_id, call) -> Outcome:
        day = date.fromisoformat(call["trading_day"])
        parsed = parse_message(ev.text, day, repair_targets=self.policy.repair_targets, read_all=self.policy.read_all)
        if parsed.kind in ENTRY_KINDS and self._call_values(parsed) == self._row_values(call):
            return Outcome(PROCESSED, NO_ACTION, parsed.kind, ("edit_no_change",), call["call_id"], parsed=parsed)
        reasons = ["edited_after_receipt"]
        if parsed.kind not in ENTRY_KINDS:
            reasons.append("entry_edited_to_non_entry")
        reasons = list(_uniq([*reasons, *self._admissible_reasons(parsed)]))
        if parsed.kind in ENTRY_KINDS and parsed.has_contract:
            db.execute(
                "UPDATE te_calls SET revision=revision+1,status=?,qualifier=?,underlying=?,strike=?,"
                "option_type=?,expiry=?,expiry_rule=?,entry_low=?,entry_high=?,targets=?,stop=?,reasons=?,"
                "updated_event_id=?"
                " WHERE call_id=?",
                (CALL_HELD, *self._call_values(parsed), json.dumps(reasons), event_id, call["call_id"]))
        else:
            db.execute("UPDATE te_calls SET revision=revision+1,status=?,reasons=?,updated_event_id=? WHERE call_id=?",
                       (CALL_HELD, json.dumps(reasons), event_id, call["call_id"]))
        return Outcome(PROCESSED, HOLD, parsed.kind, tuple(reasons), call["call_id"], parsed=parsed)

    # --------------------------------------------------------------- helpers
    def _gates(self, ev: ChannelEvent, parsed: ParsedMessage) -> list[str]:
        p, out = self.policy, []
        if p.allowed_authors is not None and ev.author not in p.allowed_authors:
            out.append("author_not_allowed")
        age = (ev.receipt_time - ev.source_time).total_seconds()
        if age > p.max_signal_age_sec:
            out.append("stale_signal")
        if age < -p.max_clock_skew_sec:
            out.append("clock_skew")
        local = ev.source_time.astimezone(IST).time()
        if p.entry_window is not None and not (p.entry_window[0] <= local <= p.entry_window[1]):
            out.append("outside_entry_window")
        if parsed.underlying is not None and parsed.underlying not in p.enabled_underlyings:
            out.append("underlying_not_enabled")
        return out

    def _call_values(self, parsed: ParsedMessage) -> tuple:
        if parsed.expiry is not None:
            rule = EXPIRY_EXPLICIT
        else:
            rule = EXPIRY_NEAREST if self.policy.expiry_rule == EXPIRY_NEAREST else None
        return (parsed.qualifier, parsed.underlying, parsed.strike, parsed.option_type,
                parsed.expiry.isoformat() if parsed.expiry else None, rule,
                None if parsed.entry_low is None else str(parsed.entry_low),
                None if parsed.entry_high is None else str(parsed.entry_high),
                json.dumps([str(t) for t in parsed.targets]),
                None if parsed.stop is None else str(parsed.stop))

    @staticmethod
    def _row_values(row) -> tuple:
        return (row["qualifier"], row["underlying"], row["strike"], row["option_type"], row["expiry"],
                row["expiry_rule"], row["entry_low"], row["entry_high"], row["targets"], row["stop"])

    def _origin_call(self, db, message_id: int):
        return db.execute("SELECT * FROM te_calls WHERE channel_id=? AND origin_message_id=?",
                          (self.policy.channel_id, message_id)).fetchone()

    def _link_of(self, db, message_id: int | None) -> str | None:
        if message_id is None:
            return None
        row = db.execute("SELECT call_id FROM te_message_links WHERE channel_id=? AND message_id=?",
                         (self.policy.channel_id, message_id)).fetchone()
        return row["call_id"] if row else None

    def _set_link(self, db, message_id: int, call_id: str) -> None:
        db.execute("INSERT OR REPLACE INTO te_message_links(channel_id,message_id,call_id) VALUES(?,?,?)",
                   (self.policy.channel_id, message_id, call_id))

    def _open_calls(self, db, day: date):
        return db.execute("SELECT * FROM te_calls WHERE channel_id=? AND trading_day=? AND status<>?",
                          (self.policy.channel_id, day.isoformat(), CALL_SOURCE_DELETED)).fetchall()

    def _resolve_link(self, db, reply_to, mentions, day: date) -> tuple[str | None, tuple[str, ...]]:
        """Reply link first, then a unique explicit contract match; else say why not."""
        reply_call = self._link_of(db, reply_to) if reply_to is not None else None
        if reply_call is not None:
            if mentions:
                row = db.execute("SELECT * FROM te_calls WHERE call_id=?", (reply_call,)).fetchone()
                if not all(m.matches(row["underlying"], row["strike"], row["option_type"]) for m in mentions):
                    return None, ("link_conflict",)
            return reply_call, ()
        if not mentions:
            return None, ("unlinked",)
        matched = {c["call_id"] for c in self._open_calls(db, day)
                   for m in mentions if m.matches(c["underlying"], c["strike"], c["option_type"])}
        if len(matched) == 1:
            return next(iter(matched)), ()
        return None, ("ambiguous_reference",) if matched else ("reference_unmatched",)

    # ----------------------------------------------------------------- state
    def get_state(self, key: str) -> str | None:
        row = self.conn.execute("SELECT value FROM te_state WHERE key=?", (key,)).fetchone()
        return row["value"] if row else None

    def set_state(self, key: str, value: str) -> None:
        self.conn.execute("INSERT OR REPLACE INTO te_state(key,value) VALUES(?,?)", (key, value))

    # ------------------------------------------------------------- reporting
    def actions(self) -> list[sqlite3.Row]:
        return self.conn.execute("SELECT * FROM te_actions ORDER BY event_id").fetchall()

    def call(self, call_id: str):
        return self.conn.execute("SELECT * FROM te_calls WHERE call_id=?", (call_id,)).fetchone()


# ------------------------------------------------------------------ replay CLI
def event_from_json(obj: dict) -> ChannelEvent:
    def ts(name):
        value = datetime.fromisoformat(obj[name])
        if value.tzinfo is None:
            raise ValueError(f"{name} needs a UTC offset: {obj[name]!r}")
        return value
    return ChannelEvent(
        channel_id=int(obj["channel_id"]), message_id=int(obj["message_id"]), kind=obj.get("kind", "new"),
        source_time=ts("source_time"), receipt_time=ts("receipt_time"), text=obj.get("text", ""),
        revision=int(obj.get("revision", 0)), reply_to=obj.get("reply_to"), author=obj.get("author"))


def replay(lines, observer: TeacherObserver, out=sys.stdout) -> dict:
    """Process JSONL events; score against an optional "expected_decision" label."""
    decisions, reasons = Counter(), Counter()
    scored = matched = false_entries = missed_entries = 0
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        obj = json.loads(line)
        res = observer.process(event_from_json(obj))
        decisions[res.decision] += 1
        reasons.update(res.reasons)
        expected = obj.get("expected_decision")
        mark = ""
        if expected is not None:
            scored += 1
            matched += expected == res.decision
            false_entries += res.decision == ENTRY_CANDIDATE and expected != ENTRY_CANDIDATE
            missed_entries += expected == ENTRY_CANDIDATE and res.decision != ENTRY_CANDIDATE
            mark = " ok" if expected == res.decision else f" EXPECTED {expected}"
        print(f"{n:>4} msg {obj['message_id']} {obj.get('kind', 'new'):<6} {res.status:<14} "
              f"{res.decision:<15} {res.kind or '-':<11} {res.call_id or '-':<14} "
              f"{','.join(res.reasons) or '-'}{mark}", file=out)
    summary = {"decisions": dict(decisions), "reasons": dict(reasons), "scored": scored,
               "matched": matched, "false_entries": false_entries, "missed_entries": missed_entries,
               "entry_actions": len(observer.actions())}
    print(json.dumps(summary, indent=2, sort_keys=True), file=out)
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Teacher Execution observe-only replay")
    sub = ap.add_subparsers(dest="cmd", required=True)
    rp = sub.add_parser("replay")
    rp.add_argument("events", help="JSONL file of channel events")
    rp.add_argument("--channel-id", type=int, required=True)
    rp.add_argument("--db", default=":memory:")
    rp.add_argument("--underlyings", default="NIFTY", help="comma-separated enabled underlyings")
    rp.add_argument("--max-age", type=float, default=30.0, help="max signal age in seconds")
    args = ap.parse_args(argv)
    policy = TeacherPolicy(channel_id=args.channel_id, max_signal_age_sec=args.max_age,
                           enabled_underlyings=frozenset(u.strip().upper() for u in args.underlyings.split(",")))
    observer = TeacherObserver(args.db, policy)
    try:
        with open(args.events, encoding="utf-8") as fh:
            summary = replay(fh, observer)
    finally:
        observer.close()
    return 1 if summary["false_entries"] else 0


if __name__ == "__main__":
    sys.exit(main())

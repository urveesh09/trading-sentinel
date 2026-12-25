"""Teacher Execution phase 2: parser and observe-only ledger.

All messages here are invented fixtures shaped like the patterns recorded in
docs/teacher-execution/README.md; none is channel content.
"""
import ast
import io
import json
import os
from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

import teacher_observer as to
from teacher_parser import (
    CANCEL, ENTRY, EXIT, NOISE, REENTRY, STOP_CHANGE, UNCLEAR, UPDATE, parse_message,
)

DAY = date(2026, 12, 18)          # a Friday
CH = -1001234567890
D = Decimal


def parse(text, day=DAY):
    return parse_message(text, day)


# ============================================================ parser: entries
FULL = "BUY FRESH NIFTY 24500 CE 23 DEC FROM 80//85 TARGET 95/110/130+ SL 65"


def test_full_fresh_call_reads_every_field():
    r = parse(FULL)
    assert r.kind == ENTRY and r.reasons == () and r.complete
    assert (r.qualifier, r.underlying, r.strike, r.option_type) == ("FRESH", "NIFTY", 24500, "CE")
    assert r.expiry == date(2026, 12, 23)
    assert (r.entry_low, r.entry_high) == (D("80"), D("85"))
    assert r.targets == (D("95"), D("110"), D("130")) and r.targets_open == (False, False, True)
    assert r.stop == D("65")


@pytest.mark.parametrize("text", [
    "🔥🔥 𝗕𝗨𝗬 𝗙𝗥𝗘𝗦𝗛 NIFTY 24500 CE 23 DEC FROM 80//85 TARGET 95/110/130+ SL 65 🚀",
    "*BUY FRESH* nifty 24500ce 23-Dec from 80 // 85\nTarget: 95 / 110 / 130+\nStop loss - 65",
    "buy fresh NIFTY50 24500 CE\n23rd December\nfrom ₹80–85\ntgt 95, 110, 130+\nS.L 65",
    "BUY FRESH NIFTY 24500 CALL DEC 23 FROM 80 TO 85 TARGETS 95 110 130+ STOPLOSS 65",
])
def test_formatting_variants_give_identical_fields(text):
    base, r = parse(FULL), parse(text)
    assert r.reasons == ()
    assert r.to_dict() | {"mentions": None} == base.to_dict() | {"mentions": None}


def test_glued_tokens_and_single_price():
    r = parse("BUY NIFTY24500PE@80 TGT 95-110 SL:65 EXP 23DEC")
    assert r.complete and r.option_type == "PE"
    assert (r.entry_low, r.entry_high, r.targets, r.stop) == (D(80), D(80), (D(95), D(110)), D(65))


def test_zero_hero_single_digit_premiums():
    r = parse("Buy nifty 24500 ce @ 4-5\nTarget 8/12/20\nSL 2\n23 Dec")
    assert r.complete
    assert (r.entry_low, r.entry_high, r.targets, r.stop) == (D(4), D(5), (D(8), D(12), D(20)), D(2))


def test_decimal_premiums():
    r = parse("BUY NIFTY 24500 CE 23 DEC @ 3.5-4.25 TARGET 6.5/9 SL 1.8")
    assert r.complete and r.entry_low == D("3.5") and r.targets[0] == D("6.5") and r.stop == D("1.8")


def test_labeled_targets():
    r = parse("BUY NIFTY 24500 CE 23 DEC @80 T1 95 T2 110 T3 130 SL 65")
    assert r.complete and r.targets == (D(95), D(110), D(130))


def test_expiry_before_contract_and_loose_underlying():
    r = parse("BUY NIFTY 23 DEC 24500 CE @ 80 TARGET 95 SL 65")
    assert r.complete and r.underlying == "NIFTY" and r.expiry == date(2026, 12, 23)


def test_expiry_with_year_and_rollover():
    assert parse("BUY NIFTY 24500 CE 23 DEC 2026 @80 TARGET 95 SL 65").complete
    r = parse("BUY NIFTY 24500 CE 6 JAN @80 TARGET 95 SL 65")
    assert r.complete and r.expiry == date(2027, 1, 6)


@pytest.mark.parametrize("text,reason", [
    ("BUY NIFTY 24500 CE @80 TARGET 95 SL 65", "expiry_missing"),
    ("BUY NIFTY 24500 CE 17 DEC @80 TARGET 95 SL 65", "expiry_in_past"),
    ("BUY NIFTY 24500 CE 31 FEB @80 TARGET 95 SL 65", "expiry_invalid"),
    ("BUY NIFTY 24500 CE 23 DEC 2025 @80 TARGET 95 SL 65", "expiry_in_past"),
    ("BUY NIFTY 24500 CE 23 DEC 30 DEC @80 TARGET 95 SL 65", "expiry_conflict"),
    ("BUY NIFTY 24500 CE WEEKLY EXPIRY @80 TARGET 95 SL 65", "expiry_unparsed"),
    ("BUY NIFTY 24500 CE EXP 23/12 @80 TARGET 95 SL 65", "expiry_unparsed"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 110 130", "stop_missing"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 SL", "stop_missing"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 65 SL 60", "stop_conflict"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 82", "stop_not_below_entry"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 65 CLOSING BASIS", "unrecognized_words"),
    ("BUY NIFTY 24500 CE 23 DEC @80 SL 65", "targets_missing"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 110 95 SL 65", "targets_not_increasing"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 78 95 SL 65", "target_not_above_entry"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 1 95 SL 65", "target_not_above_entry"),
    ("BUY NIFTY 24500 CE 23 DEC @60 TARGET 95 SL 65", "stop_not_below_entry"),
    ("BUY NIFTY 24500 CE 23 DEC @80 T2 95 T1 110 SL 65", "target_labels_inconsistent"),
    ("BUY NIFTY 24500 CE 23 DEC TARGET 95 SL 65", "price_missing"),
    ("BUY NIFTY 24500 CE 23 DEC @80/85/90 TARGET 95 SL 65", "price_conflict"),
    ("BUY NIFTY 24500 CE 23 DEC 80 @ 85 TARGET 95 SL 65", "price_conflict"),
    ("BUY NIFTY 24500 CE 23 DEC @85-80 TARGET 95 SL 65", "price_range_inverted"),
    ("BUY NIFTY 24500 CE 23 DEC ABOVE 80 TARGET 95 SL 65", "price_semantics_unsupported"),
    ("BUY NIFTY 24500 CE 23 DEC @ CMP TARGET 95 SL 65", "price_missing"),
    ("BUY NIFTY 24500 CE 23 DEC @80+ TARGET 95 SL 65", "price_qualifier_unsupported"),
    ("BUY NIFTY 24525 CE 23 DEC @80 TARGET 95 SL 65", "strike_step_invalid"),
    ("BUY NIFTY 24500 CE 24600 CE 23 DEC @80 TARGET 95 SL 65", "contract_conflict"),
    ("BUY NIFTY 24500 CE PE 23 DEC @80 TARGET 95 SL 65", "extra_option_type"),
    ("BUY 24500 CE 23 DEC @80 TARGET 95 SL 65", "underlying_missing"),
    ("BUY NIFTY 24500 CE SENSEX 23 DEC @80 TARGET 95 SL 65", "underlying_conflict"),
    ("BUY NIFTY CE 23 DEC @80 TARGET 95 SL 65", "contract_incomplete"),
    ("BUY NIFTY 23 DEC @80 TARGET 95 SL 65", "contract_missing"),
    ("BUY FRESH AGAIN NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 65", "qualifier_conflict"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 65\nBUY NIFTY 24600 CE", "multiple_buy"),
    ("1) BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 65", "unplaced_numbers"),
    ("BUY 2 LOTS NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 65", "unrecognized_words"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 65 नमस्ते", "unrecognized_words"),
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 65 100%", "unrecognized_words"),
    ("Buy Nifty 25900 ce @100\nTarget 110127+\nSl 84", "target_implausible"),     # missing comma
    ("BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 805 SL 65", "target_implausible"),
    ("BUY NIFTY 24500 CE 23 DEC @8000 TARGET 9000 SL 6500", "price_implausible"),
])
def test_incomplete_or_inconsistent_calls_are_held(text, reason):
    r = parse(text)
    assert r.kind in (ENTRY, REENTRY)
    assert reason in r.reasons, r.reasons
    assert not r.complete


def test_bare_stop_alone_on_its_own_line_is_read_as_the_stop():
    r = parse("Buy Nifty 25850 ce @80\n\nTarget 90,105+\n65")
    assert r.complete is False and r.reasons == ("expiry_missing",)
    assert (r.stop, r.stop_unlabeled, r.targets, r.targets_open) == (D(65), True, (D(90), D(105)), (False, True))


@pytest.mark.parametrize("text", [
    "BUY NIFTY 24500 CE 23 DEC @ 80 TARGET 95/110/130 65",           # same line as the targets
    "BUY NIFTY 24500 CE 23 DEC @ 80 TARGET 95/110/130\n65 ONLY",      # not alone on its line
    "BUY NIFTY 24500 CE 23 DEC @ 80 TARGET 95/110/130\n65+",          # carries a plus
    "BUY NIFTY 24500 CE 23 DEC @ 80 TARGET 95/110/130\n65\nSL 60",    # an SL keyword exists too
])
def test_bare_number_elsewhere_stays_ambiguous(text):
    r = parse(text)
    assert not r.complete and not r.stop_unlabeled
    assert "stop_ambiguous_unlabeled" in r.reasons, r.reasons


def test_bare_number_above_entry_is_a_target_not_a_stop():
    r = parse("BUY NIFTY 24500 CE 23 DEC @ 80 TARGET 95/110\n130\nSL 65")
    assert r.complete and r.targets == (D(95), D(110), D(130)) and r.stop == D(65)


def test_channel_tip_card_reads_tag_as_expiry():
    r = parse("📊#ZEROHERO #22_DEC....\n\nNIFTY 25900 CE FROM 40//45\n\nTARGET - 55 65 75\n\nSL - 25\n\n📊📊📊📊",
              day=date(2026, 12, 21))
    assert r.complete and r.implicit_buy and r.expiry == date(2026, 12, 22)
    assert (r.entry_low, r.entry_high, r.targets, r.stop) == (D(40), D(45), (D(55), D(65), D(75)), D(25))
    r = parse("#zero #hero\n\nBuy Sensex 83700 call option @55\n\nTarget: 75, 95, 115+\nStop Loss: 25")
    assert r.reasons == ("expiry_missing",)


def test_buy_again_is_reentry():
    r = parse("BUY AGAIN NIFTY 24500 CE 23 DEC @ 70 TARGET 95 SL 60")
    assert r.kind == REENTRY and r.qualifier == "AGAIN" and r.reasons == ()
    assert parse("Re-entry NIFTY 24500 CE 23 DEC buy @70 TARGET 95 SL 60").kind == REENTRY
    bare = parse("BUY AGAIN")
    assert bare.kind == REENTRY and "contract_missing" in bare.reasons


# ======================================================= parser: non-entries
@pytest.mark.parametrize("text,kind", [
    ("110+ ✅", UPDATE),
    ("95++ 🔥🔥", UPDATE),
    ("24500 CE 130 DONE", UPDATE),
    ("TARGET 1 DONE ✅", UPDATE),
    ("NIFTY 24500 CE 120 RUNNING 🚀", UPDATE),
    ("Good morning traders", NOISE),
    ("🔥🔥🔥", NOISE),
    ("Join @ 9 AM", NOISE),
    ("Superb profits today team", NOISE),
    ("EXIT 24500 CE", EXIT),
    ("BOOK PROFIT NOW", EXIT),
    ("Square off all positions", EXIT),
    ("SELL 24500 CE NOW", EXIT),
    ("SL HIT", EXIT),
    ("Stop loss triggered", EXIT),
    ("110 booked ✅", EXIT),
    ("TRAIL SL TO COST", STOP_CHANGE),
    ("SL 70 NOW", STOP_CHANGE),
    ("Stop loss 75", STOP_CHANGE),
    ("AVOID", CANCEL),
    ("Cancel 24500 CE", CANCEL),
    ("DON'T BUY NIFTY 24500 CE", UNCLEAR),
    ("Do not buy now", UNCLEAR),
    ("BUY NIFTY 24500 CE AND EXIT 24400 CE", UNCLEAR),
    ("HOLD", UNCLEAR),
    ("NIFTY 24500 CE TARGET 95 SL 65", UNCLEAR),           # no introduced price
    ("TARGET 95 SL 65", UNCLEAR),                          # no contract
    ("NIFTY 24500 CE @ 80 TARGET 95 SL 65 TRAIL", UNCLEAR),
    ("24500 CE looking strong", UNCLEAR),
])
def test_non_entries_are_classified(text, kind):
    r = parse(text)
    assert r.kind == kind, (r.kind, r.reasons)
    assert not r.complete


# Invented posts with the shapes seen in the owner's real samples (texts.txt, 18 Dec).
REAL_SHAPES = [
    ("NIFTY 25650 CE FROM 90//100\n\nTARGET - 120 150 170 190\n\nSL-55",
     dict(underlying="NIFTY", strike=25650, option_type="CE", entry_low=D(90), entry_high=D(100),
          targets=(D(120), D(150), D(170), D(190)), stop=D(55), implicit_buy=True)),
    ("Buy fresh Nifty 25800 ce @75\n\nTarget 88,99+\nSL 60",
     dict(underlying="NIFTY", strike=25800, option_type="CE", entry_low=D(75), entry_high=D(75),
          targets=(D(88), D(99)), targets_open=(False, True), stop=D(60), qualifier="FRESH")),
    ("Buy Sensex 83700 call option @55\n\nTarget: 75, 95, 115+\nStop Loss: 25",
     dict(underlying="SENSEX", strike=83700, option_type="CE", entry_low=D(55), entry_high=D(55),
          targets=(D(75), D(95), D(115)), stop=D(25))),
]


@pytest.mark.parametrize("text,expected", REAL_SHAPES)
def test_real_post_shapes_read_exactly(text, expected):
    r = parse(text)
    assert r.kind == ENTRY and r.reasons == ("expiry_missing",) and r.expiry is None
    for key, value in expected.items():
        assert getattr(r, key) == value, key


def test_implicit_buy_needs_contract_price_targets_and_stop():
    assert parse("NIFTY 25650 CE FROM 90//100 TARGET 120 SL 55").implicit_buy
    assert not parse("BUY NIFTY 25650 CE @ 90 TARGET 120 SL 55").implicit_buy
    for text in ("NIFTY 25650 CE 90 TARGET 120 SL 55",       # price not introduced
                 "NIFTY 25650 CE @ 90 TARGET 120",            # no stop: not a call shape
                 "NIFTY 25650 CE @ 90 SL 55"):                # no targets
        assert not parse(text).complete


def test_mentions_carry_the_contract_for_linking():
    r = parse("NIFTY 24500 CE 130 DONE")
    assert [(m.underlying, m.strike, m.option_type) for m in r.mentions] == [("NIFTY", 24500, "CE")]
    r = parse("24600 PE 50+")
    assert [(m.underlying, m.strike, m.option_type) for m in r.mentions] == [(None, 24600, "PE")]


def test_parser_is_deterministic():
    assert parse(FULL) == parse(FULL)


# ============================================================ observer tools
T0 = datetime(2026, 12, 18, 10, 0, 0, tzinfo=to.IST)


def ev(mid, text="", kind="new", at=0, delay=1.0, reply_to=None, revision=0, author=None, channel=CH):
    source = T0 + timedelta(seconds=at)
    return to.ChannelEvent(channel_id=channel, message_id=mid, kind=kind, source_time=source,
                           receipt_time=source + timedelta(seconds=delay), text=text,
                           revision=revision, reply_to=reply_to, author=author)


def entry(strike=24500, opt="CE", price="80", extra=""):
    return f"BUY FRESH NIFTY {strike} {opt} 23 DEC @ {price} TARGET 95/110/130 SL 65 {extra}".strip()


@pytest.fixture
def obs(tmp_path):
    o = to.TeacherObserver(str(tmp_path / "te.db"), to.TeacherPolicy(channel_id=CH))
    yield o
    o.close()


def n_actions(o):
    return len(o.actions())


# ============================================================ observer tests
def test_complete_entry_creates_exactly_one_observe_action(obs):
    r = obs.process(ev(1, entry()))
    assert (r.status, r.decision, r.call_id, r.action_created) == (
        to.PROCESSED, to.ENTRY_CANDIDATE, f"{CH}:1", True)
    assert obs.call(r.call_id)["status"] == to.CALL_CANDIDATE
    assert n_actions(obs) == 1


def test_redelivery_is_a_no_op(obs):
    obs.process(ev(1, entry()))
    r = obs.process(ev(1, entry(), delay=5))
    assert (r.status, r.decision, r.action_created) == (to.DUPLICATE, to.NO_ACTION, False)
    assert n_actions(obs) == 1
    assert obs.conn.execute("SELECT COUNT(*) FROM te_events").fetchone()[0] == 1


def test_same_id_different_text_is_a_conflict(obs):
    obs.process(ev(1, entry()))
    r = obs.process(ev(1, entry(price="90")))
    assert (r.status, r.decision) == (to.CONFLICT, to.HOLD)
    assert obs.conn.execute("SELECT reason FROM te_anomalies").fetchone()[0] == "conflicting_redelivery"
    assert n_actions(obs) == 1


COMMENTARY = ["110+ ✅", "95++ 🔥", "24500 CE 130 DONE", "Good morning", "🔥🔥", "EXIT 24500 CE",
              "SL HIT", "TRAIL SL TO COST", "AVOID", "HOLD", "Book profit", "Join @ 9 AM",
              "NIFTY 24500 CE TARGET 95 SL 65", "DON'T BUY NIFTY 24500 CE 23 DEC @80 TARGET 95 SL 65",
              "TARGET 95 SL 65", "Nifty looks strong above 24500"]


def test_commentary_never_creates_an_entry(obs):
    for i, text in enumerate(COMMENTARY, 1):
        r = obs.process(ev(i, text, at=i))
        assert r.decision != to.ENTRY_CANDIDATE, text
    assert n_actions(obs) == 0
    assert obs.conn.execute("SELECT COUNT(*) FROM te_calls").fetchone()[0] == 0


def test_updates_link_by_reply_then_unique_contract(obs):
    a = obs.process(ev(1, entry(24500), at=0)).call_id
    b = obs.process(ev(2, entry(24600), at=60)).call_id
    assert n_actions(obs) == 2
    r = obs.process(ev(3, "110+", at=90, reply_to=1))           # reply to A
    assert (r.kind, r.decision, r.call_id) == (UPDATE, to.NO_ACTION, a)
    r = obs.process(ev(4, "🔥", at=91, reply_to=3))             # reply to the reply: still A
    assert r.call_id == a
    r = obs.process(ev(5, "24600 CE 95 DONE", at=92))          # explicit contract: B
    assert r.call_id == b
    r = obs.process(ev(6, "120+", at=93))                       # bare number: no link
    assert (r.call_id, r.reasons) == (None, ("unlinked",))
    r = obs.process(ev(7, "24600 CE 110 DONE", at=94, reply_to=1))  # reply A, text B
    assert (r.call_id, r.reasons) == (None, ("link_conflict",))
    assert n_actions(obs) == 2


def test_exit_and_stop_change_are_held_and_linked(obs):
    a = obs.process(ev(1, entry())).call_id
    r = obs.process(ev(2, "EXIT NOW", at=30, reply_to=1))
    assert (r.kind, r.decision, r.call_id) == (EXIT, to.HOLD, a)
    assert "exit_instruction_unsupported" in r.reasons
    r = obs.process(ev(3, "SL 75", at=40, reply_to=1))
    assert (r.kind, r.decision, r.call_id) == (STOP_CHANGE, to.HOLD, a)
    r = obs.process(ev(4, "EXIT NOW", at=50))
    assert (r.decision, r.call_id) == (to.HOLD, None) and "unlinked" in r.reasons
    assert n_actions(obs) == 1


def test_ambiguous_reference_is_held(obs):
    obs.process(ev(1, entry(24500)))
    obs.process(ev(2, entry(24500, price="70"), at=60))   # second open call, same contract
    r = obs.process(ev(3, "EXIT 24500 CE", at=90))
    assert r.call_id is None and "ambiguous_reference" in r.reasons


def test_second_call_on_open_contract_is_held(obs):
    obs.process(ev(1, entry()))
    r = obs.process(ev(2, entry(price="70"), at=60))
    assert r.decision == to.HOLD and "duplicate_contract_open" in r.reasons
    assert obs.call(r.call_id)["status"] == to.CALL_HELD
    assert n_actions(obs) == 1


def test_reentry_while_same_contract_open_is_held_and_linked(obs):
    a = obs.process(ev(1, entry())).call_id
    r = obs.process(ev(2, "BUY AGAIN NIFTY 24500 CE 23 DEC @ 70 TARGET 95 SL 60", at=600))
    assert (r.kind, r.decision) == (REENTRY, to.HOLD)
    assert "duplicate_contract_open" in r.reasons
    assert obs.call(r.call_id)["prior_call_id"] == a
    r = obs.process(ev(3, "BUY AGAIN", at=700, reply_to=1))
    assert (r.decision, r.call_id, r.reasons) == (to.NO_ACTION, a, ("ignored_chatter",))
    r = obs.process(ev(4, "BUY AGAIN", at=800))
    assert (r.decision, r.reasons) == (to.NO_ACTION, ("ignored_chatter",))
    assert n_actions(obs) == 1


@pytest.mark.parametrize("text", ["Keep buying near 80", "ALL TARGET DONE", "24500 CE looking strong",
                                  "Buy more on dips"])
def test_owner_ignored_chatter(obs, text):
    obs.process(ev(1, entry()))
    r = obs.process(ev(2, text, at=30, reply_to=1))
    assert (r.decision, r.reasons) == (to.NO_ACTION, ("ignored_chatter",))
    assert n_actions(obs) == 1


@pytest.mark.parametrize("text,reason", [
    ("Buy Nifty 25900 @80 Target 90,105 Sl 65", "contract_missing"),      # call-shaped: still held
    ("EXIT 24500 CE", "exit_instruction_unsupported"),
    ("DON'T BUY NIFTY 24500 CE", "mixed_instruction"),
])
def test_call_shaped_or_instruction_posts_are_still_held(obs, text, reason):
    r = obs.process(ev(1, text))
    assert r.decision == to.HOLD and reason in r.reasons


def test_reentry_with_no_open_call_is_admitted(obs):
    r = obs.process(ev(1, "Buy again Nifty 25950 ce @20/25\n\nTarget 33,40,60,70+\nSl 7"))
    assert (r.kind, r.decision, r.reasons) == (REENTRY, to.ENTRY_CANDIDATE, ())
    obs.process(ev(2, entry(24500), at=5))
    r = obs.process(ev(3, "BUY AGAIN NIFTY 24600 CE @ 70 TARGET 95 SL 60", at=10, reply_to=2))
    assert r.decision == to.HOLD and "link_conflict" in r.reasons      # replies to a different contract


def test_reentry_and_unlabeled_stop_switches(tmp_path):
    p = to.TeacherPolicy(channel_id=CH, allow_reentry=False, accept_unlabeled_stop=False)
    o = to.TeacherObserver(str(tmp_path / "r.db"), p)
    try:
        assert "reentry_not_allowed" in o.process(ev(1, "BUY AGAIN NIFTY 24500 CE @ 70 TARGET 95 SL 60")).reasons
        assert "stop_unlabeled_not_allowed" in o.process(
            ev(2, "Buy Nifty 25850 ce @80\nTarget 90,105+\n65", at=5)).reasons
        assert len(o.actions()) == 0
    finally:
        o.close()


def test_fresh_call_replying_to_a_call_is_held(obs):
    obs.process(ev(1, entry(24500)))
    r = obs.process(ev(2, entry(24600), at=60, reply_to=1))
    assert "entry_replies_to_existing_call" in r.reasons and r.decision == to.HOLD


def test_edits(obs):
    a = obs.process(ev(1, entry())).call_id
    r = obs.process(ev(1, entry(), kind="edit", at=5, revision=1001))
    assert (r.decision, r.reasons) == (to.NO_ACTION, ("edit_no_change",))
    r = obs.process(ev(1, entry(price="78"), kind="edit", at=10, revision=1002))
    assert (r.decision, r.call_id) == (to.HOLD, a) and "edited_after_receipt" in r.reasons
    row = obs.call(a)
    assert (row["revision"], row["status"], row["entry_low"]) == (2, to.CALL_HELD, "78")
    r = obs.process(ev(1, entry(price="99"), kind="edit", at=11, revision=1001 - 1))   # older
    assert r.reasons == ("stale_revision",)
    r = obs.process(ev(1, "Good luck", kind="edit", at=12, revision=1003))
    assert "entry_edited_to_non_entry" in r.reasons and obs.call(a)["entry_low"] == "78"
    assert n_actions(obs) == 1


def test_comment_edited_into_a_call_is_held(obs):
    obs.process(ev(1, "Get ready"))
    r = obs.process(ev(1, entry(), kind="edit", at=5, revision=1001))
    assert r.decision == to.HOLD and "entry_via_edit" in r.reasons
    assert n_actions(obs) == 0


def test_edit_before_post_then_late_post_is_stale(obs):
    r = obs.process(ev(1, entry(), kind="edit", at=5, revision=1001))
    assert "entry_via_edit" in r.reasons
    r = obs.process(ev(1, entry(), kind="new", at=0, delay=6))
    assert r.reasons == ("stale_revision",)
    assert n_actions(obs) == 0


def test_delete_is_not_an_exit(obs):
    a = obs.process(ev(1, entry())).call_id
    r = obs.process(ev(1, kind="delete", at=30))
    assert (r.decision, r.reasons, r.call_id) == (to.NO_ACTION, ("deletion_is_not_exit",), a)
    assert obs.call(a)["status"] == to.CALL_SOURCE_DELETED
    r = obs.process(ev(1, entry(price="70"), kind="edit", at=40, revision=2000))
    assert r.reasons == ("message_deleted",)
    # a deleted call no longer matches by contract, so a new call is not a duplicate
    assert obs.process(ev(2, entry(), at=60)).decision == to.ENTRY_CANDIDATE


@pytest.mark.parametrize("kwargs,reason", [
    (dict(delay=31), "stale_signal"),
    (dict(delay=-6), "clock_skew"),
    (dict(at=-3600), "outside_entry_window"),          # 09:00 IST
    (dict(at=6 * 3600), "outside_entry_window"),       # 16:00 IST
])
def test_entry_gates(obs, kwargs, reason):
    r = obs.process(ev(1, entry(), **kwargs))
    assert r.decision == to.HOLD and reason in r.reasons
    assert n_actions(obs) == 0


def test_window_edges_and_age_edge_are_admitted(obs):
    start = datetime(2026, 12, 18, 9, 15, tzinfo=to.IST)
    assert obs.process(ev(1, entry(), at=(start - T0).total_seconds(), delay=30)).decision == to.ENTRY_CANDIDATE


def test_disabled_underlying_is_held(obs):
    r = obs.process(ev(1, "BUY BANKNIFTY 52000 CE 23 DEC @ 80 TARGET 95 SL 65"))
    assert r.decision == to.HOLD and "underlying_not_enabled" in r.reasons
    assert obs.process(ev(2, "BUY SENSEX 80000 CE 23 DEC @ 80 TARGET 95 SL 65", at=5)).decision \
        == to.ENTRY_CANDIDATE


def test_owner_settings_admit_real_shapes_with_nearest_expiry(obs):
    for i, (text, _) in enumerate(REAL_SHAPES, 1):
        r = obs.process(ev(i, text, at=i))
        assert (r.decision, r.reasons) == (to.ENTRY_CANDIDATE, ()), (text, r.reasons)
        row = obs.call(r.call_id)
        assert (row["expiry"], row["expiry_rule"]) == (None, to.EXPIRY_NEAREST)
    assert n_actions(obs) == 3


def test_explicit_expiry_rule_and_implicit_buy_switch(tmp_path):
    strict = to.TeacherPolicy(channel_id=CH, expiry_rule=to.EXPIRY_EXPLICIT, allow_implicit_buy=False)
    o = to.TeacherObserver(str(tmp_path / "s.db"), strict)
    try:
        r = o.process(ev(1, REAL_SHAPES[0][0]))
        assert r.decision == to.HOLD
        assert {"expiry_missing", "implicit_buy_not_allowed"} <= set(r.reasons)
        r = o.process(ev(2, entry(24600), at=5))
        assert r.decision == to.ENTRY_CANDIDATE and o.call(r.call_id)["expiry_rule"] == to.EXPIRY_EXPLICIT
    finally:
        o.close()
    with pytest.raises(ValueError):
        to.TeacherPolicy(channel_id=CH, expiry_rule="monthly")


def test_any_time_policy_skips_only_the_window(tmp_path):
    o = to.TeacherObserver(str(tmp_path / "w.db"), to.TeacherPolicy(channel_id=CH, entry_window=None))
    try:
        assert o.process(ev(1, entry(), at=8 * 3600)).decision == to.ENTRY_CANDIDATE   # 18:00 IST
        assert "stale_signal" in o.process(ev(2, entry(24600), at=8 * 3600, delay=60)).reasons
    finally:
        o.close()


def test_author_allowlist(tmp_path):
    o = to.TeacherObserver(str(tmp_path / "a.db"),
                           to.TeacherPolicy(channel_id=CH, allowed_authors=frozenset({"Teacher"})))
    try:
        assert "author_not_allowed" in o.process(ev(1, entry(), author="Admin2")).reasons
        assert o.process(ev(2, entry(24600), author="Teacher", at=5)).decision == to.ENTRY_CANDIDATE
    finally:
        o.close()


def test_other_channel_is_ignored_and_not_stored(obs):
    r = obs.process(ev(1, entry(), channel=CH + 1))
    assert r.status == to.IGNORED_SOURCE
    assert obs.conn.execute("SELECT COUNT(*) FROM te_events").fetchone()[0] == 0


def test_text_is_not_stored_by_default(obs, tmp_path):
    obs.process(ev(1, entry()))
    assert obs.conn.execute("SELECT text FROM te_events").fetchone()[0] is None
    o = to.TeacherObserver(str(tmp_path / "t.db"), to.TeacherPolicy(channel_id=CH, store_text=True))
    try:
        o.process(ev(1, entry()))
        assert o.conn.execute("SELECT text FROM te_events").fetchone()[0] == entry()
    finally:
        o.close()


def test_event_validation():
    with pytest.raises(ValueError):
        to.ChannelEvent(CH, 1, "new", datetime(2026, 12, 18, 10), T0)
    with pytest.raises(ValueError):
        to.ChannelEvent(CH, 1, "edit", T0, T0)
    with pytest.raises(ValueError):
        to.ChannelEvent(CH, 1, "new", T0, T0, revision=5)
    with pytest.raises(ValueError):
        to.ChannelEvent(CH, 1, "pin", T0, T0)


def test_failed_processing_rolls_back(obs, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("crash mid-event")
    monkeypatch.setattr(obs, "_post_or_edit", boom)
    with pytest.raises(RuntimeError):
        obs.process(ev(1, entry()))
    assert obs.conn.execute("SELECT COUNT(*) FROM te_events").fetchone()[0] == 0
    monkeypatch.undo()
    assert obs.process(ev(1, entry())).action_created


# ===================================================== replay and restart
def stream():
    return [
        ev(1, entry(24500), at=0),
        ev(2, "Good morning", at=5),
        ev(3, "110+ ✅", at=30, reply_to=1),
        ev(4, entry(24600, price="70"), at=60),
        ev(5, "24600 CE 95 DONE", at=90),
        ev(1, entry(24500, price="78"), kind="edit", at=100, revision=5001),
        ev(6, "BUY AGAIN NIFTY 24500 CE 23 DEC @ 70 TARGET 95 SL 60", at=200),
        ev(7, "EXIT 24600 CE", at=300),
        ev(4, kind="delete", at=400),
        ev(8, entry(24700), at=500),
    ]


def snapshot(o):
    q = lambda sql: [tuple(r) for r in o.conn.execute(sql).fetchall()]
    return (q("SELECT channel_id,message_id,kind,revision,text_sha256 FROM te_events ORDER BY event_id"),
            q("SELECT kind,decision,reasons,call_id FROM te_interpretations ORDER BY event_id"),
            q("SELECT * FROM te_calls ORDER BY call_id"),
            q("SELECT * FROM te_message_links ORDER BY message_id"),
            q("SELECT action_key,call_id,call_revision,action FROM te_actions ORDER BY action_key"))


def test_restart_and_full_replay_give_the_same_ledger(tmp_path):
    policy = to.TeacherPolicy(channel_id=CH)
    one = to.TeacherObserver(str(tmp_path / "one.db"), policy)
    for e in stream():
        one.process(e)
    expected = snapshot(one)
    one.close()

    path = str(tmp_path / "two.db")
    two = to.TeacherObserver(path, policy)
    for e in stream()[:5]:
        two.process(e)
    two.close()                                   # restart mid-stream
    two = to.TeacherObserver(path, policy)
    statuses = [two.process(e).status for e in stream()]   # gap recovery replays everything
    assert statuses[:5] == [to.DUPLICATE] * 5
    assert snapshot(two) == expected
    keys = [a["action_key"] for a in two.actions()]
    assert keys == [f"observe_entry:{CH}:1:r1", f"observe_entry:{CH}:4:r1", f"observe_entry:{CH}:8:r1"]
    two.close()


def _jsonl(events, expected):
    for e, exp in zip(events, expected):
        yield json.dumps({
            "channel_id": e.channel_id, "message_id": e.message_id, "kind": e.kind,
            "source_time": e.source_time.isoformat(), "receipt_time": e.receipt_time.isoformat(),
            "text": e.text, "revision": e.revision, "reply_to": e.reply_to, "expected_decision": exp})


def test_replay_scores_against_labels(tmp_path):
    labels = ["ENTRY_CANDIDATE", "NO_ACTION", "NO_ACTION", "ENTRY_CANDIDATE", "NO_ACTION",
              "HOLD", "HOLD", "HOLD", "NO_ACTION", "ENTRY_CANDIDATE"]
    path = tmp_path / "events.jsonl"
    path.write_text("\n".join(_jsonl(stream(), labels)), encoding="utf-8")
    out = io.StringIO()
    o = to.TeacherObserver(":memory:", to.TeacherPolicy(channel_id=CH))
    with open(path, encoding="utf-8") as fh:
        summary = to.replay(fh, o, out=out)
    o.close()
    assert summary["scored"] == summary["matched"] == 10
    assert summary["false_entries"] == summary["missed_entries"] == 0
    assert summary["entry_actions"] == 3
    assert to.main(["replay", str(path), "--channel-id", str(CH)]) == 0


def test_replay_exit_code_flags_false_entries(tmp_path, capsys):
    path = tmp_path / "bad.jsonl"
    path.write_text("\n".join(_jsonl([ev(1, entry())], ["HOLD"])), encoding="utf-8")
    assert to.main(["replay", str(path), "--channel-id", str(CH)]) == 1


# ============================================================ telegram
import asyncio
import httpx
import teacher_telegram as tt

EPOCH = int(T0.timestamp())


def tg_msg(mid, text, chat=CH, at=0, reply_to=None, edit_date=None, sender=None, key=None):
    msg = {"message_id": mid, "date": EPOCH + at, "chat": {"id": chat, "type": "supergroup"},
           "text": text, "from": sender or {"id": 42, "is_bot": False, "first_name": "Owner"}}
    if reply_to:
        msg["reply_to_message"] = {"message_id": reply_to}
    if edit_date:
        msg["edit_date"] = edit_date
    return {key or ("edited_message" if edit_date else "message"): msg}


def test_update_to_event_shapes():
    rt = T0 + timedelta(seconds=1)
    e = tt.update_to_event({"update_id": 1, **tg_msg(5, "hi", reply_to=3)}, rt)
    assert (e.channel_id, e.message_id, e.kind, e.revision, e.reply_to, e.author) == (CH, 5, "new", 0, 3, "42")
    assert e.source_time == T0
    e = tt.update_to_event(tg_msg(5, "hi2", edit_date=EPOCH + 9), rt)
    assert (e.kind, e.revision, e.source_time) == ("edit", EPOCH + 9, T0 + timedelta(seconds=9))
    post = tg_msg(6, "", key="channel_post")
    post["channel_post"].pop("from")
    post["channel_post"].update(caption="photo caption", author_signature="Teacher")
    e = tt.update_to_event(post, rt)
    assert (e.text, e.author, e.kind) == ("photo caption", "Teacher", "new")
    assert tt.update_to_event(tg_msg(7, "x", sender={"id": 9, "is_bot": True}), rt) is None
    assert tt.update_to_event({"update_id": 2, "my_chat_member": {}}, rt) is None
    assert tt.update_to_event(tg_msg(8, "x", key="edited_message"), rt) is None   # edit without edit_date


def test_describe_messages():
    o = to.TeacherObserver(":memory:", to.TeacherPolicy(channel_id=CH))
    try:
        ok = tt.describe(o.process(ev(1, REAL_SHAPES[1][0])))
        assert ok.startswith("✅ WOULD ENTER") and "BUY NIFTY 25800 CE @ 75" in ok and "88 / 99+" in ok
        assert "SL 60" in ok and "expiry nearest" in ok
        held = tt.describe(o.process(ev(2, "BUY NIFTY 25900 CE @ 80 TARGET 95", at=5)))
        assert held.startswith("⏸ HELD") and "stop missing" in held
        assert tt.describe(o.process(ev(3, "110+", at=6, reply_to=1))) == "· ignored (update, linked to call 1)"
        assert tt.describe(o.process(ev(1, REAL_SHAPES[1][0]))) is None          # duplicate: silent
    finally:
        o.close()


class FakeBot:
    """Telegram Bot API stand-in behind httpx.MockTransport."""

    def __init__(self, batches):
        self.batches = list(batches)
        self.sent, self.offsets = [], []

    def handler(self, request):
        method = request.url.path.rsplit("/", 1)[-1]
        body = json.loads(request.content or b"{}")
        if method == "getUpdates":
            self.offsets.append(body.get("offset"))
            batch = self.batches.pop(0) if self.batches else []
            return httpx.Response(200, json={"ok": True, "result": batch})
        if method == "sendMessage":
            self.sent.append(body)
            return httpx.Response(200, json={"ok": True, "result": {"message_id": 999}})
        if method == "getMe":
            return httpx.Response(200, json={"ok": True, "result": {"username": "test_bot"}})
        return httpx.Response(404, json={"ok": False, "error_code": 404, "description": "nope"})


def _listener(bot, observer):
    client = httpx.AsyncClient(transport=httpx.MockTransport(bot.handler))
    return tt.Listener("123:SECRET", observer, client=client, poll_timeout=0)


def test_listener_end_to_end_with_restart(tmp_path, monkeypatch):
    now = {"t": T0}
    monkeypatch.setattr(tt, "datetime", type("D", (datetime,), {"now": staticmethod(lambda tz=None: now["t"])}))
    first = [
        {"update_id": 10, **tg_msg(1, REAL_SHAPES[1][0])},
        {"update_id": 11, **tg_msg(2, "Good morning", at=0)},
        {"update_id": 12, **tg_msg(3, "99+ ✅", reply_to=1)},
        {"update_id": 13, **tg_msg(4, "BUY NIFTY 25900 CE @80", chat=CH + 1)},  # other chat
    ]
    path = str(tmp_path / "tg.db")
    policy = to.TeacherPolicy(channel_id=CH)
    bot = FakeBot([first])
    o = to.TeacherObserver(path, policy)
    asyncio.run(_listener(bot, o).poll_once())
    assert o.get_state(tt.OFFSET_KEY) == "14"
    assert bot.offsets == [None]
    assert [s["reply_parameters"]["message_id"] for s in bot.sent] == [1, 2, 3]
    assert bot.sent[0]["text"].startswith("✅") and bot.sent[0]["chat_id"] == CH
    assert len(o.actions()) == 1
    o.close()

    # Restart; Telegram redelivers update 12 (offset lost in a crash) and a new edit
    bot2 = FakeBot([[{"update_id": 12, **tg_msg(3, "99+ ✅", reply_to=1)},
                     {"update_id": 14, **tg_msg(1, "Buy fresh Nifty 25800 ce @70\nTarget 88,99+\nSL 60",
                                                edit_date=EPOCH + 20)}]])
    o = to.TeacherObserver(path, policy)
    asyncio.run(_listener(bot2, o).poll_once())
    assert bot2.offsets == [14]
    assert len(bot2.sent) == 1 and bot2.sent[0]["text"].startswith("⏸ HELD")   # duplicate stays silent
    assert "edited after receipt" in bot2.sent[0]["text"]
    assert len(o.actions()) == 1 and o.get_state(tt.OFFSET_KEY) == "15"
    o.close()


def test_listener_errors_never_expose_the_token():
    def handler(request):
        raise httpx.ConnectError("boom", request=request)
    lst = tt.Listener("123:SECRET", observer=None, client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    with pytest.raises(tt.TelegramError) as info:
        asyncio.run(lst.call("getUpdates"))
    assert "SECRET" not in str(info.value) and info.value.__cause__ is None


def test_read_setting_from_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("TEACHER_TEST_KEY", raising=False)
    monkeypatch.setattr(tt, "ENGINE_DIR", tmp_path / "engine")
    (tmp_path / "engine").mkdir()
    (tmp_path / "engine" / ".env").write_text("# c\nOTHER=1\nTEACHER_TEST_KEY = \"abc\"\n", encoding="utf-8")
    assert tt.read_setting("TEACHER_TEST_KEY") == "abc"
    monkeypatch.setenv("TEACHER_TEST_KEY", "env")
    assert tt.read_setting("TEACHER_TEST_KEY") == "env"
    assert tt.read_setting("TEACHER_MISSING_KEY") is None


# ============================================================ partner account reader
from types import SimpleNamespace
import teacher_userclient as tu


def tl_msg(mid, text, at=0, edit_at=None, reply_to=None, post_author=None, sender_id=42, action=None):
    return SimpleNamespace(
        id=mid, message=text, date=(T0 + timedelta(seconds=at)).astimezone(to.timezone.utc),
        edit_date=None if edit_at is None else (T0 + timedelta(seconds=edit_at)).astimezone(to.timezone.utc),
        reply_to=SimpleNamespace(reply_to_msg_id=reply_to) if reply_to else None,
        post_author=post_author, sender_id=sender_id, action=action)


def test_telethon_message_to_event():
    rt = T0 + timedelta(seconds=1)
    e = tu.message_to_event(CH, tl_msg(5, "hi", reply_to=3), "new", rt)
    assert (e.message_id, e.kind, e.revision, e.reply_to, e.author, e.source_time) == (5, "new", 0, 3, "42", T0)
    e = tu.message_to_event(CH, tl_msg(5, "hi2", edit_at=9, post_author="Teacher"), "edit", rt)
    assert (e.kind, e.revision, e.author) == ("edit", int((T0 + timedelta(seconds=9)).timestamp()), "Teacher")
    assert tu.message_to_event(CH, tl_msg(6, "", action=object()), "new", rt) is None
    assert tu.message_to_event(CH, tl_msg(7, "x"), "edit", rt) is None
    naive = tl_msg(8, "x")
    naive.date = naive.date.replace(tzinfo=None)
    assert tu.message_to_event(CH, naive, "new", rt).source_time == T0


def test_watcher_reports_and_survives_notify_failure():
    o = to.TeacherObserver(":memory:", to.TeacherPolicy(channel_id=CH))
    sent = []

    async def notify(text):
        sent.append(text)
        if len(sent) == 2:
            raise RuntimeError("network down")
    w = tu.Watcher(o, notify)
    try:
        rt = T0 + timedelta(seconds=1)
        r = asyncio.run(w.handle(tu.message_to_event(CH, tl_msg(1, REAL_SHAPES[0][0]), "new", rt)))
        assert r.decision == to.ENTRY_CANDIDATE and sent[0].startswith(tu.NOTIFY_PREFIX)
        asyncio.run(w.handle(tu.message_to_event(CH, tl_msg(2, "120+"), "new", rt)))      # ignored: silent
        assert len(sent) == 1
        asyncio.run(w.handle(tu.message_to_event(CH, tl_msg(3, "BUY NIFTY 25900 CE @ 80", at=1), "new", rt)))
        assert len(sent) == 2                                                               # hold: notify raises
        asyncio.run(w.handle(tu.message_to_event(CH, tl_msg(1, REAL_SHAPES[0][0]), "new", rt)))  # dup
        asyncio.run(w.handle(tu.message_to_event(CH, tl_msg(4, "BUY NIFTY 26000 CE @ 80", at=2), "new", rt),
                             quiet=True))
        assert len(sent) == 2 and len(o.actions()) == 1
    finally:
        o.close()


def test_history_replay_judges_in_time_order_as_if_live():
    o = to.TeacherObserver(":memory:", to.TeacherPolicy(channel_id=CH))
    try:
        msgs = [tl_msg(3, "99+ ✅", at=60, reply_to=1),           # given out of order
                tl_msg(1, REAL_SHAPES[1][0], at=0),
                tl_msg(2, "Good morning", at=30),
                tl_msg(4, "", at=70, action=object()),            # service message: skipped
                tl_msg(5, REAL_SHAPES[1][0].replace("25800", "25900"), at=-3 * 3600)]   # 07:00 IST
        rows = tu.replay_history(o, CH, msgs)
        assert [e.message_id for _, e, _ in rows] == [5, 1, 2, 3]
        decisions = [r.decision for _, _, r in rows]
        assert decisions == [to.HOLD, to.ENTRY_CANDIDATE, to.NO_ACTION, to.NO_ACTION]
        assert "outside_entry_window" in rows[0][2].reasons
        report = tu.format_history(rows)
        assert report.startswith("4 messages: ENTRY_CANDIDATE 1, HOLD 1, NO_ACTION 2")
        assert "linked to call 1" in report and "TEXT: Buy fresh Nifty 25800 ce @75 / Target 88,99+ / SL 60" in report
    finally:
        o.close()


def test_single_instance_lock(tmp_path):
    session = tmp_path / "s" / "teacher_partner"
    with tu.single_instance(session):
        with pytest.raises(SystemExit):
            with tu.single_instance(session):
                pass
    with tu.single_instance(session):     # released after the first exits
        pass


def test_partner_reader_never_sends_into_the_watched_chat():
    src = open(os.path.join(os.path.dirname(__file__), "..", "teacher_userclient.py"), encoding="utf-8").read()
    for call in ("send_message", "forward_messages", "send_read_acknowledge", "send_file", "send_reaction",
                 ".reply(", ".respond(", "delete_messages", "edit_message"):
        assert call not in src, call


# ============================================================ boundaries
def test_wing_has_no_broker_imports():
    here = os.path.join(os.path.dirname(__file__), "..")
    std = {"__future__", "argparse", "hashlib", "json", "sqlite3", "sys", "collections", "logging", "os",
           "contextlib", "dataclasses", "datetime", "re", "unicodedata", "decimal", "asyncio", "pathlib"}
    allowed = {"teacher_parser.py": std,
               "teacher_observer.py": std | {"teacher_parser"},
               "teacher_telegram.py": std | {"teacher_parser", "teacher_observer", "httpx"},
               "teacher_calendar.py": {"__future__", "datetime", "typing"},              # dates only, so the reader may use it
               "teacher_userclient.py": std | {"teacher_observer", "teacher_telegram", "teacher_calendar", "httpx", "telethon",
                                               "msvcrt", "fcntl"}}
    for name, ok in allowed.items():
        tree = ast.parse(open(os.path.join(here, name), encoding="utf-8").read())
        mods = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        mods |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        assert mods <= ok, (name, mods - ok)

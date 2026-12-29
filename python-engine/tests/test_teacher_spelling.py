"""A misspelled "target" or "stop loss" (29 Dec 2026: "Targe", three calls held), and "price of", "target prices",
"or higher" (24 Dec). All posts here are invented in the shape of the real ones."""
from dataclasses import replace
from datetime import date, datetime, timezone
from decimal import Decimal as D

import pytest

import teacher_observer as to
import teacher_parser as tp
from teacher_parser import ENTRY, REENTRY, parse_message

DAY, CH = date(2026, 12, 29), -100123
POST = "Buy\xa0 fresh Nifty 25400 pe @100\n\nTarget 110,125+\nSl 85"
SLIPS = ["Targe", "Taget", "arget", "Tagret", "Tarrget", "Targett", "Terget", "Targrt", "TARGE", "Targest"]


def read(text, repair=True):
    return parse_message(text, DAY, repair_targets=repair)


def same(a, b):
    return replace(a, words_fixed=()) == replace(b, words_fixed=())


@pytest.mark.parametrize("word", SLIPS)
def test_a_target_one_letter_off_reads_as_the_right_word(word):
    r = read(POST.replace("Target", word))
    assert same(r, read(POST)) and r.reasons == ("expiry_missing",) and r.words_fixed == (word.upper(),)
    assert (r.kind, r.strike, r.option_type, r.entry_low, r.targets, r.stop) == (
        ENTRY, 25400, "PE", D(100), (D(110), D(125)), D(85))
    assert r.to_dict()["words_fixed"] == [word.upper()]


@pytest.mark.parametrize("text", [
    "NIFTY 25400 CE FROM 50\n\nTARGE - 60 70 80 90\n\nSL - 25",
    "Buy again Nifty 25400 ce @50\nTarge110,125+\nSl 35",
    "Buy Nifty 25400 ce @50\nTarge1 60 Targe2 70\nSl 35",
    "Buy Nifty 25400 ce @50\nTarge 60,70+\n35",
])
def test_every_shape_of_a_call(text):
    good = text.replace("Targe", "Target").replace("TARGE ", "TARGET ")
    r = read(text)
    assert r.words_fixed and same(r, read(good)) and r.reasons == ("expiry_missing",) and r.kind in (ENTRY, REENTRY)


@pytest.mark.parametrize("words", ["Stop los", "Stoplos", "Stop lose", "Stop-lss", "Stop  loos"])
def test_a_misspelled_stop_loss(words):
    r = read(POST.replace("Sl", words))
    assert r.words_fixed and same(r, read(POST)) and r.stop == D(85)


@pytest.mark.parametrize("text", [
    POST.replace("Target", "Tarde"), POST.replace("Target", "Trage"), POST.replace("Target", "Large"),   # two slips or another word
    POST.replace("Target", "Targe").replace("Nifty", "Nifti"),            # the index is never guessed
    POST.replace("Target", "Targe").replace("@100", ""),                  # nor a price
    POST.replace("Target", "Targe").replace("Sl 85", ""),                 # nor a stop
    POST.replace("Target", "Targe").replace("Sl 85", "Sl 105"),
    POST.replace("Target", "Targe").replace("110", "95"),
    POST.replace("Target", "Targe") + "\nrisky",
    POST.replace("Target", "Targe").replace("@100", "above 100"),
    POST.replace("Buy", "Avoid").replace("Target", "Targe"), POST.replace("Buy", "Buy or sell").replace("Target", "Targe"),
    "all targe done", "Targe 1 done", "Nifty 25400 pe targe 110 done", "trail stop los 95", "stop lost", "stop buying"])
def test_anything_that_is_not_then_a_full_call_is_read_as_before(text):
    assert read(text) == read(text, repair=False) and not read(text).words_fixed
    assert not read(text).complete and read(text).reasons != ("expiry_missing",)


def test_the_right_spelling_is_never_touched_and_the_switch_turns_it_off():
    for text in (POST, POST.replace("Target", "Targets"), POST.replace("Target", "tgt"), POST.replace("Sl", "Stop loss")):
        assert read(text) == read(text, repair=False) and not read(text).words_fixed
        assert "words_fixed" not in read(text).to_dict()
    assert "targets_missing" in read(POST.replace("Target", "Targe"), repair=False).reasons


def test_one_slip_is_one_slip():
    letters, word = "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "TARGET"
    near = {word[:i] + word[i + 1:] for i in range(6)} | {word[:i] + c + word[i:] for i in range(7) for c in letters}
    near |= {word[:i] + c + word[i + 1:] for i in range(6) for c in letters}
    near |= {word[:i] + word[i + 1] + word[i] + word[i + 2:] for i in range(5)}
    assert all(tp._one_slip(w, word) for w in near - {word}) and not tp._one_slip(word, word)
    twice = {w[:i] + "Q" + w[i + 1:] for w in list(near)[:80] for i in range(len(w))} - near
    assert twice and not any(tp._one_slip(w, word) for w in twice)


# ============================================================================= the wording of 24 December
def test_price_of_target_prices_or_higher():
    r = read("Buy Sensex 82600pe price of 230.\n\nTarget prices: 250, 300, 350 or higher.\nStop-loss: 190.")
    assert r.reasons == ("expiry_missing",) and (r.underlying, r.strike, r.option_type) == ("SENSEX", 82600, "PE")
    assert (r.entry_low, r.targets, r.targets_open, r.stop) == (D(230), (D(250), D(300), D(350)), (False, False, True), D(190))


@pytest.mark.parametrize("text,reason", [
    (POST.replace("@100", "@100 or higher"), "price_qualifier_unsupported"),
    (POST.replace("@100", "price of 100 or above"), "price_qualifier_unsupported"),
    (POST + " or more", "stop_qualifier_unsupported"),
    (POST.replace("@100", "@100 or 105"), "unrecognized_words"),
    ("Buy Nifty 25400 ce or 25400 pe @100\nTarget 110\nSl 85", "contract_conflict")])
def test_or_higher_behind_a_price_or_a_stop_is_still_held(text, reason):
    assert reason in read(text).reasons


# ============================================================================= through the reader
@pytest.mark.parametrize("on", [True, False])
def test_the_reader_admits_it_as_a_fresh_call(on):
    obs = to.TeacherObserver(":memory:", to.TeacherPolicy(channel_id=CH, repair_targets=on))
    at = datetime(2026, 12, 29, 3, 47, 34, tzinfo=timezone.utc)
    out = obs.process(to.ChannelEvent(CH, 1, "new", at, at, POST.replace("Target", "Targe")))
    assert (out.decision == to.ENTRY_CANDIDATE) == on
    row = obs.call(f"{CH}:1")
    assert (row["status"] == to.CALL_CANDIDATE) == on
    if on:                                                     # spelled right by an edit: the same call, no change
        out = obs.process(to.ChannelEvent(CH, 1, "edit", at, at.replace(minute=48), POST, revision=1))
        assert "edit_no_change" in out.reasons
    obs.close()

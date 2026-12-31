"""Teacher Execution, phase 2: read one channel post into explicit fields.

Pure and deterministic: text and trading day in, ParsedMessage out. No I/O,
no clock, no broker and no AI. Design rule: a post becomes a complete entry
only when every field is explicit and consistent and every word in it is
accounted for. Anything else carries a reason and is held, never guessed.

See docs/teacher-execution/README.md for the contract this implements.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal, InvalidOperation

PARSER_VERSION = "teacher-parser-1"
SECOND_VERSION = "teacher-parser-2"      # read by the second reading (read_all, see _second_reading)

# Message kinds
ENTRY = "ENTRY"              # a buy call
REENTRY = "REENTRY"          # a buy call marked "again" / "re-entry"
UPDATE = "UPDATE"            # numeric or emoji progress report: never an order
EXIT = "EXIT"                # exit, book, sell, square off, "SL hit"
STOP_CHANGE = "STOP_CHANGE"  # trail / move / change the stop
CANCEL = "CANCEL"            # avoid, cancel, don't, skip
UNCLEAR = "UNCLEAR"          # trade-related but not understood
NOISE = "NOISE"              # no trade content at all

ENTRY_KINDS = frozenset({ENTRY, REENTRY})

STRIKE_STEP = {
    "NIFTY": 50, "BANKNIFTY": 100, "FINNIFTY": 50,
    "MIDCPNIFTY": 25, "SENSEX": 100, "BANKEX": 100,
}
_OPT = {"CE": "CE", "CALL": "CE", "PE": "PE", "PUT": "PE"}
TARGET_MAX_MULTIPLE = 10          # a target above 10x the entry is a typo, not a call
ENTRY_MAX_PRICE = Decimal(3000)   # no premium this channel trades is near this

_MONTHS_RE = (r"JAN(?:UARY)?|FEB(?:RUARY)?|MAR(?:CH)?|APR(?:IL)?|MAY|JUNE?|JULY?"
              r"|AUG(?:UST)?|SEPT?(?:EMBER)?|OCT(?:OBER)?|NOV(?:EMBER)?|DEC(?:EMBER)?")
_MONTH_NUM = {m: i for i, m in enumerate(
    ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"), 1)}

# Phrases folded to one word before tokenizing (applied in order).
_PHRASES = (
    (re.compile(r"\bBANK\s*NIFTY\b"), "BANKNIFTY"),
    (re.compile(r"\bFIN\s*NIFTY\b"), "FINNIFTY"),
    (re.compile(r"\bMID\s*CA?P\s*NIFTY\b"), "MIDCPNIFTY"),
    (re.compile(r"\bNIFTY\s*50\b(?=\s*[-:]?\s*\d)"), "NIFTY"),
    (re.compile(r"\bSTOP\s*-?\s*LOSS\b|\bS\s*[./]\s*L\b"), "SL"),
    (re.compile(r"\bSL\s*-?\s*(?:HIT|HITS|TRIGGERED|TRIGGER)\b"), "SLHIT"),
    (re.compile(r"\bRE\s*-?\s*ENTRY\b"), "AGAIN"),
    (re.compile(r"\bDON'?T\b|\bDO\s+NOT\b"), "DONT"),
    (re.compile(r"\bSQUARE\s*-?\s*OFF\b"), "EXIT"),
    (re.compile(r"\bPRICE\s+OF\b"), "PRICE"),
    (re.compile(r"\b(TARGETS?|TGTS?)\s+PRICES?\b"), "TARGET"),
)
# "350 or higher" is "350+" (behind a price or a stop it is held, as "+" is there)
_OR_HIGHER = re.compile(r"(?<=\d)\s*\+*\s*\bOR\s+(?:HIGHER|ABOVE|MORE)\b")
# Words that may be a misspelled "TARGET", or "STOPLOSS" in one word or two (see _fix_keywords)
_MAYBE_KEYWORD = re.compile(r"(?<![A-Z])(?:STOP[ \t]*-?[ \t]*[A-Z]{2,6}|[A-Z]{5,9})(?![A-Z])")

_TOKEN_RE = re.compile(rf"""
  (?P<ctr>(?:\b(?P<und>NIFTY|BANKNIFTY|FINNIFTY|MIDCPNIFTY|SENSEX|BANKEX)\s*|\b)
          (?P<strike>\d{{4,6}})\s*(?P<opt>CE|PE|CALL|PUT)(?![A-Z]))
 |(?P<ed>(?<![\d.])(?P<ed_d>\d{{1,2}})\s*(?:ST|ND|RD|TH)?\s*[-/]?\s*(?P<ed_m>{_MONTHS_RE})(?![A-Z])
         (?:\s*[-/]?\s*(?P<ed_y>20\d\d)(?![\d.]))?)
 |(?P<em>\b(?P<em_m>{_MONTHS_RE})\s*[-/]?\s*(?P<em_d>\d{{1,2}})(?:ST|ND|RD|TH)?(?![\d.A-Z])
         (?:\s*[-/]?\s*(?P<em_y>20\d\d)(?![\d.]))?)
 |(?P<tl>\b(?:T|TG|TGT|TARGET)(?P<tln>[1-6])(?![\d.]))
 |(?P<num>\d+(?:\.\d+)?)(?P<plus>\+*)
 |(?P<word>[A-Z]+)
 |(?P<dslash>//)
 |(?P<nl>\n)
 |(?P<other>\S)
""", re.X)

_BUY = {"BUY", "BUYING"}
_SELL = {"SELL", "SELLING", "SHORT", "WRITE"}
_FRESH = {"FRESH", "NEW"}
_AGAIN = {"AGAIN", "REENTRY"}
_PRICE_INTRO = {"AT", "FROM", "ENTRY", "CMP", "RANGE", "BETWEEN", "PRICE"}
_PRICE_UNSUPPORTED = {"ABOVE", "ABV", "BELOW", "NEAR", "AROUND", "APPROX", "LIMIT", "MARKET"}
_TARGET = {"TARGET", "TARGETS", "TGT", "TGTS", "TG", "TRGT", "TARGT"}
_SL = {"SL", "STOPLOSS"}
_EXPIRY_WORDS = {"EXPIRY", "EXP", "EXPIRING", "WEEKLY", "MONTHLY"}
_EXIT = {"EXIT", "BOOK", "BOOKED", "CLOSE", "SQUAREOFF", "SLHIT"}
_CANCEL = {"CANCEL", "CANCELLED", "CANCELED", "AVOID", "DONT", "SKIP", "IGNORE"}
_STOP_CHANGE = {"TRAIL", "TRAILING", "TSL", "COST", "MODIFY", "MODIFIED", "REVISE", "REVISED"}
_WAIT = {"HOLD", "HOLDING", "WAIT"}
_UPDATE = {"DONE", "HIT", "ACHIEVED", "BOOM", "JACKPOT", "POINTS", "POINT", "PTS", "RUNNING",
           "PROFIT", "PROFITS", "COMPLETE", "COMPLETED", "SMASHED", "CONGRATS",
           "CONGRATULATIONS", "SUPER", "SUPERB", "WOW"}
_FILLER = {"ONLY", "NOW", "RS", "INR", "OPTION", "OPTIONS", "TRADE", "STRIKE", "AND", "TO",
           "UPTO", "TILL", "LEVEL", "LEVELS", "CALL", "CALLS", "PUT", "PUTS",
           # the channel's own hashtag label on its posts (#ZEROHERO, #zero #hero)
           "ZEROHERO", "ZERO", "HERO"}
_SEPARATORS = set("-/,:|().!?&=+'\";<>[]")


@dataclass(frozen=True)
class ContractRef:
    underlying: str | None
    strike: int
    option_type: str

    def matches(self, underlying: str | None, strike: int | None, option_type: str | None) -> bool:
        return (self.strike == strike and self.option_type == option_type
                and (self.underlying is None or self.underlying == underlying))


@dataclass(frozen=True)
class ParsedMessage:
    kind: str
    reasons: tuple[str, ...] = ()
    qualifier: str | None = None          # "FRESH" | "AGAIN" | None
    underlying: str | None = None
    strike: int | None = None
    option_type: str | None = None        # "CE" | "PE"
    expiry: date | None = None
    entry_low: Decimal | None = None
    entry_high: Decimal | None = None
    targets: tuple[Decimal, ...] = ()
    targets_open: tuple[bool, ...] = ()   # a trailing "+" on that target
    stop: Decimal | None = None
    mentions: tuple[ContractRef, ...] = ()
    unknown_words: tuple[str, ...] = ()
    implicit_buy: bool = False            # a full call that never says BUY
    stop_unlabeled: bool = False          # stop read from a bare number alone on the last line
    targets_posted: tuple[Decimal, ...] = ()   # as posted, when a merged later target was split
    words_fixed: tuple[str, ...] = ()     # misspelled "target" / "stop loss" as posted, when read as the word meant
    read_as: tuple[str, ...] = ()         # what the second reading put right or left out, in plain words
    parser_version: str = PARSER_VERSION

    @property
    def complete(self) -> bool:
        """An entry with every field explicit and consistent."""
        return self.kind in ENTRY_KINDS and not self.reasons

    @property
    def has_contract(self) -> bool:
        return self.strike is not None and self.option_type is not None

    def to_dict(self) -> dict:
        return {
            "kind": self.kind, "reasons": list(self.reasons), "qualifier": self.qualifier,
            "underlying": self.underlying, "strike": self.strike, "option_type": self.option_type,
            "expiry": self.expiry.isoformat() if self.expiry else None,
            "entry_low": _s(self.entry_low), "entry_high": _s(self.entry_high),
            "targets": [str(t) for t in self.targets], "targets_open": list(self.targets_open),
            "stop": _s(self.stop),
            "mentions": [[m.underlying, m.strike, m.option_type] for m in self.mentions],
            "unknown_words": list(self.unknown_words), "implicit_buy": self.implicit_buy,
            "stop_unlabeled": self.stop_unlabeled,
            **({"targets_posted": [str(t) for t in self.targets_posted]} if self.targets_posted else {}),
            **({"words_fixed": list(self.words_fixed)} if self.words_fixed else {}),
            **({"read_as": list(self.read_as)} if self.read_as else {}),
            "parser_version": self.parser_version,
        }


def _s(value: Decimal | None) -> str | None:
    return None if value is None else str(value)


def normalize(text: str) -> str:
    """Fold styling (bold Unicode, emoji, markdown, dashes, currency) and case."""
    out: list[str] = []
    for ch in unicodedata.normalize("NFKC", text or ""):
        if ch == "\n":
            out.append("\n")
            continue
        if ch in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212":
            out.append("-")
            continue
        if ch in "\u2018\u2019\u02bc`":
            out.append("'")
            continue
        cat = unicodedata.category(ch)
        if cat[0] in "ZC" or cat in ("So", "Sk", "Sc", "Mn", "Me") or ch in "*_~#":
            out.append(" ")
        else:
            out.append(ch)
    folded = "".join(out).upper()
    for pattern, replacement in _PHRASES:
        folded = pattern.sub(f" {replacement} ", folded)
    return _OR_HIGHER.sub("+ ", folded)


def _one_slip(word: str, meant: str) -> bool:
    """One letter missing, extra or wrong, or two neighbours swapped."""
    if word == meant or abs(len(word) - len(meant)) > 1:
        return False
    i = 0
    while i < min(len(word), len(meant)) and word[i] == meant[i]:
        i += 1
    a, b = word[i:], meant[i:]
    return (a[1:] == b or a == b[1:] or a[1:] == b[1:]
            or (len(a) > 1 and len(b) > 1 and a[:2] == b[1::-1] and a[2:] == b[2:]))


def _fix_keywords(text: str) -> tuple[str, tuple[str, ...]]:
    """Normalized text with a misspelled TARGET or STOPLOSS put right, and the words as posted."""
    fixed: list[str] = []

    def put(m: re.Match) -> str:
        word = re.sub(r"[^A-Z]", "", m.group())
        if word in _TARGET or word in _SL:
            return m.group()
        for meant in ("TARGET", "TARGETS", "STOPLOSS"):
            if _one_slip(word, meant):
                fixed.append(m.group())
                return "SL" if meant == "STOPLOSS" else "TARGET"
        return m.group()
    return _MAYBE_KEYWORD.sub(put, text), tuple(fixed)


def _num(raw: str) -> Decimal:
    try:
        return Decimal(raw)
    except InvalidOperation:  # pragma: no cover - the token pattern admits only digits
        raise ValueError(f"not a number: {raw!r}")


class _Scan:
    """Walks the tokens once, sorting every token into a section or a list."""

    def __init__(self) -> None:
        self.buy = 0
        self.sell = self.exit = self.cancel = self.stop_change = self.wait = False
        self.qualifiers: set[str] = set()
        self.contracts: list[ContractRef] = []
        self.loose_underlyings: list[str] = []
        self.loose_option_types = 0
        self.dates: list[tuple[int, int, int | None]] = []
        self.expiry_words: list[str] = []
        self.expiry_numbers: list[Decimal] = []
        self.price_labeled: list[Decimal] = []
        self.price_unlabeled: list[Decimal] = []
        self.price_plus = False
        self.price_unsupported: list[str] = []
        self.target_keywords = 0
        self.targets: list[tuple[Decimal, bool, int | None]] = []   # value, plus, label
        self.target_lines: list[int] = []                           # line of each target number
        self.line_tokens: dict[int, int] = {}                       # meaningful tokens per line
        self.labels: list[int] = []
        self.sl_keywords = 0
        self.sl_numbers: list[Decimal] = []
        self.sl_plus = False
        self.stray: list[Decimal] = []
        self.update_words = 0
        self.unknown: list[str] = []

    def run(self, text: str) -> None:
        section: str | None = None
        label: int | None = None
        line = 0
        for m in _TOKEN_RE.finditer(text):
            kind = m.lastgroup
            if kind == "nl":
                line += 1
                continue
            if not (kind == "dslash" or (kind == "other" and m.group("other") in _SEPARATORS)):
                self.line_tokens[line] = self.line_tokens.get(line, 0) + 1
            if m.group("ctr"):
                self.contracts.append(ContractRef(m.group("und"), int(m.group("strike")),
                                                  _OPT[m.group("opt")]))
            elif m.group("ed"):
                self.dates.append((int(m.group("ed_d")), _MONTH_NUM[m.group("ed_m")[:3]],
                                   int(m.group("ed_y")) if m.group("ed_y") else None))
            elif m.group("em"):
                self.dates.append((int(m.group("em_d")), _MONTH_NUM[m.group("em_m")[:3]],
                                   int(m.group("em_y")) if m.group("em_y") else None))
            elif m.group("tl"):
                section, label = "target", int(m.group("tln"))
                self.labels.append(label)
            elif m.group("num"):
                value, plus = _num(m.group("num")), bool(m.group("plus"))
                if section == "price":
                    self.price_labeled.append(value)
                    self.price_plus |= plus
                elif section == "buy":
                    self.price_unlabeled.append(value)
                    self.price_plus |= plus
                elif section == "target":
                    self.targets.append((value, plus, label))
                    self.target_lines.append(line)
                elif section == "sl":
                    self.sl_numbers.append(value)
                    self.sl_plus |= plus
                elif section == "expiry":
                    self.expiry_numbers.append(value)
                else:
                    self.stray.append(value)
            elif kind in ("dslash", "nl"):
                continue
            elif kind == "other":
                ch = m.group("other")
                if ch == "@":
                    section = "price"
                elif ch not in _SEPARATORS:
                    self.unknown.append(ch)
            else:
                section, label = self._word(m.group("word"), section, label)

    def _word(self, w: str, section: str | None, label: int | None):
        if w in _BUY:
            self.buy += 1
            return "buy", None
        if w in _SELL:
            self.sell = True
            return None, None
        if w in _FRESH:
            self.qualifiers.add("FRESH")
        elif w in _AGAIN:
            self.qualifiers.add("AGAIN")
        elif w in _PRICE_INTRO:
            return "price", None
        elif w in _PRICE_UNSUPPORTED:
            self.price_unsupported.append(w)
            return "price", None
        elif w in _TARGET:
            self.target_keywords += 1
            return "target", None
        elif w in _SL:
            self.sl_keywords += 1
            return "sl", None
        elif w in _EXPIRY_WORDS:
            self.expiry_words.append(w)
            return "expiry", None
        elif w in _EXIT:
            self.exit = True
            return None, None
        elif w in _CANCEL:
            self.cancel = True
            return None, None
        elif w in _STOP_CHANGE:
            self.stop_change = True
        elif w in _WAIT:
            self.wait = True
        elif w in _UPDATE:
            self.update_words += 1
        elif w in STRIKE_STEP:
            self.loose_underlyings.append(w)
        elif w in ("CE", "PE"):
            self.loose_option_types += 1
        elif w not in _FILLER:
            self.unknown.append(w)
        return section, label


def parse_message(text: str, trading_day: date, *, repair_targets: bool = False,
                  read_all: bool = False) -> ParsedMessage:
    """Interpret one post. trading_day resolves an expiry written without a year.
    repair_targets: split one merged later target ("33,4060+") when only one reading fits, and read
    "Targe" as the word meant (real posts of 29 Dec 2026) - only when the post is then a full, valid call;
    any other post is read as if the word had not been touched.
    read_all: a post that is not a full call this way is read a second time, more patiently (_second_reading)."""
    folded = normalize(text)
    first = _first_reading(folded, trading_day, repair_targets)
    if not read_all:
        return first
    if first.kind in ENTRY_KINDS and set(first.reasons) <= {"expiry_missing"}:
        if _stop_lost_a_digit(first.entry_low, first.stop):
            return replace(first, reasons=(*first.reasons, STOP_TOO_FAR), parser_version=SECOND_VERSION)
        return _without_old_tag(first, trading_day)
    return _second_reading(folded, trading_day) or _other_market(folded) or first


def _first_reading(folded: str, trading_day: date, repair_targets: bool) -> ParsedMessage:
    if repair_targets:
        spelled, words = _fix_keywords(folded)
        if words:
            call = _read(spelled, trading_day, True)
            if call.kind in ENTRY_KINDS and set(call.reasons) <= {"expiry_missing"}:
                return replace(call, words_fixed=words)
    return _read(folded, trading_day, repair_targets)


def _read(folded: str, trading_day: date, repair_targets: bool) -> ParsedMessage:
    scan = _Scan()
    scan.run(folded)
    mentions = tuple(_mentions(scan))
    unknown = tuple(scan.unknown)

    if scan.buy and (scan.sell or scan.exit or scan.cancel or scan.wait or scan.stop_change):
        return ParsedMessage(UNCLEAR, ("mixed_instruction",), mentions=mentions, unknown_words=unknown)
    if scan.buy:
        return _entry(scan, trading_day, mentions, unknown, repair_targets=repair_targets)
    if scan.exit or scan.sell:
        return ParsedMessage(EXIT, (), mentions=mentions, unknown_words=unknown)
    if scan.cancel:
        return ParsedMessage(CANCEL, (), mentions=mentions, unknown_words=unknown)
    has_levels = bool(scan.target_keywords or scan.labels)
    if scan.sl_keywords and has_levels:
        # A full call written without the word BUY ("NIFTY 25700 CE FROM 100//110
        # TARGET ... SL 65"), seen in real posts. Read it as a buy only when the
        # contract and an introduced price are present; the observer's policy
        # decides whether such a call may be admitted.
        if scan.contracts and scan.price_labeled and not (scan.stop_change or scan.wait):
            return _entry(scan, trading_day, mentions, unknown, implicit_buy=True, repair_targets=repair_targets)
        return ParsedMessage(UNCLEAR, ("levels_without_buy",), mentions=mentions, unknown_words=unknown)
    if scan.stop_change or scan.sl_keywords:
        return ParsedMessage(STOP_CHANGE, (), mentions=mentions, unknown_words=unknown)
    if scan.wait:
        return ParsedMessage(UNCLEAR, ("wait_instruction",), mentions=mentions, unknown_words=unknown)
    if scan.contracts and scan.price_labeled and has_levels:
        return ParsedMessage(UNCLEAR, ("call_without_stop",), mentions=mentions, unknown_words=unknown)
    trade_tokens = bool(scan.contracts or scan.loose_option_types or has_levels)
    if trade_tokens:
        if unknown:
            return ParsedMessage(UNCLEAR, ("unrecognized_words",), mentions=mentions, unknown_words=unknown)
        return ParsedMessage(UPDATE, (), mentions=mentions)
    if not unknown and (scan.stray or scan.update_words):
        return ParsedMessage(UPDATE, (), mentions=mentions)
    return ParsedMessage(NOISE, (), mentions=mentions, unknown_words=unknown)


def _mentions(scan: _Scan):
    loose = set(scan.loose_underlyings)
    for c in scan.contracts:
        if c.underlying is None and len(loose) == 1:
            yield ContractRef(next(iter(loose)), c.strike, c.option_type)
        else:
            yield c


def corrected_contract(text: str, underlying: str, strike: int, option_type: str) -> ContractRef | None:
    """The option a reply to a call says it really is ("This trade is 25350 PE"), or None.

    Only a bare naming counts: one contract other than the call's own, on the same index, on a
    real strike, with no price, target, stop, progress or trade word. The call's own strike may
    be repeated ("not 25400 PE, 25350 PE")."""
    scan = _Scan()
    scan.run(normalize(text))
    if (scan.buy or scan.sell or scan.exit or scan.cancel or scan.stop_change or scan.wait or scan.update_words
            or scan.price_labeled or scan.price_unlabeled or scan.price_unsupported or scan.targets
            or scan.target_keywords or scan.labels or scan.sl_keywords or scan.dates or scan.expiry_words
            or scan.loose_option_types or any(n != strike for n in scan.stray)):
        return None
    named = {ContractRef(m.underlying or underlying, m.strike, m.option_type) for m in _mentions(scan)}
    if any(u != underlying for u in scan.loose_underlyings):
        return None
    named.discard(ContractRef(underlying, strike, option_type))
    if len(named) != 1:
        return None
    ref = next(iter(named))
    if ref.underlying != underlying or ref.strike % STRIKE_STEP[underlying]:
        return None
    return ref


def _split_merged(targets: tuple[Decimal, ...], entry_high: Decimal) -> tuple[int, tuple[Decimal, ...]] | None:
    """(index, parts) of one later target posted without its separator, or None.

    T1 decides the trade, so it must be a separate, valid number and is never repaired. The
    merged number must have exactly one reading as two or three rising targets that all pass
    the usual limits; two possible readings, or none, stay held."""
    limit = entry_high * TARGET_MAX_MULTIPLE
    bad = [i for i, t in enumerate(targets) if t > limit]
    if len(bad) != 1 or bad[0] == 0 or targets[0] <= entry_high:
        return None
    i, raw = bad[0], str(targets[bad[0]])
    if not raw.isdigit():
        return None
    cuts = [(a,) for a in range(1, len(raw))]
    cuts += [(a, b) for a in range(1, len(raw)) for b in range(a + 1, len(raw))]
    readings = []
    for cut in cuts:
        parts = [raw[a:b] for a, b in zip((0, *cut), (*cut, len(raw)))]
        if any(p.startswith("0") for p in parts):
            continue
        numbers = tuple(Decimal(p) for p in parts)
        whole = (*targets[:i], *numbers, *targets[i + 1:])
        if whole[-1] <= limit and all(a < b for a, b in zip(whole, whole[1:])):
            readings.append(numbers)
    return (i, readings[0]) if len(readings) == 1 else None


def _entry(scan: _Scan, trading_day: date, mentions, unknown, implicit_buy: bool = False,
           repair_targets: bool = False) -> ParsedMessage:
    reasons: list[str] = []
    add = reasons.append

    # Qualifier
    if {"FRESH", "AGAIN"} <= scan.qualifiers:
        add("qualifier_conflict")
    qualifier = "AGAIN" if "AGAIN" in scan.qualifiers else ("FRESH" if "FRESH" in scan.qualifiers else None)
    kind = REENTRY if qualifier == "AGAIN" else ENTRY
    if scan.buy > 1:
        add("multiple_buy")

    # Contract
    underlying = strike = option_type = None
    distinct = {(c.strike, c.option_type) for c in scan.contracts}
    if not scan.contracts:
        add("contract_incomplete" if scan.loose_option_types else "contract_missing")
    elif len(distinct) > 1:
        add("contract_conflict")
    else:
        strike, option_type = next(iter(distinct))
        named = {c.underlying for c in scan.contracts if c.underlying} | set(scan.loose_underlyings)
        if len(named) > 1:
            add("underlying_conflict")
        elif not named:
            add("underlying_missing")
        else:
            underlying = next(iter(named))
            if strike % STRIKE_STEP[underlying]:
                add("strike_step_invalid")
        if scan.loose_option_types:
            add("extra_option_type")

    # Expiry
    expiry = None
    if scan.expiry_numbers or (scan.expiry_words and not scan.dates):
        add("expiry_unparsed")
    if len(set(scan.dates)) > 1:
        add("expiry_conflict")
    elif scan.dates:
        expiry, problem = _resolve_expiry(*scan.dates[0], trading_day)
        if problem:
            add(problem)
    elif not (scan.expiry_numbers or scan.expiry_words):
        add("expiry_missing")

    # Entry price
    low = high = None
    if scan.price_unsupported:
        add("price_semantics_unsupported")
    if scan.price_labeled and scan.price_unlabeled:
        add("price_conflict")
    prices = scan.price_labeled or scan.price_unlabeled
    if scan.price_plus:
        add("price_qualifier_unsupported")
    if not prices:
        add("price_missing")
    elif len(prices) > 2:
        add("price_conflict")
    else:
        low, high = prices[0], prices[-1]
        if low > high:
            add("price_range_inverted")

    # Targets
    kept = list(scan.targets)
    targets = tuple(t[0] for t in kept)
    # A trailing number below the entry after rising targets ("Target 90,105+\n65")
    # is the stop written without "SL". It is read as the stop only when it is
    # the sole token on its own line, carries no "+" or label, and the post has
    # no SL keyword; in any other position it stays ambiguous and is held.
    unlabeled_shape = (len(targets) >= 2 and low is not None
                       and all(a < b for a, b in zip(targets[:-1], targets[1:-1]))
                       and targets[-1] < low and targets[-2] > (high or low))
    stop_unlabeled, bare_stop = False, None
    if unlabeled_shape:
        last_line = scan.target_lines[-1]
        alone = (last_line != scan.target_lines[-2] and scan.line_tokens.get(last_line) == 1
                 and not kept[-1][1] and kept[-1][2] is None and not scan.sl_keywords)
        if alone:
            stop_unlabeled, bare_stop = True, kept[-1][0]
            kept = kept[:-1]
            targets = targets[:-1]
        else:
            add("stop_ambiguous_unlabeled")
    targets_posted: tuple[Decimal, ...] = ()
    if repair_targets and high is not None and len(targets) >= 2 and not scan.labels:
        split = _split_merged(targets, high)
        if split is not None:
            i, parts = split
            targets_posted = targets
            kept[i:i + 1] = [(p, kept[i][1] and p == parts[-1], None) for p in parts]
            targets = tuple(t[0] for t in kept)
    targets_open = tuple(t[1] for t in kept)
    if not targets:
        add("targets_missing")
    if scan.labels:
        labels_ok = (scan.labels == list(range(1, len(scan.labels) + 1))
                     and [t[2] for t in kept] == scan.labels)
        if not labels_ok:
            add("target_labels_inconsistent")
    increasing = all(a < b for a, b in zip(targets, targets[1:]))
    if unlabeled_shape and not stop_unlabeled:
        pass
    elif targets and not increasing:
        add("targets_not_increasing")
    elif targets and high is not None and targets[0] <= high:
        add("target_not_above_entry")

    # Stop
    stop = None
    if stop_unlabeled:
        stop = bare_stop
    elif not scan.sl_keywords or not scan.sl_numbers:
        add("stop_missing")
    elif len(set(scan.sl_numbers)) > 1:
        add("stop_conflict")
    else:
        stop = scan.sl_numbers[0]
        if scan.sl_plus:
            add("stop_qualifier_unsupported")
        if low is not None and stop >= low:
            add("stop_not_below_entry")

    if any(v <= 0 for v in (*prices, *targets, *scan.sl_numbers, *([stop] if stop is not None else []))):
        add("nonpositive_price")
    # Typo guard. Real post 14 Dec: "Target 110127+" (a missing comma for
    # 110,127+) read as one target of 1,10,127. No option call here targets
    # more than ten times its entry or prices an entry above Rs 3,000.
    if high is not None and high > 0 and any(t > high * TARGET_MAX_MULTIPLE for t in targets):
        add("target_implausible")
    if any(p > ENTRY_MAX_PRICE for p in prices):
        add("price_implausible")
    if scan.stray:
        add("unplaced_numbers")
    if unknown:
        add("unrecognized_words")

    return ParsedMessage(
        kind, tuple(dict.fromkeys(reasons)), qualifier=qualifier, underlying=underlying,
        strike=strike, option_type=option_type, expiry=expiry, entry_low=low, entry_high=high,
        targets=targets, targets_open=targets_open, stop=stop, mentions=mentions,
        unknown_words=unknown, implicit_buy=implicit_buy, stop_unlabeled=stop_unlabeled,
        targets_posted=targets_posted,
    )


def _resolve_expiry(day: int, month: int, year: int | None, trading_day: date):
    """Explicit day and month to a date on or after the trading day."""
    if year is not None:
        try:
            resolved = date(year, month, day)
        except ValueError:
            return None, "expiry_invalid"
        return (resolved, None) if resolved >= trading_day else (None, "expiry_in_past")
    try:
        this_year = date(trading_day.year, month, day)
    except ValueError:
        this_year = None
    if this_year is not None and this_year >= trading_day:
        return this_year, None
    try:
        next_year = date(trading_day.year + 1, month, day)
    except ValueError:
        return None, "expiry_invalid"
    if (next_year - trading_day).days <= 70:
        return next_year, None
    return None, ("expiry_in_past" if this_year is not None else "expiry_invalid")


# ------------------------------------------------------------------ the second reading (read_all)
# Owner's order of 30 Dec 2026: every call must be read, not only the tidy ones. Built from all 25,200 posts
# since September 2025. It runs only on a post the first reading could not finish, and it answers only with a
# whole call: option, price, a target above the price and the teacher's own stop below it. It never makes up a stop, a
# price or CE/PE. Whatever it put right or left out is listed in read_as and shown to the owner.
_SECOND_PHRASES = (
    # advice about size or risk: says nothing about the trade itself
    (re.compile(r"\b(?:EVERY\s*ONE\s+)?(?:BUY|USE)\s+\d+\s*%\s*(?:OF\s+)?(?:(?:TODAY'?S?|YOUR|TOTAL)\s+)*"
                r"(?:PROFITS?|CAPITAL)\b"), " "),
    (re.compile(r"\bDONT\s+(?:DO\s+)?OVER\s*TRAD(?:E|ING)\b"), " "),
    (re.compile(r"\bSAFE\s+(?:PLAYERS?|TRADERS?)\s+(?:PLEASE\s+)?(?:STAY\s+AWAY|AVOID)\b"), " "),
    (re.compile(r"\bEDUCATION(?:AL)?\s*PURPOSES?(?:\s+ONLY)?\b"), " "),
    # "Above 200 ... wait for level": the price to wait for is in the post, and the trader waits for it anyway
    (re.compile(r"\bWAIT\s+FOR\s+(?:THE\s+)?(?:LEVELS?|ACTIVATION|ACTIVE|PRICE|ENTRY)\b|\b(?:NOTE\s+)?ONLY\s+ABOVE\b"), " "),
    (re.compile(r"\bHOLD\s+(?:(?:TILL|UNTIL|FOR)\s+)?(?:TOMORROW|\d\s*(?:TO|-)\s*\d\s*DAYS?)\b"), " BTST "),
    (re.compile(r"\bZERO\s*(?:TO|OR|2)?\s*HERO\b|\bHERO\s*(?:TO|OR)?\s*ZERO\b"), " ZEROHERO "),
    (re.compile(r"\bTRGS?\b|\bTRGET\b"), "TARGET"),
    (re.compile(r"\b(?:SI|S1|SLL|SSL|S\s+L|STOP)\b(?=[\s:.@-]*\d)"), "SL"),
    (re.compile(r"\bEXP(?:RY|IRE|IRES|RIY|IERY|IREY|IRAY)\b"), "EXPIRY"),
    (re.compile(r"(?<=\d)(\s*)DES\b"), r"\1DEC"),
    # the option itself: "80500CEE", "80,500 CE", "80500-CE", "80500 C.E", "80500 C"
    (re.compile(r"(?<!\d)(\d{2}),(\d{3})(?=\s*(?:CE|PE|CALL|PUT)\b)"), r"\1\2"),
    (re.compile(r"(?<![\d.])(\d{4,6})[\s\-/.:]*([CP])\s*\.?\s*E{1,2}\b\.?"), r"\1 \2E"),
    (re.compile(r"(?<![\d.])(\d{4,6})[\s\-/.:]+(CALL|PUT)S?\b"), r"\1 \2"),
    (re.compile(r"(?<![\d.])(\d{5})\s*([CP])\b(?!\s*\.?\s*E)"), r"\1 \2E"),
    # "But Sensex 80500 ce": the first word is "Buy" with a slip of the finger
    (re.compile(r"\A\s*(?:BUT|BY|BU|UY|BUYY|BUU|BIY|BYU|VUY|NUY|GUY|HUY)\s+(?=(?:AGAIN|FRESH|NIFTY|SENSEX|\d{5})\b)"), "BUY "),
)
_TYPE_FIRST = re.compile(r"\b(CE|PE|CALL|PUT)\s+(\d{4,6})\b")            # "Sensex pe 80500"
_PRICE_NEXT = re.compile(r"(\d{4,6}[ \t]*(?:CE|PE|CALL|PUT))[ \t]+(?=\d)")            # "NIFTY 20000 CE 90", no word between
_PRICE_WORD = re.compile(r"@|\b(?:BUY|BUYING|FROM|AT|ENTRY|CMP|RANGE|BETWEEN|PRICE|ABOVE|ABV|NEAR|AROUND|APPROX|LIMIT|LTP|BELOW|MARKET)\b")
_TYPE_AFTER = re.compile(r"\d{4,6}\s*(?:CE|PE|CALL|PUT)(?![A-Z])")
_INDEX_NAMES = ("SENSEX", "NIFTY", "BANKNIFTY", "FINNIFTY")
_NOT_AN_INDEX = {"FIFTY", "NINTY", "NIFTYS"}
_LEVEL_WORDS = {"ABOVE", "ABV", "NEAR", "AROUND", "APPROX", "LIMIT", "LTP"}
_OVERNIGHT = {"BTST", "POSITIONAL", "OVERNIGHT", "STBT"}                   # to be held to another day
# Any of these beside a call may turn it round, set a condition we cannot check, or say it is old: held.
_CHANGES_IT = frozenset("""
NOT NO NEVER CANT CANNOT WONT STOPPED STAY AWAY MAT NAHI NAHIN NAI BUT OR EITHER ELSE INSTEAD EXCEPT WITHOUT
IF UNLESS WHEN ONCE AFTER BEFORE UNTIL WHILE THEN AGAR JAB TAB BAAD PEHLE RUKO RUKKO
BREAK BREAKS BREAKING BREAKOUT BREAKDOWN CROSS CROSSES CROSSED CROSSING SUSTAIN SUSTAINS SUSTAINED CANDLE CLOSING CLOSES
DIP DIPS RETEST PULLBACK CORRECTION TRIGGER TRIGGERED TRIGGERS ACTIVATE ACTIVATES ACTIVATED ACTIVE PENDING
TOMORROW KAL YESTERDAY NEXT LATER PREVIOUS LAST EARLIER OLD MONDAY TUESDAY WEDNESDAY THURSDAY FRIDAY SATURDAY SUNDAY WEEK DAY DAYS
WAS WERE GAVE GIVEN MADE EARNED BOUGHT SOLD MISSED RESULT RESULTS PERFORMANCE PROOF RECAP TOTAL RETURN RETURNS ACCURACY
WRONG MISTAKE GALAT TYPO SORRY CORRECT CORRECTED CHANGE CHANGED UPDATE UPDATED REPLACE REPLACED TEST TESTING
PAPER DEMO SAMPLE EXAMPLE PRACTICE VIRTUAL LEARN LEARNING FREE JOIN LINK WHATSAPP TELEGRAM HTTP HTTPS WWW COM MEMBERS MEMBERSHIP
SPREAD HEDGE STRADDLE STRANGLE FUT FUTURE FUTURES EQUITY SHARE SHARES STOCK STOCKS CASH AVERAGE AVERAGING ADD HALF PARTIAL
SAFE LOSS LOSSES LOSSESS RECOVER RECOVERY COVER QUANTITY QTY
""".split())
_HAPPENED = _UPDATE - {"JACKPOT", "SUPER", "SUPERB", "WOW", "BOOM", "PROFIT", "PROFITS"}      # "TARGET 1 DONE"
_SAYS_NOTHING = {"CHANCE", "RISKY", "RISK", "SURESHOT", "DOUBLE", "CAPITAL", "MORNING", "GOOD", "LOOKING", "PAID", "A", "OF", "THE"}
_MOST_WORDS = 8                           # more words nobody asked for: an advertisement, not a call
_OLD_TAG_DAYS, _FAR_TAG_DAYS = 10, 45     # "#4_MAY" still on the calls of 5 May; "#30_DEC" in January
_STRIKES = {"NIFTY": (15000, 40000), "SENSEX": (62500, 125000)}            # five-digit strikes these two can have
# read, and not for this trader
ZERO_HERO_STOP, OVERNIGHT_CALL, OTHER_MARKET = "no_stop_zero_hero", "overnight_call", "other_market"
STOP_TOO_FAR = "stop_too_far"             # "Sl 8" at 100: a digit is missing, and a stop is never guessed


class _Loose(_Scan):
    """The same walk with the wordings the first reading holds."""

    def __init__(self) -> None:
        super().__init__()
        self.overnight = self.zero_hero_stop = self.above = False
        self.happened: list[str] = []

    def _word(self, w: str, section: str | None, label: int | None):
        if w in _LEVEL_WORDS:
            self.above |= w in ("ABOVE", "ABV")
            return "price", None
        if w in _OVERNIGHT:
            self.overnight = True
            return section, label
        if w in _HAPPENED:
            self.happened.append(w)
        if w == "ZEROHERO" and section == "sl":
            self.zero_hero_stop = True
        return super()._word(w, section, label)


def _stop_lost_a_digit(low: Decimal, stop: Decimal) -> bool:
    """None of the 3,200 calls at 50 or more has a stop under a fifth of the price."""
    return low >= 50 and stop < low / 5


def _plain(value: Decimal) -> str:
    return format(value.normalize(), "f")


def _without_old_tag(call: ParsedMessage, trading_day: date) -> ParsedMessage:
    """A call whose tag is last month's December ("#30_DEC" in January): the nearest expiry, not next year's."""
    e = call.expiry
    if e is None or (e - trading_day).days <= _FAR_TAG_DAYS:
        return call
    try:
        before = e.replace(year=e.year - 1)
    except ValueError:
        return call
    if not 0 < (trading_day - before).days <= _OLD_TAG_DAYS:
        return call
    return replace(call, expiry=None, reasons=(*call.reasons, "expiry_missing"), parser_version=SECOND_VERSION,
                   read_as=(*call.read_as, f"old date {before:%d %b} left out, nearest expiry taken"))


def _second_reading(folded: str, trading_day: date) -> ParsedMessage | None:
    """A whole call read with patience, or None. See the note above _SECOND_PHRASES."""
    notes: list[str] = []
    text, _ = _fix_keywords(folded)
    for pattern, replacement in _SECOND_PHRASES:
        text = pattern.sub(replacement, text)
    if not _TYPE_AFTER.search(text):
        text = _TYPE_FIRST.sub(r"\2 \1", text)
    if not _PRICE_WORD.search(text):
        text = _PRICE_NEXT.sub(r"\1 @ ", text, count=1)
    text = _name_the_index(text, notes)
    scan = _Loose()
    scan.run(text)
    if (scan.sell or scan.exit or scan.cancel or scan.wait or scan.stop_change or scan.happened
            or scan.price_unsupported or scan.price_plus and not scan.above or scan.stray or scan.expiry_numbers or scan.labels
            or len(scan.unknown) > _MOST_WORDS or len(set(scan.dates)) > 1 or len(scan.qualifiers) > 1):
        return None
    if any(w in _CHANGES_IT or w == "%" or (len(w) == 1 and w.isalpha() and not w.isascii()) for w in scan.unknown):
        return None                           # (a letter of another script: words we cannot read)
    option = _loose_option(scan, notes)
    price = _loose_price(scan, notes)
    if option is None or price is None or scan.loose_option_types:
        return None
    underlying, strike, option_type = option
    low, high = price
    kept, bare_stop = _loose_targets(scan, low, high, notes)
    if not kept:
        return None
    reasons: list[str] = []
    stop = bare_stop
    if scan.sl_numbers:
        stop = scan.sl_numbers[0]
        if len(set(scan.sl_numbers)) > 1 or scan.sl_plus:
            return None
    if stop is not None and stop == 0 or stop is None and scan.zero_hero_stop:
        stop = None                           # "SL ZERO HERO", "Sl 0": no stop is given
        reasons.append(ZERO_HERO_STOP)
    if scan.overnight:
        reasons.append(OVERNIGHT_CALL)
    if stop is None and not reasons or stop is not None and not 0 < stop < low:
        return None
    if high > ENTRY_MAX_PRICE:
        return None
    if stop is not None and _stop_lost_a_digit(low, stop):
        reasons.append(STOP_TOO_FAR)
    expiry = None
    if scan.dates:
        expiry, problem = _resolve_expiry(*scan.dates[0], trading_day)
        if problem:
            if not _old_tag(*scan.dates[0], trading_day):
                return None
            notes.append(f"old date {scan.dates[0][0]}.{scan.dates[0][1]:02d}. left out, nearest expiry taken")
    if expiry is None:
        reasons.append("expiry_missing")
    qualifier = next(iter(scan.qualifiers), None)
    if scan.unknown:
        words = [w for w in dict.fromkeys(scan.unknown) if w.isalpha()]
        if words:
            notes.append("words left out: " + " ".join(words).lower())
    call = ParsedMessage(
        REENTRY if qualifier == "AGAIN" else ENTRY, tuple(reasons), qualifier=qualifier, underlying=underlying,
        strike=strike, option_type=option_type, expiry=expiry, entry_low=low, entry_high=high,
        targets=tuple(v for v, _ in kept), targets_open=tuple(p for _, p in kept), stop=stop,
        mentions=(ContractRef(underlying, strike, option_type),), unknown_words=tuple(scan.unknown),
        implicit_buy=not scan.buy, stop_unlabeled=bare_stop is not None and not scan.sl_numbers,
        read_as=tuple(notes), parser_version=SECOND_VERSION)
    return _without_old_tag(call, trading_day)


_OTHER = re.compile(r"\b(NATURAL\s*GAS|CR[A-Z]{1,3}D[A-Z]?\s*OIL|GOLD|SILVER)\b|\b([A-Z]{3,})\s+\d{2,6}(?:\.\d+)?\s*(?:CE|PE|CALL|PUT)\b")


def _other_market(folded: str) -> ParsedMessage | None:
    """A call on a share, crude oil or gas: known for what it is, nothing for this trader."""
    if any(re.search(rf"\b{name}\b", folded) for name in STRIKE_STEP):
        return None
    m, scan = _OTHER.search(folded), _Loose()
    scan.run(folded)
    if m is None or not (scan.target_keywords and scan.sl_keywords) or m[2] and (
            m[2] in _BUY | _FRESH | _AGAIN | _PRICE_INTRO | _FILLER or m[2] not in scan.unknown):
        return None
    return ParsedMessage(UNCLEAR, (OTHER_MARKET,), unknown_words=tuple(scan.unknown), parser_version=SECOND_VERSION)


def _name_the_index(text: str, notes: list[str]) -> str:
    """"Snesex" is SENSEX, when the post names no index and only one name is one letter away."""
    words = re.findall(r"[A-Z]+", text)
    if any(w in STRIKE_STEP for w in words):
        return text
    for w in dict.fromkeys(words):
        meant = [n for n in _INDEX_NAMES if w not in _NOT_AN_INDEX and _one_slip(w, n)]
        if len(meant) == 1:
            notes.append(f"{w.lower()} read as {meant[0]}")
            return re.sub(rf"\b{w}\b", meant[0], text)
    return text


def _loose_option(scan: _Loose, notes: list[str]) -> tuple[str, int, str] | None:
    distinct = {(c.strike, c.option_type) for c in scan.contracts}
    named = {c.underlying for c in scan.contracts if c.underlying} | set(scan.loose_underlyings)
    if len(distinct) != 1 or len(named) > 1:
        return None
    strike, option_type = next(iter(distinct))
    if named:
        underlying = next(iter(named))
    else:                                     # "Buy fresh 80500 ce": only SENSEX has such a strike
        if any(w not in _SAYS_NOTHING for w in scan.unknown):
            return None                       # (the name of a share or of another market, most likely)
        fits = [u for u, (a, b) in _STRIKES.items() if a <= strike <= b and strike % STRIKE_STEP[u] == 0]
        if len(fits) != 1:
            return None
        underlying = fits[0]
        notes.append(f"index not named, {underlying} by the strike")
    if strike % STRIKE_STEP[underlying] or len(str(strike)) != 5 and underlying in _STRIKES:
        whole = _whole_strike(underlying, strike)
        if whole is None:
            return None
        notes.append(f"strike {strike} read as {whole}")
        strike = whole
    if underlying in _STRIKES and not _STRIKES[underlying][0] <= strike <= _STRIKES[underlying][1]:
        return None                           # ("SENSEX 20000 CE": one of the two is wrong)
    return underlying, strike, option_type


def _whole_strike(underlying: str, strike: int) -> int | None:
    """8050 with its lost digit back (80500), when only one listed strike can be meant."""
    raw = str(strike)
    if len(raw) != 4 or underlying not in _STRIKES:
        return None
    low, high = _STRIKES[underlying]
    fits = {int(raw[:i] + d + raw[i:]) for i in range(5) for d in "0123456789"}
    fits = {k for k in fits if low <= k <= high and k % STRIKE_STEP[underlying] == 0}
    return next(iter(fits)) if len(fits) == 1 else None


def _loose_price(scan: _Loose, notes: list[str]) -> tuple[Decimal, Decimal] | None:
    if scan.price_labeled and scan.price_unlabeled:
        return None
    prices = scan.price_labeled or scan.price_unlabeled
    if not 1 <= len(prices) <= 2 or any(p <= 0 for p in prices):
        return None
    low, high = prices[0], prices[-1]
    a, b = str(low), str(high)
    if low > high and a.isdigit() and b.isdigit() and len(b) < len(a):       # "210//15" is 210 to 215
        whole = Decimal(a[:len(a) - len(b)] + b)
        if low < whole <= low * Decimal("1.25"):
            high = whole
            notes.append(f"price {a}/{b} read as {a} to {whole}")
    if low > high and high >= low * Decimal("0.8"):                          # "210/205": the higher one first
        low, high = high, low
    if low < high and a.isdigit() and high * Decimal("0.8") <= low * 10 <= high:      # "24//250": 240 to 250
        low *= 10
        notes.append(f"price {a}/{b} read as {low} to {high}")
    return (low, high) if low <= high else None


def _loose_targets(scan: _Loose, low: Decimal, high: Decimal, notes: list[str]):
    """([(target, open)], stop alone on the last line or None). Targets that cannot be one (at or under the
    price, more than ten times it, out of order) are left out; of two orders that fit equally well the one
    with the nearer first target is taken, the careful one."""
    raw = [(v, plus) for v, plus, _ in scan.targets]
    lines, bare = list(scan.target_lines), None
    if (len(raw) >= 2 and not scan.sl_keywords and raw[-1][0] < low and not raw[-1][1] and lines[-1] != lines[-2]
            and scan.line_tokens.get(lines[-1]) == 1):
        bare = raw.pop()[0]                   # "Target 50,60+" and "30" alone on the last line: the stop
    limit = high * TARGET_MAX_MULTIPLE
    parts: list[tuple[Decimal, bool]] = []
    for i, (v, plus) in enumerate(raw):
        split = _split_one(v, max([high, *(p for p, _ in parts)]), limit) if v > limit else None
        if split:
            notes.append(f"target {_plain(v)} read as {', '.join(map(str, split))}")
            parts += [(p, plus and p == split[-1]) for p in split]
        else:
            parts.append((v, plus))
    fits = [(v, plus) for v, plus in parts if high < v <= limit]
    best: list[tuple[Decimal, bool]] = []
    for mask in range(1, 1 << min(len(fits), 12)):
        row = [t for i, t in enumerate(fits[:12]) if mask >> i & 1]
        if all(x[0] < y[0] for x, y in zip(row, row[1:])) and (
                len(row) > len(best) or len(row) == len(best) and [t[0] for t in row] < [t[0] for t in best]):
            best = row
    best += [t for t in fits[12:] if best and t[0] > best[-1][0]]
    if not best or best[0][0] > high * 4:
        return [], None
    row, gone, at = [], [], 0
    left = [b for b, _ in best]
    while at < len(parts):
        v, plus = parts[at]
        if left and v == left[0]:
            row.append((v, plus))
            left.pop(0)
            at += 1
            continue
        above = max([high, *(b for b, _ in row)])
        below = left[0] if left else min(limit, above * 2) + 1
        end = at + 1                          # a number cut in two: "28 0", "2502,80"
        while end < len(parts) and not (left and parts[end][0] == left[0]):
            end += 1
        run = parts[at:end]
        whole = _split_one(Decimal("".join(str(x) for x, _ in run)), above, below - 1, one=True) if 2 <= len(run) <= 3 and all(
            str(x).isdigit() for x, _ in run) else None
        meant = whole or ((m,) if (m := _one_digit(v, above, below, bool(left))) is not None else None)
        used = run if whole else run[:1]
        if meant:                             # "Target 120,240,260" at 200: 220, 240, 260
            notes.append(f"target {' '.join(_plain(x) for x, _ in used)} read as {', '.join(map(_plain, meant))}")
            row += [(m, used[-1][1] and m == meant[-1]) for m in meant]
        else:
            gone.append(_plain(v))
        at += len(used)
    if gone:
        notes.append(f"target {', '.join(gone)} left out")
    return row, bare


def _one_digit(value: Decimal, above: Decimal, below: Decimal, before_another: bool) -> Decimal | None:
    """What a target with one slip was meant to be, between the numbers around it: a key hit twice (2250: 250),
    a lost last zero (25: 250), or the only number that is one digit away."""
    raw = str(value)
    if not raw.isdigit() or value == 0:
        return None

    def fits(words) -> set:
        return {Decimal(w) for w in words if w and w[0] != "0" and above < Decimal(w) < below}
    tries = [{raw[:i] + raw[i + 1:] for i in range(1, len(raw)) if raw[i] == raw[i - 1]}, {raw + "0"}]
    if before_another:                        # (after the last target nothing bounds the guess)
        tries.append({raw[:i] + d + raw[i + 1:] for i in range(len(raw)) for d in "0123456789"} | {
            raw[:i] + raw[i + 1:] for i in range(len(raw)) if len(raw) > 2})
    for words in tries:
        found = fits(words)
        if len(found) == 1:
            return next(iter(found))
    return None


def _split_one(value: Decimal, above: Decimal, limit: Decimal, one: bool = False) -> tuple[Decimal, ...] | None:
    """250280 is 250, 280: the only way to cut it into rising targets above the one before.
    one: a single number is an answer too, and the first one."""
    raw = str(value)
    if not raw.isdigit():
        return None
    cuts = [(a,) for a in range(1, len(raw))] + [(a, b) for a in range(1, len(raw)) for b in range(a + 1, len(raw))]
    fits = []
    if one and raw[0] != "0" and above < value <= limit:
        return (value,)
    for cut in cuts:
        words = [raw[a:b] for a, b in zip((0, *cut), (*cut, len(raw)))]
        numbers = tuple(Decimal(w) for w in words)
        if not any(w.startswith("0") for w in words) and numbers[-1] <= limit and all(
                a < b for a, b in zip((above, *numbers), numbers)):
            fits.append(numbers)
    return fits[0] if len(fits) == 1 else None


def _old_tag(day: int, month: int, year: int | None, trading_day: date) -> bool:
    for y in ((year,) if year else (trading_day.year, trading_day.year - 1)):
        try:
            if 0 < (trading_day - date(y, month, day)).days <= _OLD_TAG_DAYS:
                return True
        except ValueError:
            continue
    return False

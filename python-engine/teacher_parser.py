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


def parse_message(text: str, trading_day: date, *, repair_targets: bool = False) -> ParsedMessage:
    """Interpret one post. trading_day resolves an expiry written without a year.
    repair_targets: split one merged later target ("33,4060+") when only one reading fits, and read
    "Targe" as the word meant (real posts of 29 Dec 2026) - only when the post is then a full, valid call;
    any other post is read as if the word had not been touched."""
    folded = normalize(text)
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

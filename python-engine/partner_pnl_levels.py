"""[PL01 2026-12-02] The partner's P&L levels: messages as the day's P&L crosses set shares of the starting amount.

The owner's order (Dec 2): the partner's P&L is compared all day with the day's starting amount (Zerodha's opening
balance plus money added today, ``partner_insights.cash_of``), and each crossing below is told, every time it
happens (not once a day):

    level      direction              partner                                        owner
    UP25       rises past +25%        congratulations + confetti sticker             bold: congratulate them
    UP50       rises past +50%        congratulations + confetti sticker             bold: congratulate them
    DOWN50     falls to +50% or less  bold: sell it all, 5-minute breather + STOP    bold: ask them to sell and pause
    DOWN25     falls to +25% or less  bold: sell everything, conserve + radiation    bold: call and stop them + radiation
    DOWN10     falls to +10% or less  bold: in danger, sell everything + fire        bold: in danger, call and stop them
    START      back near the start    bold: take a break or stop + sigh sticker      bold: take a break or stop
    LOSS25     down 25%               bold: take a break + DANGER sticker            bold: warning
    LOSS50     down 50%               bold: stop for the day + nuclear blast         bold: call and stop them

[PL02 2026-12-08] The owner added the owner's DOWN50 and DOWN10 messages and the partner's START message.

Rules (owner-approved Dec 2):
  - The P&L is booked trades (after charges) plus open trades at what they would sell for now.
  - Good news needs a sellable price: a rise (a congratulation, or arming a warning) is judged only on the
    value at the displayed bids (``up``). A warning takes the best value there is: the bids, else the last
    traded price (``down``), so no warning is lost to a thin book.
  - A buffer of BUFFER (5 points of the starting amount) before the same message can go again: a level told on a
    rise is told again only after the P&L has fallen BUFFER under it, and one told on a fall only after the P&L
    has climbed BUFFER over it. Without it, a P&L hovering at 24.9%/25.1% would message every 5 s.
  - START: once the day has been at least START_ARM (+10%), both are told when the P&L comes back to within
    min(5% of the start, Rs 2,000) of the start (or below it).
  - Several levels crossed in one tick (a jump) are all marked as told; the partner and the owner each get one,
    the most severe: the lowest line crossed on a fall, so the news matches where the P&L is.
  - Money added during the day raises the starting amount and lowers the share without any trade: the levels
    are then re-based silently (nothing is told for the drop the deposit made).

Messages only: nothing here places, changes or blocks an order. Owner texts carry no money figures (N09b).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional

BUFFER = 0.05
START_ARM = 0.10
START_BAND_SHARE = 0.05
START_BAND_CAP = 2000.0

UP_LEVELS = {"UP25": 0.25, "UP50": 0.50}
DOWN_LEVELS = {"DOWN50": 0.50, "DOWN25": 0.25, "DOWN10": 0.10}
LOSS_LEVELS = {"LOSS25": -0.25, "LOSS50": -0.50}

# Most severe last: the partner hears the last fired in this order, the owner the last of the owner's.
PARTNER_ORDER = ("UP25", "UP50", "DOWN50", "DOWN25", "DOWN10", "START", "LOSS25", "LOSS50")
OWNER_ORDER = PARTNER_ORDER


@dataclass(frozen=True)
class Message:
    text: str
    sticker: Optional[str] = None      # file name in python-engine/assets
    emoji: str = ""                    # the sticker's emoji (Telegram's label for it)
    bold: bool = False


def _congrats(pct: int) -> str:
    return f"Congratulations, you are {pct}% positive from starting amount. Let us keep it that way."


PARTNER = {
    "UP25": Message(_congrats(25), "partner-confetti.webp", "🎊"),
    "UP50": Message(_congrats(50), "partner-confetti.webp", "🎊"),
    "DOWN50": Message("You are at 50% profit. Please sell it all and take a 5 minute breather.",
                      "partner-stop.webp", "🛑", bold=True),
    "DOWN25": Message("You are at 25% profit. Please sell everything and conserve profit.",
                      "partner-radiation.webp", "☢️", bold=True),
    "DOWN10": Message("You are at 10% profit. You are in danger. Please sell everything and conserve profit.",
                      "partner-fire.webp", "🔥", bold=True),
    "START": Message("You are back at your starting amount. Please take a break or stop for the day.",
                     "partner-sigh.webp", "😔", bold=True),
    "LOSS25": Message("You are down 25%. Please take a break.", "partner-danger.webp", "☢️", bold=True),
    "LOSS50": Message("Please stop for the day and save money for tomorrow. No need to recover. "
                      "The day seems to be going for a toss. Let's stop.", "partner-blast.webp", "💥", bold=True),
}

OWNER = {
    "UP25": Message("Partner has crossed 25% in profit. Please congratulate him.", bold=True),
    "UP50": Message("Partner has crossed 50% in profit. Please congratulate him.", bold=True),
    "DOWN50": Message("The profit of the partner has fallen back to 50%. Please ask them to sell and take a "
                      "5 minute breather.", bold=True),
    "DOWN25": Message("The profit of the partner is falling below 25%. Please call and stop them.",
                      "partner-radiation.webp", "☢️", bold=True),
    "DOWN10": Message("The profit of the partner has fallen back to 10%. They are in danger. Please call and "
                      "stop them.", bold=True),
    "START": Message("Partner has reached the starting amount again. They should take a break or stop for the day.",
                     bold=True),
    "LOSS25": Message("Warning: the partner is down 25% of the starting amount. Please call them.", bold=True),
    "LOSS50": Message("The partner has lost 50% of the starting amount. Please call and stop them for the day.",
                      bold=True),
}


def start_band(start: float) -> float:
    """How near the start counts as "back at the start": 5% of it, at most Rs 2,000."""
    return min(START_BAND_SHARE * start, START_BAND_CAP)


@dataclass
class Levels:
    """One day's level state. ``armed``: whether each level may fire now; ``arm_at``: for a warning told on a fall
    (and START), the share the P&L must rise past (on ``up`` values) before it may fire again; ``told``: how many
    times each fired today (a message key part)."""
    day: str
    start: Optional[float] = None
    armed: dict = field(default_factory=dict)
    arm_at: dict = field(default_factory=dict)
    told: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name in UP_LEVELS:
            self.armed.setdefault(name, True)             # the day starts at 0, under every rise
        for name, level in DOWN_LEVELS.items():
            self.armed.setdefault(name, False)            # armed once the day has been over the level
            self.arm_at.setdefault(name, level)
        self.armed.setdefault("START", False)
        self.arm_at.setdefault("START", START_ARM)
        for name in LOSS_LEVELS:
            self.armed.setdefault(name, True)

    def to_json(self) -> dict:
        return {"day": self.day, "start": self.start, "armed": self.armed, "arm_at": self.arm_at, "told": self.told}

    @classmethod
    def from_json(cls, data: dict) -> "Levels":
        return cls(day=str(data["day"]), start=data.get("start"), armed=dict(data.get("armed") or {}),
                   arm_at={k: float(v) for k, v in (data.get("arm_at") or {}).items()},
                   told={k: int(v) for k, v in (data.get("told") or {}).items()})


def _ok(x: Optional[float]) -> bool:
    return x is not None and math.isfinite(x)


def step(levels: Levels, start: Optional[float], up: Optional[float], down: Optional[float]) -> list:
    """Move the day's levels with a new reading and return the levels that fired now, in no particular order.

    ``start``: the day's starting amount. ``up``: the day's P&L in rupees with open trades at their displayed bids
    (None when a bid is missing). ``down``: the same with the last traded price where a bid is missing (None when
    even that is unknown). Changes ``levels`` in place."""
    if not _ok(start) or start <= 0:
        return []
    if not _ok(down):
        down = up
    if not _ok(up) and not _ok(down):
        return []
    rebase = levels.start is not None and abs(start - levels.start) > 0.5
    levels.start = start
    p_up = up / start if _ok(up) else None
    p_dn = down / start if _ok(down) else None
    fired = []

    # Rises: congratulations (on bid values only), then what a rise re-arms.
    for name, level in UP_LEVELS.items():
        if levels.armed[name] and p_up is not None and p_up > level and not rebase:
            fired.append(name)
            levels.armed[name] = False
        elif not levels.armed[name] and p_dn is not None and p_dn <= level - BUFFER:
            levels.armed[name] = True
    if p_up is not None:
        for name in DOWN_LEVELS:
            if not levels.armed[name] and p_up > levels.arm_at[name]:
                levels.armed[name] = True
        if not levels.armed["START"] and p_up >= levels.arm_at["START"]:
            levels.armed["START"] = True
        for name, level in LOSS_LEVELS.items():
            if not levels.armed[name] and p_up >= level + BUFFER:
                levels.armed[name] = True

    # Falls: warnings (on the best value there is).
    if p_dn is not None:
        for name, level in DOWN_LEVELS.items():
            if levels.armed[name] and p_dn <= level:
                levels.armed[name] = False
                levels.arm_at[name] = level + BUFFER
                if not rebase:
                    fired.append(name)
        if levels.armed["START"] and down <= start_band(start):
            levels.armed["START"] = False
            if not rebase:
                fired.append("START")
        for name, level in LOSS_LEVELS.items():
            if levels.armed[name] and p_dn <= level:
                levels.armed[name] = False
                if not rebase:
                    fired.append(name)
    for name in fired:
        levels.told[name] = levels.told.get(name, 0) + 1
    return fired


def for_partner(fired: list) -> Optional[str]:
    """The one level the partner hears for this tick: the most severe that has a partner message."""
    named = [n for n in PARTNER_ORDER if n in fired]
    return named[-1] if named else None


def for_owner(fired: list) -> Optional[str]:
    named = [n for n in OWNER_ORDER if n in fired]
    return named[-1] if named else None


def still_true(name: str, start: Optional[float], up: Optional[float], down: Optional[float]) -> bool:
    """At send time (the outbox may send a little later): whether the level is still the news. A congratulation
    goes only while the P&L has not fallen back past the buffer; a warning only while it has not climbed back past
    the buffer."""
    if not _ok(start) or start <= 0:
        return False
    value = down if _ok(down) else up
    if not _ok(value):
        return False
    share = value / start
    if name in UP_LEVELS:
        return share > UP_LEVELS[name] - BUFFER
    if name in DOWN_LEVELS:
        return share <= DOWN_LEVELS[name] + BUFFER
    if name in LOSS_LEVELS:
        return share <= LOSS_LEVELS[name] + BUFFER
    if name == "START":
        return value <= start_band(start) + BUFFER * start
    return False

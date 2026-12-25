"""Teacher Execution: the days NSE and BSE are closed (NIFTY and SENSEX options trade on the same days).

Saturdays, Sundays and the holidays below. On these days the trader opens no Zerodha session, the reader does not
hurry in the channel and the evening check has nothing to do. An evening Muhurat session is not a trading day here.

2026: NSE/CMTR/72260 and the list Sentinel's engine uses (market_calendar.NSE_HOLIDAYS_STATIC; a test compares them).
2027: NSE circulars FAOP78112 and CMTR78111 and BSE notice 20261222-8, all of 22 December 2026, read through
Zerodha's holiday page, which gives both exchanges, and three reports on 25 December 2026: every date agreed.

The exchanges can move a holiday (Id, Bakri Id and Muharram follow the moon) by a circular: change the date here.
They publish the next year's list around 22 December: add it here and raise LAST_YEAR.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

LAST_YEAR = 2027                              # the last year whose holidays are below
ASK_FROM = (12, 20)                           # from this day of LAST_YEAR the owner is asked for the next list

HOLIDAYS = {
    date(2026, 1, 15): "Municipal election in Maharashtra",
    date(2026, 1, 26): "Republic Day",
    date(2026, 3, 3): "Holi",
    date(2026, 3, 26): "Ram Navami",
    date(2026, 3, 31): "Mahavir Jayanti",
    date(2026, 4, 3): "Good Friday",
    date(2026, 4, 14): "Ambedkar Jayanti",
    date(2026, 5, 1): "Maharashtra Day",
    date(2026, 5, 28): "Bakri Id",
    date(2026, 6, 26): "Muharram",
    date(2026, 9, 14): "Ganesh Chaturthi",
    date(2026, 10, 2): "Gandhi Jayanti",
    date(2026, 10, 20): "Dussehra",
    date(2026, 11, 10): "Diwali Balipratipada",
    date(2026, 11, 24): "Guru Nanak Jayanti",
    date(2026, 12, 25): "Christmas",
    date(2027, 1, 26): "Republic Day",
    date(2027, 3, 10): "Id-ul-Fitr",
    date(2027, 3, 22): "Holi",
    date(2027, 3, 26): "Good Friday",
    date(2027, 4, 14): "Ambedkar Jayanti",
    date(2027, 4, 15): "Ram Navami",
    date(2027, 4, 19): "Mahavir Jayanti",
    date(2027, 5, 17): "Bakri Id",
    date(2027, 6, 16): "Muharram",
    date(2027, 10, 29): "Diwali Laxmi Pujan",
}


def closed(day: date) -> Optional[str]:
    """Why the market is closed on this day; None when it trades. A year not listed yet has no holidays here."""
    return HOLIDAYS.get(day) or ("weekend" if day.weekday() >= 5 else None)


def market_day(day: date) -> bool:
    return closed(day) is None


def next_market_day(day: date) -> date:
    day += timedelta(days=1)
    while not market_day(day):
        day += timedelta(days=1)
    return day


def list_ends(day: date) -> bool:
    """Is it time to ask for the next year's list?"""
    return day >= date(LAST_YEAR, *ASK_FROM)

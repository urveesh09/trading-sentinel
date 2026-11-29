# Owner rule, 2026-11-29: no Rs 1,250 limit in SENSEX expiry research

The owner ordered the SENSEX Rs 1,250 one-lot limit removed. This overrides the
EN594 and EN604 advice to keep it, for **research** use.

* New SENSEX CROSS work uses [cross_open.py](cross_open.py). It has no price
  limit inside the signal and no switch to restore one.
* A matching study must not put the limit back later through a per-ticket cap.
  55 of the 121 cue lots cost more than Rs 2,500 at the signal price, so the old
  native Rs 2,500 ticket (`intent44.CAP`) would silently drop them. Use the
  shared Rs 10,000 daily loss allowance and available cash only.
* Frozen history keeps the limit: `policies14.py`, EN608's CROSS1250 and the
  EN584 forward books are hash-bound and are not edited. CROSS1250 stays as the
  control.
* **Nothing live changes.** P21/CROSS is not in the runtime. E03.2's separate
  Rs 1,250 call / Rs 2,500 put ticket in `python-engine/expiry_e02.py` sizes
  tickets on both indices and was not touched; that needs its own owner order.

Removing the limit is an activity change, not evidence of profit. The uncapped
book was +Rs 9,537.92 normal and -Rs 4,941.22 strict (exposed dates).

## Check (signals only, nothing priced)

[check_open.py](check_open.py) rebuilds all 63 exposed SENSEX dates: 121 cues on
57 dates, equal to EN608's frozen CROSS_OPEN; all 7 old cues kept, 114 added, none
moved. Run it with the Python and `PYTHONPATH` in the EN604 checkpoint. Same
author; no independent validator. Dev only, not committed, pushed or deployed.

## Fill timing found while checking

On 60-second tapes whose decisions fall on the minute, `bar_replay.simulate`
skips the bar that starts at the decision. Its next opening is 60 s later.
Counted in the saved books: SENSEX CROSS_OPEN 89/89 buys and 89/89 sells (base
normal setting), EN584's base normal books (E03.2 and P21) 53/53 and 53/53. NIFTY
PHASE1 buys vary (9 to 59 s), its sells are 15/15 at 60 s. So:

* "normal" is the price one minute **after** the signal plus one tick;
* "strict" is the worse of the signal price and that later price;
* neither is the price right after the signal. Stops and targets also sell 60 s late.

This is a conservative timing choice, not leakage: no future price is used. It
means the normal/strict gap does not bound a prompt fill. The bar starting at the
decision second exists for all 121 cue contracts. Local 1-second rows in the
first 6 s exist for only 11 of 121 (11 dates). Presence was counted; no price in
those rows was read or scored.

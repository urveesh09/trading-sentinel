# Preserved invalid depth diagnostic and corrected version

The committed depth24 first run is INVALID for timing comparisons. Its immediate arm queried at
arrival and required a packet with receipt >=arrival while selecting receipt <=arrival. Fractional
packet times make that effectively impossible. Delayed arms incorrectly reused original arrival
as their lower bound. This is a diagnostic bug,not a strategy or ledger result. Preserve its source,
freeze,started and results receipts byte-for-byte. No strategy profit was computed by that harness.

Before rerunning,depth24b fixes the measurement uniformly: each arm has its own actual arrival
(decision+1s for immediate;decision+1+5s resting+1/5s assumed cancel acknowledgement for others).
Use the first fresh packet received at or after that arrival,within a2-second wait bound. Freshness
is evaluated at the packet's receipt,using its exchange timestamp;2seconds maximum. Later packets
are eligible only when actually received. No passive fill is asserted and no replacement is sent
before its assumed acknowledgement. Report arrival,actual receipt and read bound independently.

Preserve the original diagnostic's full-universe contract selection. This remains an intention-level
fillability check,not strategy P&L,exchange fills,or an order acknowledgement/cancel model. No new
parameter or price limit is selected from outcomes. New source/test/data freeze committed before
the corrected one-time diagnostic. The candle score and its frozen source remain unchanged.

"""Integer-paise, event-sourced loss, inventory and segregated cash.

Promoted from the frozen EN421 capital39.py. Historical studies still import
their unchanged archived copy.
"""
from dataclasses import dataclass, field


MODES = ("LEGACY_TURNOVER", "WHOLE_CAMPAIGN", "FIFO_LOT")


def split(amount, count):
    quotient, remainder = divmod(amount, count)
    return [quotient + (index < remainder) for index in range(count)]


@dataclass
class Campaign:
    lots: list[int] = field(default_factory=list)
    original: int = 0
    bought: int = 0
    realized: int = 0
    gross_loss: int = 0


@dataclass
class Order:
    campaign: str
    remaining: int
    unit_reserve: int = 0
    first_fill: bool = True


class Ledger:
    """A contiguous confirmation journal. A gap/conflict suspends admissions.

    Buy reserves bind each unfilled lot's maximum all-in debit. The tariff must
    charge a fixed fee only on the first positive execution of an order.
    Exit cash escrow holds at most one fixed charge per remaining lot.
    """

    def __init__(self, cash, allowance, mode, slots, fixed_exit, tariff, segment):
        if mode not in MODES or slots not in (1, 2) or not 0 <= allowance <= min(1_000_000, cash):
            raise ValueError("Invalid opening budget or policy")
        if any(type(value) is not int for value in (cash, allowance, fixed_exit)) or fixed_exit < 0:
            raise ValueError("Use nonnegative integer paise")
        self.config = (cash, allowance, mode, slots, fixed_exit, tariff, segment)
        self.opening = self.cash = cash
        self.allowance, self.mode, self.slots = allowance, mode, slots
        self.fixed_exit, self.tariff, self.segment = fixed_exit, tariff, segment
        self.quarantine = self.turnover = self.fixed_paid = 0
        self.campaigns, self.buys, self.sells = {}, {}, {}
        self.orders = set()
        self.buy_intents = 0
        self.journal = []
        self.suspended = False

    def active(self):
        return {key for key, campaign in self.campaigns.items() if campaign.lots} | {
            order.campaign for order in self.buys.values()
        }

    def amounts(self):
        open_lots = sum(len(campaign.lots) for campaign in self.campaigns.values())
        open_cost = sum(sum(campaign.lots) for campaign in self.campaigns.values())
        pending = sum(order.remaining * order.unit_reserve for order in self.buys.values())
        pending_exit = self.fixed_exit * sum(order.remaining for order in self.buys.values())
        exit_reserve = self.fixed_exit * open_lots
        gross_loss = sum(campaign.gross_loss for campaign in self.campaigns.values())
        if self.mode == "LEGACY_TURNOVER":
            used = self.turnover + self.fixed_paid + pending + pending_exit + exit_reserve
            loss = gross_loss
        elif self.mode == "FIFO_LOT":
            loss = gross_loss
            used = loss + open_cost + pending + pending_exit + exit_reserve
        else:
            active = self.active()
            loss = sum(max(0, -campaign.realized) for key, campaign in self.campaigns.items() if key not in active)
            retained = sum(campaign.original + campaign.bought * self.fixed_exit
                           for key, campaign in self.campaigns.items() if key in active)
            used = loss + retained + pending + pending_exit
        return dict(used=used, open_cost=open_cost, pending=pending, exit_reserve=exit_reserve,
                    pending_exit=pending_exit, loss=loss, gross_lot_loss=gross_loss,
                    free=self.cash - self.quarantine - pending - pending_exit - exit_reserve)

    def can_buy(self, campaign, count, unit_reserve):
        if (self.suspended or not self.tariff or not self.segment or self.buy_intents >= 12 or
                type(count) is not int or type(unit_reserve) is not int or count <= 0 or unit_reserve <= 0):
            return False
        active = self.active()
        if campaign not in active and (campaign in self.campaigns or len(active) >= self.slots or len(active.union(self.campaigns)) >= 6):
            return False
        if any(order.campaign == campaign for order in self.sells.values()):
            return False
        amount = count * (unit_reserve + self.fixed_exit)
        limits = self.amounts()
        return amount <= min(limits["free"], self.allowance - limits["used"])

    def buy_intent(self, order, campaign, count, unit_reserve):
        if order in self.orders or not self.can_buy(campaign, count, unit_reserve):
            raise ValueError("Buy admission denied")
        self.orders.add(order)
        self.buys[order] = Order(campaign, count, unit_reserve)
        self.buy_intents += 1

    def sell_intent(self, order, campaign, count):
        if order in self.orders or campaign not in self.campaigns or count <= 0:
            raise ValueError("Invalid sell intent")
        committed = sum(o.remaining for o in self.sells.values() if o.campaign == campaign)
        if count + committed > len(self.campaigns[campaign].lots):
            raise ValueError("Sale exceeds confirmed inventory")
        self.orders.add(order)
        self.sells[order] = Order(campaign, count)

    def buy_fill(self, order, count, gross, fee):
        o = self.buys[order]
        pending = sum(1 for key in self.active() if key not in self.campaigns)
        if o.campaign not in self.campaigns and len(self.campaigns) + pending > 6:
            raise ValueError("Campaign count exceeded")
        if not 0 < count <= o.remaining or gross <= 0 or fee < 0 or gross + fee > count * o.unit_reserve:
            raise ValueError("Buy confirmation exceeds reserve")
        campaign = self.campaigns.setdefault(o.campaign, Campaign())
        cost = gross + fee
        campaign.lots.extend(split(cost, count))
        campaign.original += cost
        campaign.bought += count
        self.cash -= cost
        self.turnover += cost
        self.consume(self.buys, order, count)

    def sell_fill(self, order, count, gross, variable_fee, fixed_fee):
        o = self.sells[order]
        if (not 0 < count <= o.remaining or not 0 <= variable_fee <= gross or
                not 0 <= fixed_fee <= self.fixed_exit or (fixed_fee and not o.first_fill)):
            raise ValueError("Sell confirmation exceeds tariff or inventory")
        campaign = self.campaigns[o.campaign]
        costs = campaign.lots[:count]
        sale = gross - variable_fee - fixed_fee
        proceeds = split(sale, count)
        campaign.gross_loss += sum(max(0, cost - received) for cost, received in zip(costs, proceeds))
        campaign.realized += sale - sum(costs)
        self.quarantine += sum(max(0, received - cost) for cost, received in zip(costs, proceeds))
        del campaign.lots[:count]
        self.cash += sale
        self.fixed_paid += fixed_fee
        self.consume(self.sells, order, count)

    @staticmethod
    def consume(orders, order, count):
        current = orders[order]
        current.remaining -= count
        current.first_fill = False
        if current.remaining == 0:
            del orders[order]

    def cancel(self, order):
        # Called only on confirmed cancellation, with all preceding fills supplied.
        orders = self.buys if order in self.buys else self.sells
        del orders[order]

    def apply(self, sequence, operation, *args):
        event = (operation, *args)
        if 0 <= sequence < len(self.journal) and event == self.journal[sequence]:
            return False
        if sequence != len(self.journal):
            self.suspended = True
            raise ValueError("Missing or conflicting confirmation")
        if operation not in ("buy_intent", "buy_fill", "sell_intent", "sell_fill", "cancel"):
            raise ValueError("Unknown ledger event")
        for value in args:
            if type(value) not in (str, int):
                raise ValueError("Invalid event field")
        getattr(self, operation)(*args)
        self.journal.append(event)
        amounts = self.amounts()
        if amounts["used"] > self.allowance or amounts["free"] < 0:
            raise AssertionError("Risk or cash invariant failed")
        return True

    def record(self, operation, *args):
        self.apply(len(self.journal), operation, *args)

    def snapshot(self):
        return dict(config=self.config, journal=list(self.journal), suspended=self.suspended)

    @classmethod
    def restore(cls, snapshot):
        ledger = cls(*snapshot["config"])
        for sequence, event in enumerate(snapshot["journal"]):
            ledger.apply(sequence, *event)
        ledger.suspended = snapshot["suspended"]
        return ledger

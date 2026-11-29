from types import SimpleNamespace as NS
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from attribution import intrinsic, loss_identity, persist
from docs.research.simulation.expiry_replay.bars import Bar


def bar(clock, p, volume=1):
    return Bar(clock, clock+1, p, p, p, p, volume)


class AttributionTests(TestCase):
    def setup_case(self):
        self.spec = NS(lot=65, order=1, sell_rate=.001)
        self.contract = "NIFTY-2026-11-17-100-CE"
        self.minute = NS(minute=[2, 3], symbols=[self.contract], q=np.array([[[10, 10, 10, 10]], [[8, 8, 8, 8]]]))
        self.meta = {2: {"strike": 100, "type": "CE"}}
        self.orders = [dict(side="BUY", i=0, units=65, premium=1005*65, fees=100, contract=self.contract),
                       dict(side="SELL", i=1, decision_i=1, units=65, premium=795*65, fees=100, contract=self.contract)]

    def test_observed_intrinsic_and_friction_reconcile_cash(self):
        self.setup_case()
        native = NS(spot=1, options=self.meta, meta=self.meta,
                    starts={1: (60, 120), 2: (60, 120)},
                    raw={1: [bar(60, 99), bar(120, 101)], 2: [bar(60, 10), bar(120, 8)]})
        row = loss_identity(native, self.minute, self.orders)
        self.assertEqual(row["attribution"], "INTRINSIC_GAIN_AND_EXTRINSIC_LOSS")
        self.assertEqual(row["components"], dict(intrinsic=6500, extrinsic=-19500, fill_friction=-650, charges=-200))
        self.assertEqual(row["net"], -13850)
        native.raw[2][1] = bar(120, 8.05)
        self.assertEqual(loss_identity(native, self.minute, self.orders)["attribution"],
                         "UNKNOWN_EXACT_MODEL_CLOCK_OR_TRADE_OPEN")
        self.assertEqual((intrinsic(101, 100, -1), intrinsic(98, 100, -1)), (0, 200))

    def test_stale_option_resets_witness_and_thresholds_stay_fixed(self):
        self.setup_case()
        native = NS(spot=1, options=self.meta, meta=self.meta, spec=NS(tick_paise=5))
        def view(_, clock, *args):
            return NS(latest=lambda token: bar(clock-2 if clock != 80 else clock-3,
                       (99 if clock == 60 else 102) if token == 1 else (10 if clock == 60 else 8)))
        with patch("attribution.BarView", side_effect=view):
            row = persist(native, self.minute, self.spec, self.orders)
        self.assertEqual(row["first_change_clock"], {"30": 110, "60": 140})
        self.assertEqual(row["observed_seconds"], 117)

    def test_no_native_marks_cannot_be_reported_as_no_damage(self):
        self.setup_case()
        self.assertEqual(persist(None, self.minute, self.spec, self.orders), {"status": "NO_NATIVE_TAPE"})
        self.orders[-1]["units"] *= 2
        self.assertEqual(persist(NS(), self.minute, self.spec, self.orders),
                         {"status": "NOT_ONE_INITIAL_AND_ONE_LOT_SALE"})

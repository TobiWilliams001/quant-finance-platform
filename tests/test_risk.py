import unittest

import pandas as pd

from quantrisk.analytics.risk import RiskAnalytics


class MaxDrawdownTest(unittest.TestCase):
    def setUp(self):
        self.risk = RiskAnalytics()

    def test_peak_on_the_first_day_is_counted(self):
        result = self.risk.calculate_max_drawdown(pd.Series([100.0, 80.0, 90.0]))
        self.assertAlmostEqual(result["max_drawdown"], -0.20)
        self.assertEqual(result["max_drawdown_start"], 0)
        self.assertEqual(result["max_drawdown_trough"], 1)

    def test_recovery_ends_the_drawdown(self):
        result = self.risk.calculate_max_drawdown(pd.Series([100.0, 120.0, 90.0, 110.0, 130.0]))
        self.assertAlmostEqual(result["max_drawdown"], -0.25)
        self.assertEqual(result["max_drawdown_start"], 1)
        self.assertEqual(result["max_drawdown_trough"], 2)
        self.assertEqual(result["max_drawdown_end"], 4)

    def test_rising_prices_have_no_drawdown(self):
        result = self.risk.calculate_max_drawdown(pd.Series([100.0, 101.0, 105.0]))
        self.assertEqual(result["max_drawdown"], 0)


if __name__ == "__main__":
    unittest.main()

import unittest

import numpy as np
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


class ValueAtRiskTest(unittest.TestCase):
    def setUp(self):
        self.risk = RiskAnalytics()
        self.returns = pd.Series(np.linspace(-0.10, 0.10, 201))

    def test_historical_var_is_the_loss_percentile(self):
        var = self.risk.calculate_var(self.returns, [0.95])
        self.assertAlmostEqual(var[0.95], -0.09)

    def test_cvar_is_the_mean_of_the_tail(self):
        cvar = self.risk.calculate_cvar(self.returns, [0.95])
        self.assertAlmostEqual(cvar[0.95], -0.095)

    def test_cvar_is_never_better_than_var(self):
        for level in (0.90, 0.95, 0.99):
            var = self.risk.calculate_var(self.returns, [level])[level]
            cvar = self.risk.calculate_cvar(self.returns, [level])[level]
            self.assertLessEqual(cvar, var)


if __name__ == "__main__":
    unittest.main()

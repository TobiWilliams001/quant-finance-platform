import math
import unittest

from scipy.stats import norm

from quantrisk.analytics.options import BlackScholesModel

# Hull, Options, Futures and Other Derivatives: S=42, K=40, r=10%, sigma=20%,
# six months to expiry gives a call of 4.76 and a put of 0.81.
HULL = dict(S=42.0, K=40.0, T=0.5, r=0.10, sigma=0.20)


class BlackScholesPriceTest(unittest.TestCase):
    def setUp(self):
        self.bs = BlackScholesModel()

    def test_matches_the_textbook_example(self):
        self.assertAlmostEqual(self.bs.black_scholes_price(**HULL, option_type="call"), 4.76, places=2)
        self.assertAlmostEqual(self.bs.black_scholes_price(**HULL, option_type="put"), 0.81, places=2)

    def test_put_call_parity_holds(self):
        for S in (80.0, 100.0, 120.0):
            for T in (0.1, 1.0, 2.0):
                for sigma in (0.1, 0.3, 0.6):
                    call = self.bs.black_scholes_price(S, 100.0, T, 0.05, sigma, "call")
                    put = self.bs.black_scholes_price(S, 100.0, T, 0.05, sigma, "put")
                    self.assertAlmostEqual(call - put, S - 100.0 * math.exp(-0.05 * T), places=10)

    def test_expired_option_is_worth_its_payoff(self):
        self.assertEqual(self.bs.black_scholes_price(110.0, 100.0, 0.0, 0.05, 0.2, "call"), 10.0)
        self.assertEqual(self.bs.black_scholes_price(110.0, 100.0, 0.0, 0.05, 0.2, "put"), 0.0)


class GreeksTest(unittest.TestCase):
    def setUp(self):
        self.bs = BlackScholesModel()
        self.call = self.bs.calculate_greeks(**HULL, option_type="call")
        self.put = self.bs.calculate_greeks(**HULL, option_type="put")

    def test_call_delta_is_n_of_d1(self):
        S, K, T, r, sigma = HULL.values()
        d1 = (math.log(S / K) + (r + sigma**2 / 2) * T) / (sigma * math.sqrt(T))
        self.assertAlmostEqual(self.call["delta"], norm.cdf(d1), places=10)

    def test_put_delta_is_call_delta_minus_one(self):
        self.assertAlmostEqual(self.put["delta"], self.call["delta"] - 1, places=10)

    def test_gamma_and_vega_match_for_calls_and_puts(self):
        self.assertAlmostEqual(self.call["gamma"], self.put["gamma"], places=10)
        self.assertAlmostEqual(self.call["vega"], self.put["vega"], places=10)

    def test_vega_is_the_price_change_per_volatility_point(self):
        bumped = dict(HULL, sigma=HULL["sigma"] + 0.0001)
        change = self.bs.black_scholes_price(**bumped) - self.bs.black_scholes_price(**HULL)
        self.assertAlmostEqual(self.call["vega"], change / 0.0001 / 100, places=4)


class ImpliedVolatilityTest(unittest.TestCase):
    def setUp(self):
        self.bs = BlackScholesModel()

    def test_recovers_the_volatility_that_produced_the_price(self):
        for sigma in (0.1, 0.25, 0.5, 0.9):
            for option_type in ("call", "put"):
                price = self.bs.black_scholes_price(100.0, 100.0, 1.0, 0.05, sigma, option_type)
                implied = self.bs.implied_volatility(price, 100.0, 100.0, 1.0, 0.05, option_type)
                self.assertAlmostEqual(implied, sigma, places=3)


if __name__ == "__main__":
    unittest.main()

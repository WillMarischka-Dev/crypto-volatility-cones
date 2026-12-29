import unittest
from vol_cones import (
    build_volatility_cone,
    close_to_close_vol,
    garman_klass_vol,
    generate_synthetic_ohlcv,
    parkinson_vol,
    yang_zhang_vol,
)
from vol_cones.cli import run_cli


class TestVolatilityCones(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = generate_synthetic_ohlcv(days=360, seed=41)

    def test_all_estimators_positive_and_finite(self):
        for fn in (close_to_close_vol, parkinson_vol, garman_klass_vol, yang_zhang_vol):
            s = fn(self.df, window=30).dropna()
            self.assertGreater(len(s), 200)
            self.assertTrue((s > 0).all())

    def test_cone_monotonic_percentiles(self):
        cone = build_volatility_cone(self.df, windows=[7, 14, 30, 60, 90], estimator="yang_zhang")
        self.assertEqual(len(cone), 5)
        for _, r in cone.iterrows():
            self.assertLessEqual(r["min"], r["p10"])
            self.assertLessEqual(r["p10"], r["p25"])
            self.assertLessEqual(r["p25"], r["median"])
            self.assertLessEqual(r["median"], r["p75"])
            self.assertLessEqual(r["p75"], r["p90"])
            self.assertLessEqual(r["p90"], r["max"])
            self.assertTrue(0.0 <= r["current_pct_rank"] <= 100.0)

    def test_cli_offline(self):
        out = run_cli(["--symbol", "SOLUSDT", "--days", "300", "--offline"])
        self.assertIn("Crypto Volatility Cone", out)
        self.assertIn("yang_zhang", out)


if __name__ == "__main__":
    unittest.main()

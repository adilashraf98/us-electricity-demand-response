import unittest
from zipfile import ZipFile

import numpy as np
import pandas as pd
from pandas.testing import assert_series_equal

from src.build_panel import divide, summarize
from src.clean_data import deduplicate, numeric, read_sheet
from src.download_data import ROOT
from src.econometric_analysis import design, fit


class DataTests(unittest.TestCase):
    def test_missing_tokens_and_zero(self):
        source = pd.Series([".", " ", "0", "1,250", None])
        assert_series_equal(numeric(source), pd.Series([np.nan, np.nan, 0., 1250., np.nan]))
        with self.assertRaises(ValueError):
            numeric(pd.Series(["unexpected"]))

    def test_min_count_and_positive_denominators(self):
        frame = pd.DataFrame({"state":["CA","CA","NY"], "year":[2025]*3, "value":[np.nan,np.nan,0.]})
        values = summarize(frame, ["value"]).value
        self.assertTrue(np.isnan(values.loc[("CA", 2025)]))
        self.assertEqual(values.loc[("NY", 2025)], 0.)
        self.assertTrue(divide(pd.Series([1., 1.]), pd.Series([0., -1.])).isna().all())

    def test_conflicting_grain_fails_but_audited_splits_survive(self):
        rows = pd.DataFrame({"key":[1,1], "value":[1.,2.]})
        with self.assertRaises(ValueError):
            deduplicate(rows, ["key"], ["value"])
        kept, removed = deduplicate(rows, ["key"], ["value"], rows.key.eq(1))
        self.assertEqual((len(kept), removed), (2, 0))
        kept, removed = deduplicate(rows.assign(value=1.), ["key"], ["value"])
        self.assertEqual((len(kept), removed), (1, 1))

    def test_legacy_and_new_workbooks(self):
        for year, expected_ba in [(2013, False), (2025, True)]:
            path = ROOT / "data/raw" / f"f861{year}.zip"
            if not path.exists():
                self.skipTest(f"Integration fixture {path.name} absent")
            with ZipFile(path) as archive:
                dr, fields = read_sheet(archive, "dr", year)
                sales, _ = read_sheet(archive, "sales", year)
            self.assertEqual("ba" in dr, expected_ba)
            self.assertEqual(len(fields), 30)
            self.assertTrue(dr.year.eq(year).all())
            self.assertTrue(sales.accounts_total.gt(0).any())

    def test_published_benchmarks(self):
        path = ROOT / "outputs/tables/published_reconciliation.csv"
        if not path.exists():
            self.skipTest("Reproduce the research outputs before running this integration test")
        check = pd.read_csv(path)
        self.assertEqual(len(check), 107)
        self.assertTrue(check.within_rounding.all())


class ModelTests(unittest.TestCase):
    def test_twfe_and_cluster_covariance_match_independent_calculations(self):
        random = np.random.default_rng(1889)
        frame = pd.MultiIndex.from_product([list("ABCDE"), range(2017,2023)], names=["state","year"]).to_frame(index=False)
        frame["price"] = random.normal(size=len(frame)) + frame.year - 2020
        frame["outcome"] = 1.7 * frame.price + random.normal(size=len(frame)) + frame.state.map(ord)
        out, _, _, _ = fit(frame, "check", ["price"], outcome="outcome")
        demean = lambda series: series - series.groupby(frame.state).transform("mean") - series.groupby(frame.year).transform("mean") + series.mean()
        price = demean(frame.price)
        self.assertAlmostEqual(out.coefficient.iloc[0], price.dot(demean(frame.outcome)) / price.dot(price))
        matrix = design(frame, ["price"], ("state", "year")).to_numpy()
        bread = np.linalg.inv(matrix.T @ matrix)
        residual = frame.outcome.to_numpy() - matrix @ bread @ matrix.T @ frame.outcome.to_numpy()
        covariance = np.zeros_like(bread)
        for state in sorted(frame.state.unique()):
            mask = frame.state.eq(state)
            influence = bread @ matrix[mask].T @ residual[mask]
            covariance += np.outer(influence, influence)
        correction = 5/4 * 29/(30-matrix.shape[1])
        self.assertAlmostEqual(out.cluster_se.iloc[0], np.sqrt(correction * covariance[1, 1]))


if __name__ == "__main__":
    unittest.main()

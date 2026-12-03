import unittest
from datetime import date
from scripts.evaluate import evaluate


class EvaluationTest(unittest.TestCase):
    def row(self, **updates):
        return dict(id="test", agent="company_analyst", issued_date="2026-12-01",
                    target_date="2026-12-02", baseline="100", direction="up",
                    flat_threshold_pct="1", observed="103", observed_date="2026-12-02",
                    source_url="https://example.com/synthetic", **{}) | updates

    def test_correct_and_wrong(self):
        scores = evaluate([self.row(), self.row(id="two", direction="down")], date(2026, 12, 3))
        self.assertEqual(scores['company_analyst']['accuracy'], .5)

    def test_future_missing_wrong_date_excluded(self):
        for row in [self.row(target_date="2026-12-10"), self.row(observed=""), self.row(observed_date="2026-12-01")]:
            self.assertEqual(evaluate([row], date(2026, 12, 3))['company_analyst']['pending'], 1)

    def test_flat_boundary(self):
        self.assertEqual(evaluate([self.row(observed="101", direction="flat")], date(2026, 12, 3))['company_analyst']['correct'], 1)

    def test_invalid_inputs_rejected(self):
        for updates in [dict(baseline="0"), dict(observed="nan"), dict(flat_threshold_pct="-1"), dict(source_url=""), dict(target_date="2026-11-01")]:
            with self.assertRaises(ValueError):
                evaluate([self.row(**updates)], date(2026, 12, 3))
        with self.assertRaises(ValueError):
            evaluate([self.row(), self.row()], date(2026, 12, 3))

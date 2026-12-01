import unittest

import pandas as pd

from src.core import AhoCorasick
from src.data import RandomTextGenerator
from src.utils import AutomatonReport, ComplexityAnalyzer, Measurement


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.automaton = AhoCorasick(["he", "she", "his", "hers"])
        self.trace = self.automaton.step_by_step("ushers")
        self.report = AutomatonReport(self.automaton.trie)

    def test_tables_have_one_row_per_step(self):
        self.assertEqual(len(self.report.insertion(self.trace.insertion)), 12)
        self.assertEqual(len(self.report.failures(self.trace.failure)), 9)
        self.assertEqual(len(self.report.states()), 10)
        self.assertEqual(len(self.report.trace(self.trace.search)), 6)
        self.assertEqual(len(self.report.matches(self.trace.matches)), 3)

    def test_goto_matrix(self):
        matrix = self.report.goto_matrix()
        self.assertEqual(list(matrix.columns), ["e", "h", "i", "r", "s"])
        self.assertEqual(matrix.loc[0, "h"], 1)
        self.assertEqual(matrix.loc[0, "e"], "-")

    def test_failure_table_shows_candidates_and_rule(self):
        table = self.report.failures(self.trace.failure)
        she = table[table["estado"] == '5 "she"'].iloc[0]
        self.assertEqual(she["candidatos r"], "f(4) = 1")
        self.assertEqual(she["regra"], "g(1, e) = 2")

    def test_describe_state(self):
        self.assertEqual(self.report.describe_state(0), "0 ε")
        self.assertEqual(self.report.describe_state(5), '5 "she"')
        self.assertEqual(self.report.describe_state(None), "-")

    def test_empty_matches_keep_columns(self):
        self.assertEqual(list(AutomatonReport.matches([]).columns),
                         ["padrão", "índice", "início", "fim"])


class AnalyzerTest(unittest.TestCase):
    def setUp(self):
        self.analyzer = ComplexityAnalyzer(RandomTextGenerator(seed=1), repeats=1)

    def test_measure(self):
        result = self.analyzer.measure(["he", "she", "his", "hers"], "ushers")
        self.assertIsInstance(result, Measurement)
        self.assertEqual((result.n, result.m, result.z, result.states, result.sigma),
                         (6, 12, 3, 10, 5))
        self.assertAlmostEqual(result.ratio, result.total_ops / 21)
        self.assertEqual(len(result.to_row()), len(Measurement.COLUMNS))

    def test_experiments_return_frames_with_bounded_ratio(self):
        frames = [
            self.analyzer.vary_text_length([500, 1000], pattern_count=10),
            self.analyzer.vary_pattern_count([5, 20], text_length=1000),
            self.analyzer.vary_occurrences([1, 3], text_length=200),
        ]
        for frame in frames:
            self.assertEqual(list(frame.columns), list(Measurement.COLUMNS))
            self.assertTrue((frame["ops/(n+m+z)"] < 10).all())

    def test_unique_in_order(self):
        self.assertEqual(ComplexityAnalyzer.unique_in_order(["b", "a", "b", "c", "a"]),
                         ["b", "a", "c"])
        self.assertEqual(ComplexityAnalyzer.unique_in_order([]), [])

    def test_fit_recovers_exact_line(self):
        frame = pd.DataFrame([(1, 5), (2, 7), (3, 9), (4, 11)], columns=["x", "y"])
        fit = ComplexityAnalyzer.fit(frame, "x", "y")
        self.assertAlmostEqual(fit.slope, 2.0)
        self.assertAlmostEqual(fit.intercept, 3.0)
        self.assertAlmostEqual(fit.r2, 1.0)


if __name__ == "__main__":
    unittest.main()

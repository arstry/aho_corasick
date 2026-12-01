import unittest

from src.core import AhoCorasick


class StepByStepTest(unittest.TestCase):
    def setUp(self):
        self.automaton = AhoCorasick(["he", "she", "his", "hers"])
        self.trace = self.automaton.step_by_step("ushers")

    def test_insertion_has_one_step_per_pattern_char(self):
        self.assertEqual(len(self.trace.insertion), self.automaton.trie.total_pattern_length)
        created = [s for s in self.trace.insertion if s.created]
        self.assertEqual(len(created), len(self.automaton.trie) - 1)
        reused = [(s.pattern, s.char) for s in self.trace.insertion if not s.created]
        self.assertEqual(reused, [("his", "h"), ("hers", "h"), ("hers", "e")])
        terminals = [s.pattern for s in self.trace.insertion if s.terminal]
        self.assertEqual(terminals, ["he", "she", "his", "hers"])

    def test_failure_has_one_step_per_state_in_bfs_order(self):
        states = [s.state for s in self.trace.failure]
        self.assertEqual(states, [1, 3, 2, 6, 4, 8, 7, 5, 9])
        self.assertEqual(self.trace.bfs_order, states)
        she = next(s for s in self.trace.failure if s.state == 5)
        self.assertEqual((she.parent, she.char, she.candidates, she.fail, she.output_link),
                         (4, "e", [1], 2, 2))

    def test_search_trace(self):
        self.assertEqual(len(self.trace.search), 6)
        step_r = self.trace.search[4]
        self.assertEqual((step_r.char, step_r.failures, step_r.goto), ("r", [(5, 2)], (2, 8)))
        self.assertEqual([m.pattern for m in self.trace.matches], ["she", "he", "hers"])

    def test_rebuild_is_identical(self):
        before = [(s.fail, s.output_link, s.output) for s in self.automaton.trie.states]
        self.automaton.step_by_step("ushers")
        after = [(s.fail, s.output_link, s.output) for s in self.automaton.trie.states]
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()

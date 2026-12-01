import unittest

from src.core import AhoCorasick, FailureLinkBuilder, FailureRecorder, Trie


class FailureLinksTest(unittest.TestCase):
    def test_failure_function_of_the_paper(self):
        # Aho & Corasick (1975), fig. 1: f(1..9) = 0 0 0 1 2 0 3 0 3.
        trie = Trie(["he", "she", "his", "hers"])
        FailureLinkBuilder().build(trie)
        fails = [trie.state(i).fail for i in range(1, 10)]
        self.assertEqual(fails, [0, 0, 0, 1, 2, 0, 3, 0, 3])

    def test_output_links(self):
        trie = Trie(["he", "she", "his", "hers"])
        FailureLinkBuilder().build(trie)
        self.assertEqual(trie.state(5).output_link, 2)  # she -> he
        for state in (1, 2, 3, 4, 6, 7, 8, 9):
            self.assertIsNone(trie.state(state).output_link)

    def test_output_link_skips_non_terminal_fail(self):
        # bca: f = ca (não terminal), lig. saída = a (terminal).
        trie = Trie(["a", "ab", "bab", "bc", "bca", "c", "caa"])
        FailureLinkBuilder().build(trie)
        bca = trie.goto(trie.goto(trie.goto(0, "b"), "c"), "a")
        self.assertEqual(trie.label(trie.state(bca).fail), "ca")
        self.assertEqual(trie.label(trie.state(bca).output_link), "a")

    def test_stats(self):
        trie = Trie(["a", "ab", "bab", "bc", "bca", "c", "caa"])
        stats = FailureLinkBuilder().build(trie)
        self.assertEqual(stats.states, 11)
        self.assertEqual(stats.alphabet_size, 3)
        self.assertEqual(stats.failure_steps, 1)  # só em caa: f(9)=1 -> f(1)=0
        self.assertEqual(stats.table_scan, 33)
        self.assertEqual(sorted(stats.bfs_order), list(range(1, 11)))

    def test_bfs_order_is_by_depth(self):
        trie = Trie(["abcd", "bcd", "cd", "x"])
        stats = FailureLinkBuilder().build(trie)
        depths = [trie.state(s).depth for s in stats.bfs_order]
        self.assertEqual(depths, sorted(depths))

    def test_fail_is_longest_proper_suffix_that_is_a_prefix(self):
        patterns = ["abab", "baba", "bb", "aab", "abba"]
        trie = Trie(patterns)
        FailureLinkBuilder().build(trie)
        prefixes = [trie.label(s.id) for s in trie.states]
        for state in trie.states[1:]:
            label = trie.label(state.id)
            expected = next(label[k:] for k in range(1, len(label) + 1) if label[k:] in prefixes)
            self.assertEqual(trie.label(state.fail), expected, label)

    def test_recorder_sees_every_non_root_state_once(self):
        automaton = AhoCorasick(["a", "ab", "bab", "bc", "bca", "c", "caa"])
        recorder = FailureRecorder()
        automaton.build(recorder)
        self.assertEqual(sorted(s.state for s in recorder.steps), list(range(1, 11)))
        caa = next(s for s in recorder.steps if s.state == 10)
        self.assertEqual(caa.candidates, [1, 0])
        self.assertEqual(caa.fail, 1)


if __name__ == "__main__":
    unittest.main()

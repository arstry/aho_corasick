import unittest

from src.core import ROOT, Trie


class TrieTest(unittest.TestCase):
    def setUp(self):
        self.trie = Trie(["he", "she", "his", "hers"])

    def test_state_count_shares_prefixes(self):
        # Estados do artigo: 0..9 (ε, h, he, s, sh, she, hi, his, her, hers).
        self.assertEqual(len(self.trie), 10)
        self.assertEqual(self.trie.total_pattern_length, 12)

    def test_state_numbering_matches_the_paper(self):
        expected = ["", "h", "he", "s", "sh", "she", "hi", "his", "her", "hers"]
        self.assertEqual([self.trie.label(s.id) for s in self.trie.states], expected)

    def test_goto_and_depth(self):
        self.assertEqual(self.trie.goto(ROOT, "h"), 1)
        self.assertEqual(self.trie.goto(1, "e"), 2)
        self.assertIsNone(self.trie.goto(ROOT, "e"))
        self.assertIsNone(self.trie.goto(ROOT, "x"))
        self.assertEqual(self.trie.state(9).depth, 4)

    def test_outputs_and_parents(self):
        self.assertEqual(self.trie.state(5).output, [1])
        self.assertEqual(self.trie.state(4).output, [])
        self.assertEqual((self.trie.state(5).parent, self.trie.state(5).char), (4, "e"))
        self.assertIsNone(self.trie.root.parent)

    def test_children_are_alphabetical(self):
        self.assertEqual(self.trie.children(ROOT), [("h", 1), ("s", 3)])
        self.assertEqual(self.trie.children(1), [("e", 2), ("i", 6)])

    def test_alphabet(self):
        self.assertEqual(self.trie.alphabet, ["e", "h", "i", "r", "s"])

    def test_duplicate_pattern_reuses_state(self):
        index = self.trie.insert("he")
        self.assertEqual(index, 4)
        self.assertEqual(len(self.trie), 10)
        self.assertEqual(self.trie.state(2).output, [0, 4])

    def test_rejects_invalid_patterns(self):
        for invalid in ("", None, 42):
            with self.assertRaises(ValueError):
                self.trie.insert(invalid)  # type: ignore[arg-type]

    def test_unicode_patterns(self):
        trie = Trie(["ação", "açaí"])
        self.assertEqual(trie.label(trie.goto(trie.goto(ROOT, "a"), "ç")), "aç")
        self.assertEqual(len(trie), 7)


if __name__ == "__main__":
    unittest.main()

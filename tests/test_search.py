import random
import unittest

from src.core import AhoCorasick, CompositeObserver, OperationCounter, TraceRecorder


def brute_force(patterns, text):
    return sorted(
        (i, s, s + len(p) - 1)
        for i, p in enumerate(patterns)
        for s in range(len(text) - len(p) + 1)
        if text.startswith(p, s)
    )


def found(automaton, text):
    return sorted((m.pattern_index, m.start, m.end) for m in automaton.search(text))


class SearchTest(unittest.TestCase):
    def test_classic_example(self):
        matches = AhoCorasick(["he", "she", "his", "hers"]).search("ushers")
        self.assertEqual(
            [(m.pattern, m.start, m.end) for m in matches],
            [("she", 1, 3), ("he", 2, 3), ("hers", 2, 5)],
        )

    def test_matches_are_ordered_by_end_position(self):
        matches = AhoCorasick(["a", "ab", "bab", "bc", "bca", "c", "caa"]).search("abccab")
        ends = [m.end for m in matches]
        self.assertEqual(ends, sorted(ends))
        self.assertEqual(len(matches), 7)

    def test_against_brute_force(self):
        rng = random.Random(1)
        for trial in range(500):
            alphabet = "ab" if trial % 2 else "abc"
            patterns = [
                "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 5)))
                for _ in range(rng.randint(1, 8))
            ]
            text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 60)))
            with self.subTest(patterns=patterns, text=text):
                self.assertEqual(found(AhoCorasick(patterns), text), brute_force(patterns, text))

    def test_edge_cases(self):
        cases = [
            (["a"], ""),                      # texto vazio
            (["abc"], "ab"),                  # texto menor que o padrão
            (["x"], "abc"),                   # nenhuma ocorrência
            (["ab"], "a?b?ab"),               # caracteres fora do alfabeto
            (["aa"], "aaaa"),                 # sobreposição de um mesmo padrão
            (["a", "a"], "aa"),               # padrões duplicados
            (["ção", "ã"], "ação, não!"),    # Unicode
        ]
        for patterns, text in cases:
            with self.subTest(patterns=patterns, text=text):
                self.assertEqual(found(AhoCorasick(patterns), text), brute_force(patterns, text))

    def test_lazy_build_and_invalidation(self):
        automaton = AhoCorasick(["he"])
        self.assertFalse(automaton.is_built)
        self.assertEqual(len(automaton.search("she")), 1)
        self.assertTrue(automaton.is_built)
        automaton.add_pattern("she")
        self.assertFalse(automaton.is_built)
        self.assertEqual(len(automaton.search("she")), 2)

    def test_iter_search_is_lazy(self):
        iterator = AhoCorasick(["a"]).iter_search("a" * 1_000_000)
        self.assertEqual(next(iterator).end, 0)

    def test_operation_counts_respect_linear_bounds(self):
        patterns = ["a" * k for k in range(1, 6)]
        text = "a" * 200 + "b" + "a" * 200
        counter = OperationCounter()
        matches = AhoCorasick(patterns).search(text, counter)
        n, z = len(text), len(matches)
        self.assertEqual(counter.characters, n)
        self.assertEqual(counter.matches, z)
        self.assertLessEqual(counter.goto_steps, n)
        self.assertLessEqual(counter.failure_steps, n)  # amortizado
        self.assertLessEqual(counter.output_visits, z)  # cada visita emite >= 1
        self.assertLessEqual(counter.total, 5 * (n + z))

    def test_composite_observer_forwards_events(self):
        counter, recorder = OperationCounter(), TraceRecorder()
        AhoCorasick(["he", "she"]).search("ushe", CompositeObserver(counter, recorder))
        self.assertEqual(counter.characters, 4)
        self.assertEqual(len(recorder.steps), 4)
        self.assertEqual(counter.matches, 2)


if __name__ == "__main__":
    unittest.main()

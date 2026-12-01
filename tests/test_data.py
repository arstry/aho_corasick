import unittest

from src.data import CLASSIC, SAMPLES, RandomTextGenerator, find_sample, sample_keys


class SamplesTest(unittest.TestCase):
    def test_lookup_by_key(self):
        self.assertIs(find_sample("classico"), CLASSIC)
        self.assertEqual(sample_keys(), [s.key for s in SAMPLES])
        with self.assertRaises(KeyError):
            find_sample("inexistente")


class GeneratorTest(unittest.TestCase):
    def test_same_seed_same_output(self):
        a, b = RandomTextGenerator(seed=7), RandomTextGenerator(seed=7)
        self.assertEqual(a.text(100), b.text(100))
        self.assertEqual(a.patterns(5), b.patterns(5))

    def test_text_uses_only_the_alphabet(self):
        text = RandomTextGenerator(alphabet="xy").text(1000)
        self.assertEqual(len(text), 1000)
        self.assertTrue(all(char in "xy" for char in text))

    def test_patterns_respect_length_bounds(self):
        patterns = RandomTextGenerator().patterns(50, min_len=2, max_len=4)
        self.assertEqual(len(patterns), 50)
        self.assertTrue(all(2 <= len(p) <= 4 for p in patterns))

    def test_patterns_from_text_always_occur(self):
        generator = RandomTextGenerator()
        text = generator.text(500)
        for pattern in generator.patterns_from_text(text, 30):
            self.assertIn(pattern, text)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            RandomTextGenerator(alphabet="")
        with self.assertRaises(ValueError):
            RandomTextGenerator(alphabet="ação")
        with self.assertRaises(ValueError):
            RandomTextGenerator().patterns_from_text("abc", 1, max_len=8)


if __name__ == "__main__":
    unittest.main()

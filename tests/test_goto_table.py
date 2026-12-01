import unittest

import numpy as np

from src.core import NO_COLUMN, NO_STATE, Alphabet, GotoTable


class AlphabetTest(unittest.TestCase):
    def test_columns_follow_insertion_order_and_lookup_is_sorted(self):
        alphabet = Alphabet()
        self.assertEqual(alphabet.add("s"), 0)
        self.assertEqual(alphabet.add("e"), 1)
        self.assertEqual(alphabet.add("h"), 2)
        self.assertEqual(alphabet.chars, ["e", "h", "s"])
        self.assertEqual(list(alphabet), [("e", 1), ("h", 2), ("s", 0)])
        self.assertEqual(alphabet.column("h"), 2)

    def test_add_is_idempotent(self):
        alphabet = Alphabet()
        first = alphabet.add("x")
        self.assertEqual(alphabet.add("x"), first)
        self.assertEqual(len(alphabet), 1)

    def test_missing_char_has_no_column(self):
        alphabet = Alphabet()
        alphabet.add("b")
        for char in ("a", "c", ""):
            self.assertEqual(alphabet.column(char), NO_COLUMN)


class GotoTableTest(unittest.TestCase):
    def test_grows_rows_and_columns_beyond_initial_capacity(self):
        table = GotoTable(initial_rows=2, initial_columns=1)
        rows = [table.add_row() for _ in range(9)]
        self.assertEqual(rows, list(range(9)))
        for i, char in enumerate("abcdefgh"):
            table.set(i, char, i + 1)
        self.assertEqual(table.shape, (9, 8))
        self.assertGreaterEqual(table.capacity[0], 9)
        self.assertGreaterEqual(table.capacity[1], 8)
        for i, char in enumerate("abcdefgh"):
            self.assertEqual(table.get(i, char), i + 1)

    def test_set_survives_resize_triggered_by_new_column(self):
        # Regressão: a coluna nova redimensiona a matriz e a escrita
        # não pode cair no array antigo.
        table = GotoTable(initial_rows=1, initial_columns=1)
        table.add_row()
        table.set(0, "a", 7)
        table.set(0, "b", 8)
        self.assertEqual((table.get(0, "a"), table.get(0, "b")), (7, 8))

    def test_undefined_cells_and_unknown_chars(self):
        table = GotoTable()
        table.add_row()
        table.add_row()
        table.set(0, "z", 1)
        self.assertEqual(table.get(1, "z"), NO_STATE)
        self.assertEqual(table.get(0, "?"), NO_STATE)
        # NO_COLUMN (-1) não pode virar "última coluna" do numpy.
        self.assertEqual(table.get_column(0, NO_COLUMN), NO_STATE)

    def test_children_are_alphabetical(self):
        table = GotoTable()
        for _ in range(4):
            table.add_row()
        table.set(0, "s", 1)
        table.set(0, "a", 2)
        table.set(0, "h", 3)
        self.assertEqual(table.children(0), [("a", 2), ("h", 3), ("s", 1)])
        self.assertEqual(table.children(1), [])

    def test_as_array_uses_alphabetical_columns(self):
        table = GotoTable()
        table.add_row()
        table.add_row()
        table.set(0, "b", 1)
        table.set(1, "a", 0)
        expected = np.array([[NO_STATE, 1], [0, NO_STATE]], dtype=np.int32)
        np.testing.assert_array_equal(table.as_array(), expected)
        self.assertEqual(table.alphabet, ["a", "b"])


if __name__ == "__main__":
    unittest.main()

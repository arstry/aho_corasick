"""Função goto armazenada como matriz estados × alfabeto (numpy)."""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Iterator

import numpy as np

NO_STATE: int = -1
"""Célula vazia da matriz: g(s, a) indefinida."""

NO_COLUMN: int = -1
"""Caractere fora do alfabeto dos padrões."""


class Alphabet:
    """Alfabeto dos padrões, mantido ordenado para busca binária.

    Cada caractere recebe uma coluna fixa da matriz na ordem em que aparece.
    ``_sorted`` e ``_columns`` são listas paralelas, ordenadas pelo caractere,
    e a consulta char -> coluna custa O(log σ) no pior caso, sem hash.
    """

    def __init__(self) -> None:
        self._sorted: list[str] = []
        self._columns: list[int] = []

    def column(self, char: str) -> int:
        i = bisect_left(self._sorted, char)
        if i < len(self._sorted) and self._sorted[i] == char:
            return self._columns[i]
        return NO_COLUMN

    def add(self, char: str) -> int:
        """Devolve a coluna de ``char``, criando uma nova se preciso. Custo O(σ)."""
        i = bisect_left(self._sorted, char)
        if i < len(self._sorted) and self._sorted[i] == char:
            return self._columns[i]
        column = len(self._sorted)
        self._sorted.insert(i, char)
        self._columns.insert(i, column)
        return column

    @property
    def chars(self) -> list[str]:
        return list(self._sorted)

    def __iter__(self) -> Iterator[tuple[str, int]]:
        """Pares (caractere, coluna) em ordem alfabética."""
        return zip(self._sorted, self._columns)

    def __len__(self) -> int:
        return len(self._sorted)


class GotoTable:
    """Matriz ``int32`` com uma linha por estado e uma coluna por caractere.

    - Leitura e escrita de célula: O(1) depois de achar a coluna.
    - Linhas e colunas crescem por duplicação (custo amortizado O(1) por
      estado e por caractere novo).
    - Memória: O(estados · σ), o preço clássico da representação em tabela.
    """

    def __init__(self, initial_rows: int = 8, initial_columns: int = 4) -> None:
        self._cells = np.full((initial_rows, initial_columns), NO_STATE, dtype=np.int32)
        self._rows = 0
        self._alphabet = Alphabet()

    # Estrutura -----------------------------------------------------------
    def add_row(self) -> int:
        if self._rows == self._cells.shape[0]:
            self._resize(self._cells.shape[0] * 2, self._cells.shape[1])
        self._rows += 1
        return self._rows - 1

    def _ensure_column(self, char: str) -> int:
        column = self._alphabet.add(char)
        if column == self._cells.shape[1]:
            self._resize(self._cells.shape[0], self._cells.shape[1] * 2)
        return column

    def _resize(self, rows: int, columns: int) -> None:
        grown = np.full((rows, columns), NO_STATE, dtype=np.int32)
        old_rows, old_columns = self._cells.shape
        grown[:old_rows, :old_columns] = self._cells
        self._cells = grown

    # Acesso --------------------------------------------------------------
    def column(self, char: str) -> int:
        return self._alphabet.column(char)

    def get(self, row: int, char: str) -> int:
        return self.get_column(row, self._alphabet.column(char))

    def get_column(self, row: int, column: int) -> int:
        """g(row, a) pela coluna de a. ``NO_COLUMN`` sempre dá ``NO_STATE``."""
        if column < 0:  # evita o índice negativo do numpy (última coluna)
            return NO_STATE
        return self._cells.item(row, column)

    def set(self, row: int, char: str, target: int) -> None:
        # A coluna é resolvida antes: _ensure_column pode trocar self._cells,
        # e em "self._cells[row, f()] = x" o Python avalia self._cells antes de f().
        column = self._ensure_column(char)
        self._cells[row, column] = target

    def children(self, row: int) -> list[tuple[str, int]]:
        """Arestas definidas de ``row`` em ordem alfabética. Custo O(σ)."""
        cells = self._cells
        return [
            (char, target)
            for char, column in self._alphabet
            if (target := cells.item(row, column)) != NO_STATE
        ]

    # Consultas -----------------------------------------------------------
    @property
    def alphabet(self) -> list[str]:
        return self._alphabet.chars

    @property
    def shape(self) -> tuple[int, int]:
        """(estados, σ) efetivamente usados."""
        return self._rows, len(self._alphabet)

    @property
    def capacity(self) -> tuple[int, int]:
        """Dimensões alocadas, incluindo a folga da duplicação."""
        return self._cells.shape

    def as_array(self) -> np.ndarray:
        """Cópia da parte usada, com colunas em ordem alfabética."""
        order = [column for _, column in self._alphabet]
        return self._cells[: self._rows, order].copy()

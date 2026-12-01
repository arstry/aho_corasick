"""Geração reprodutível de textos e padrões aleatórios com numpy."""

from __future__ import annotations

import numpy as np


class RandomTextGenerator:
    """Gera textos e padrões sobre um alfabeto ASCII, com semente fixa."""

    def __init__(self, alphabet: str = "acgt", seed: int = 42) -> None:
        if not alphabet or not alphabet.isascii():
            raise ValueError("o alfabeto deve ser uma string ASCII não vazia")
        self._symbols = np.frombuffer(alphabet.encode("ascii"), dtype=np.uint8)
        self._rng = np.random.default_rng(seed)

    def text(self, length: int) -> str:
        indices = self._rng.integers(0, self._symbols.size, size=length)
        return self._symbols[indices].tobytes().decode("ascii")

    def patterns(self, count: int, min_len: int = 3, max_len: int = 8) -> list[str]:
        """Padrões independentes do texto (podem ou não ocorrer)."""
        lengths = self._rng.integers(min_len, max_len + 1, size=count)
        return [self.text(int(k)) for k in lengths]

    def patterns_from_text(
        self, text: str, count: int, min_len: int = 3, max_len: int = 8
    ) -> list[str]:
        """Padrões recortados do próprio texto, garantindo ao menos uma ocorrência."""
        if len(text) < max_len:
            raise ValueError("texto menor que o tamanho máximo do padrão")
        lengths = self._rng.integers(min_len, max_len + 1, size=count)
        starts = self._rng.integers(0, len(text) - lengths + 1)
        return [text[s : s + k] for s, k in zip(starts.tolist(), lengths.tolist())]

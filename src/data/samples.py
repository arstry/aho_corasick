"""Exemplos fixos usados na demonstração."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Sample:
    name: str
    patterns: tuple[str, ...]
    text: str


CLASSIC = Sample(
    name="Aho & Corasick (1975)",
    patterns=("he", "she", "his", "hers"),
    text="ushers",
)
"""Exemplo do artigo original: Efficient string matching, CACM 18(6)."""

OVERLAPPING = Sample(
    name="Sobreposição e padrões aninhados",
    patterns=("a", "ab", "bab", "bc", "bca", "c", "caa"),
    text="abccab",
)
"""Exemplo do verbete "Aho–Corasick algorithm" da Wikipédia em inglês, com
cadeias de falha e de saída longas."""

SAMPLES: dict[str, Sample] = {"classico": CLASSIC, "sobreposicao": OVERLAPPING}

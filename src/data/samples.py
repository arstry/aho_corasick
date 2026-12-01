"""Exemplos fixos usados na demonstração."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Sample:
    key: str
    name: str
    patterns: tuple[str, ...]
    text: str


CLASSIC = Sample(
    key="classico",
    name="Aho & Corasick (1975)",
    patterns=("he", "she", "his", "hers"),
    text="ushers",
)
"""Exemplo do artigo original: Efficient string matching, CACM 18(6)."""

OVERLAPPING = Sample(
    key="sobreposicao",
    name="Sobreposição e padrões aninhados",
    patterns=("a", "ab", "bab", "bc", "bca", "c", "caa"),
    text="abccab",
)
"""Exemplo do verbete "Aho–Corasick algorithm" da Wikipédia em inglês, com
cadeias de falha e de saída longas."""

SAMPLES: tuple[Sample, ...] = (CLASSIC, OVERLAPPING)


def sample_keys() -> list[str]:
    return [sample.key for sample in SAMPLES]


def find_sample(key: str) -> Sample:
    """Busca linear pela chave (são poucos exemplos)."""
    for sample in SAMPLES:
        if sample.key == key:
            return sample
    raise KeyError(f"exemplo desconhecido: {key!r}")

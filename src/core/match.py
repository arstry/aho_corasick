"""Representação de uma ocorrência encontrada no texto."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Match:
    """Ocorrência de ``pattern`` em ``text[start:end + 1]`` (índices base 0)."""

    pattern_index: int
    pattern: str
    start: int
    end: int

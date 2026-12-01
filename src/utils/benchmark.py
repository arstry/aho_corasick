"""Análise empírica do custo O(n + m + z).

Além do tempo de parede, conta operações elementares (transições goto,
transições de falha e visitas pela cadeia de saída), que não dependem da
máquina. Se o algoritmo é O(n + m + z), a razão ``ops / (n + m + z)``
deve ficar limitada por uma constante em todos os cenários.
"""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import astuple, dataclass
from typing import ClassVar

import numpy as np
import pandas as pd

from ..core import AhoCorasick, OperationCounter
from ..data import RandomTextGenerator


@dataclass(frozen=True, slots=True)
class LinearFit:
    """Ajuste ``y = slope * x + intercept`` por mínimos quadrados."""

    slope: float
    intercept: float
    r2: float


@dataclass(frozen=True, slots=True)
class Measurement:
    """Resultado de um caso. ``COLUMNS`` dá o nome de cada campo na tabela."""

    n: int
    patterns: int
    m: int
    states: int
    sigma: int
    z: int
    build_ops: int
    search_ops: int
    search_failures: int
    total_ops: int
    ratio: float
    build_ms: float
    search_ms: float

    COLUMNS: ClassVar[tuple[str, ...]] = (
        "n", "padrões", "m", "estados", "σ", "z", "ops_construção", "ops_busca",
        "falhas_busca", "ops_total", "ops/(n+m+z)", "construção_ms", "busca_ms",
    )

    def to_row(self) -> tuple:
        return astuple(self)


class ComplexityAnalyzer:
    """Executa experimentos variando n, m e z separadamente."""

    def __init__(self, generator: RandomTextGenerator | None = None, repeats: int = 3) -> None:
        self._generator = generator or RandomTextGenerator()
        self._repeats = repeats

    # Medição de um caso --------------------------------------------------
    def measure(self, patterns: Sequence[str], text: str) -> Measurement:
        build_start = time.perf_counter()
        automaton = AhoCorasick(patterns)
        stats = automaton.build()
        build_ms = (time.perf_counter() - build_start) * 1e3

        search_ms = min(self._timed_search(automaton, text) for _ in range(self._repeats))

        counter = OperationCounter()
        automaton.search(text, counter)

        n, m, z = len(text), stats.pattern_length, counter.matches
        # Construção: m caracteres inseridos + leitura das linhas da matriz
        # na BFS (estados · σ) + passos de falha.
        build_ops = m + stats.table_scan + stats.failure_steps
        total_ops = build_ops + counter.total
        return Measurement(
            n=n,
            patterns=len(patterns),
            m=m,
            states=stats.states,
            sigma=stats.alphabet_size,
            z=z,
            build_ops=build_ops,
            search_ops=counter.total,
            search_failures=counter.failure_steps,
            total_ops=total_ops,
            ratio=total_ops / (n + m + z),
            build_ms=build_ms,
            search_ms=search_ms,
        )

    @staticmethod
    def _timed_search(automaton: AhoCorasick, text: str) -> float:
        start = time.perf_counter()
        for _ in automaton.iter_search(text):
            pass
        return (time.perf_counter() - start) * 1e3

    @staticmethod
    def to_frame(measurements: Sequence[Measurement]) -> pd.DataFrame:
        return pd.DataFrame([m.to_row() for m in measurements], columns=Measurement.COLUMNS)

    @staticmethod
    def unique_in_order(items: Sequence[str]) -> list[str]:
        """Remove repetidos mantendo a primeira ocorrência (numpy, sem dict/set)."""
        if not items:
            return []
        _, first_index = np.unique(np.asarray(items), return_index=True)
        return [items[i] for i in np.sort(first_index).tolist()]

    # Experimentos --------------------------------------------------------
    def vary_text_length(
        self, lengths: Sequence[int], pattern_count: int = 100
    ) -> pd.DataFrame:
        """n cresce, padrões fixos: o custo deve crescer linearmente em n."""
        patterns = self._generator.patterns(pattern_count)
        return self.to_frame([self.measure(patterns, self._generator.text(n)) for n in lengths])

    def vary_pattern_count(
        self, counts: Sequence[int], text_length: int = 100_000
    ) -> pd.DataFrame:
        """Mais padrões (distintos) sobre o mesmo texto: m e z crescem, n fica fixo.

        A varredura em si não depende de m; o que cresce é z, já que padrões
        recortados do texto sempre ocorrem.
        """
        text = self._generator.text(text_length)
        measurements = []
        for k in counts:
            sampled = self._generator.patterns_from_text(text, k)
            measurements.append(self.measure(self.unique_in_order(sampled), text))
        return self.to_frame(measurements)

    def vary_occurrences(
        self, depths: Sequence[int], text_length: int = 20_000
    ) -> pd.DataFrame:
        """Pior caso para z: texto "aaa…a" e padrões "a", "aa", …, "a"*k.

        Cada posição i reporta min(i + 1, k) ocorrências, então z ≈ n·k e
        o termo O(z) domina o custo.
        """
        text = "a" * text_length
        return self.to_frame(
            [self.measure(["a" * j for j in range(1, k + 1)], text) for k in depths]
        )

    # Resumo --------------------------------------------------------------
    @staticmethod
    def fit(frame: pd.DataFrame, x: str, y: str) -> LinearFit:
        """Regressão linear de ``y`` em função de ``x`` com numpy."""
        xs = frame[x].to_numpy(dtype=float)
        ys = frame[y].to_numpy(dtype=float)
        slope, intercept = np.polyfit(xs, ys, deg=1)
        predicted = slope * xs + intercept
        ss_res = float(np.sum((ys - predicted) ** 2))
        ss_tot = float(np.sum((ys - ys.mean()) ** 2))
        r2 = 1.0 - ss_res / ss_tot if ss_tot else 1.0
        return LinearFit(slope=float(slope), intercept=float(intercept), r2=r2)

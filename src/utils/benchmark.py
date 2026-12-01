"""Análise empírica do custo O(n + m + z).

Além do tempo de parede, conta operações elementares (transições goto,
transições de falha e visitas pela cadeia de saída), que não dependem da
máquina. Se o algoritmo é O(n + m + z), a razão ``ops / (n + m + z)``
deve ficar limitada por uma constante em todos os cenários.
"""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass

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


class ComplexityAnalyzer:
    """Executa experimentos variando n, m e z separadamente."""

    def __init__(self, generator: RandomTextGenerator | None = None, repeats: int = 3) -> None:
        self._generator = generator or RandomTextGenerator()
        self._repeats = repeats

    # Medição de um caso --------------------------------------------------
    def measure(self, patterns: Sequence[str], text: str) -> dict[str, float]:
        automaton = AhoCorasick(patterns)

        build_start = time.perf_counter()
        stats = automaton.build()
        build_ms = (time.perf_counter() - build_start) * 1e3

        search_ms = min(self._timed_search(automaton, text) for _ in range(self._repeats))

        counter = OperationCounter()
        automaton.search(text, counter)

        n, m, z = len(text), stats.pattern_length, counter.matches
        # Construção: m caracteres inseridos + uma visita BFS por estado + passos de falha.
        build_ops = m + stats.states + stats.failure_steps
        total_ops = build_ops + counter.total
        return {
            "n": n,
            "padrões": len(patterns),
            "m": m,
            "estados": stats.states,
            "z": z,
            "ops_construção": build_ops,
            "ops_busca": counter.total,
            "falhas_busca": counter.failure_steps,
            "ops_total": total_ops,
            "ops/(n+m+z)": total_ops / (n + m + z),
            "construção_ms": build_ms,
            "busca_ms": search_ms,
        }

    @staticmethod
    def _timed_search(automaton: AhoCorasick, text: str) -> float:
        start = time.perf_counter()
        for _ in automaton.iter_search(text):
            pass
        return (time.perf_counter() - start) * 1e3

    # Experimentos --------------------------------------------------------
    def vary_text_length(
        self, lengths: Sequence[int], pattern_count: int = 100
    ) -> pd.DataFrame:
        """n cresce, padrões fixos: o custo deve crescer linearmente em n."""
        patterns = self._generator.patterns(pattern_count)
        rows = [self.measure(patterns, self._generator.text(n)) for n in lengths]
        return pd.DataFrame(rows)

    def vary_pattern_count(
        self, counts: Sequence[int], text_length: int = 100_000
    ) -> pd.DataFrame:
        """Mais padrões (distintos) sobre o mesmo texto: m e z crescem, n fica fixo.

        A varredura em si não depende de m; o que cresce é z, já que padrões
        recortados do texto sempre ocorrem.
        """
        text = self._generator.text(text_length)
        rows = []
        for k in counts:
            sampled = self._generator.patterns_from_text(text, k)
            rows.append(self.measure(list(dict.fromkeys(sampled)), text))
        return pd.DataFrame(rows)

    def vary_occurrences(
        self, depths: Sequence[int], text_length: int = 20_000
    ) -> pd.DataFrame:
        """Pior caso para z: texto "aaa…a" e padrões "a", "aa", …, "a"*k.

        Cada posição i reporta min(i + 1, k) ocorrências, então z ≈ n·k e
        o termo O(z) domina o custo.
        """
        text = "a" * text_length
        rows = [self.measure(["a" * j for j in range(1, k + 1)], text) for k in depths]
        return pd.DataFrame(rows)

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

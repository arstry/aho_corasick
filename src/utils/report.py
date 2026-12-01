"""Formatação das fases do autômato em tabelas pandas.

As linhas são montadas como tuplas com uma lista fixa de colunas, sem dict.
"""

from __future__ import annotations

from collections.abc import Sequence

import pandas as pd

from ..core import NO_STATE, FailureStep, InsertionStep, Match, TraceStep, Trie

EMPTY = "-"


class AutomatonReport:
    """Transforma estruturas do autômato em ``DataFrame`` para leitura."""

    def __init__(self, trie: Trie) -> None:
        self._trie = trie

    def describe_state(self, state_id: int | None) -> str:
        if state_id is None:
            return EMPTY
        label = self._trie.label(state_id)
        return f'{state_id} "{label}"' if label else f"{state_id} ε"

    # Fase 1: trie --------------------------------------------------------
    def insertion(self, steps: Sequence[InsertionStep]) -> pd.DataFrame:
        """Uma linha por caractere inserido: aresta criada ou reaproveitada."""
        rows = [
            (
                f"{s.pattern_index}: {s.pattern}",
                s.position,
                s.char,
                self.describe_state(s.source),
                f"cria {s.target}" if s.created else f"reusa {s.target}",
                self.describe_state(s.target),
                f"output += {s.pattern}" if s.terminal else EMPTY,
            )
            for s in steps
        ]
        columns = ["padrão", "k", "char", "de", "aresta", "para", "terminal"]
        return pd.DataFrame(rows, columns=columns)

    def goto_matrix(self) -> pd.DataFrame:
        """A matriz goto como está na memória (colunas em ordem alfabética)."""
        matrix = self._trie.goto_table.as_array()
        frame = pd.DataFrame(matrix, columns=self._trie.alphabet)
        frame.index.name = "estado"
        return frame.astype(object).where(frame != NO_STATE, EMPTY)

    # Fase 2: falhas ------------------------------------------------------
    def failures(self, steps: Sequence[FailureStep]) -> pd.DataFrame:
        """Uma linha por estado, na ordem da BFS: candidatos r e resultado."""
        rows = []
        for order, s in enumerate(steps, start=1):
            if not s.candidates:
                candidates, rule = EMPTY, "profundidade 1: f = 0"
            else:
                last = s.candidates[-1]
                tried = [f"f({s.parent}) = {s.candidates[0]}"]
                tried += [f"f({a}) = {b}" for a, b in zip(s.candidates, s.candidates[1:])]
                candidates = " → ".join(tried)
                if self._trie.goto(last, s.char) is None:
                    rule = f"g({last}, {s.char}) indefinida na raiz: f = 0"
                else:
                    rule = f"g({last}, {s.char}) = {s.fail}"
            rows.append(
                (
                    order,
                    self.describe_state(s.state),
                    f"g({s.parent}, {s.char})",
                    candidates,
                    rule,
                    self.describe_state(s.fail),
                    self.describe_state(s.output_link),
                )
            )
        columns = ["ordem", "estado", "aresta", "candidatos r", "regra", "falha", "lig. saída"]
        return pd.DataFrame(rows, columns=columns).set_index("ordem")

    def states(self) -> pd.DataFrame:
        """Resumo final: uma linha por estado."""
        rows = [
            (
                state.id,
                self._trie.label(state.id) or "ε",
                state.depth,
                ", ".join(f"{c}→{t}" for c, t in self._trie.children(state.id)) or EMPTY,
                self.describe_state(state.fail) if state.id else EMPTY,
                ", ".join(self._trie.patterns[i] for i in state.output) or EMPTY,
                self.describe_state(state.output_link),
            )
            for state in self._trie.states
        ]
        columns = ["estado", "prefixo", "prof.", "goto", "falha", "saída", "lig. saída"]
        return pd.DataFrame(rows, columns=columns).set_index("estado")

    # Fase 3: busca -------------------------------------------------------
    def trace(self, steps: Sequence[TraceStep]) -> pd.DataFrame:
        """Uma linha por caractere lido do texto."""
        rows = []
        for step in steps:
            if step.failures:
                chain = [str(step.failures[0][0])] + [str(t) for _, t in step.failures]
                failures = " → ".join(chain)
            else:
                failures = EMPTY
            if step.goto is not None:
                goto = f"g({step.goto[0]}, {step.char}) = {step.goto[1]}"
            else:
                goto = f"g(0, {step.char}) = 0 (raiz)"
            found = ", ".join(f"{m.pattern}[{m.start}..{m.end}]" for m in step.matches)
            rows.append(
                (
                    step.position,
                    step.char,
                    self.describe_state(step.state_before),
                    failures,
                    goto,
                    self.describe_state(step.state_after),
                    found or EMPTY,
                )
            )
        columns = ["i", "char", "de", "falhas", "transição", "para", "ocorrências"]
        return pd.DataFrame(rows, columns=columns).set_index("i")

    @staticmethod
    def matches(matches: Sequence[Match]) -> pd.DataFrame:
        rows = [(m.pattern, m.pattern_index, m.start, m.end) for m in matches]
        return pd.DataFrame(rows, columns=["padrão", "índice", "início", "fim"])

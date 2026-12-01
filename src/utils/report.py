"""Formatação de estados, passos e ocorrências em tabelas pandas."""

from __future__ import annotations

from collections.abc import Sequence

import pandas as pd

from ..core import Match, TraceStep, Trie


class AutomatonReport:
    """Transforma estruturas do autômato em ``DataFrame`` para leitura."""

    def __init__(self, trie: Trie) -> None:
        self._trie = trie

    def describe_state(self, state_id: int | None) -> str:
        if state_id is None:
            return "-"
        label = self._trie.label(state_id)
        return f'{state_id} "{label}"' if label else f"{state_id} ε"

    def states(self) -> pd.DataFrame:
        """Uma linha por estado: goto, falha, saída e ligação de saída."""
        rows = []
        for state in self._trie.states:
            rows.append(
                {
                    "estado": state.id,
                    "prefixo": self._trie.label(state.id) or "ε",
                    "prof.": state.depth,
                    "goto": ", ".join(f"{c}→{t}" for c, t in state.transitions.items()) or "-",
                    "falha": self.describe_state(state.fail) if state.id else "-",
                    "saída": ", ".join(self._trie.patterns[i] for i in state.output) or "-",
                    "lig. saída": self.describe_state(state.dict_link),
                }
            )
        return pd.DataFrame(rows).set_index("estado")

    def trace(self, steps: Sequence[TraceStep]) -> pd.DataFrame:
        """Uma linha por caractere lido do texto."""
        rows = []
        for step in steps:
            failures = " → ".join(
                [str(step.failures[0][0])] + [str(t) for _, t in step.failures]
            ) if step.failures else "-"
            if step.goto is not None:
                goto = f"g({step.goto[0]}, {step.char}) = {step.goto[1]}"
            else:
                goto = f"g(0, {step.char}) = 0 (raiz)"
            rows.append(
                {
                    "i": step.position,
                    "char": step.char,
                    "de": self.describe_state(step.state_before),
                    "falhas": failures,
                    "transição": goto,
                    "para": self.describe_state(step.state_after),
                    "ocorrências": ", ".join(
                        f"{m.pattern}[{m.start}..{m.end}]" for m in step.matches
                    ) or "-",
                }
            )
        return pd.DataFrame(rows).set_index("i")

    @staticmethod
    def matches(matches: Sequence[Match]) -> pd.DataFrame:
        frame = pd.DataFrame(
            [
                {"padrão": m.pattern, "índice": m.pattern_index, "início": m.start, "fim": m.end}
                for m in matches
            ],
            columns=["padrão", "índice", "início", "fim"],
        )
        return frame

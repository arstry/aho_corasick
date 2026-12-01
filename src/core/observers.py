"""Observadores da busca.

A busca emite eventos e não sabe quem os consome. Contar operações ou
registrar o passo a passo são extensões que não alteram o algoritmo
(princípio aberto/fechado).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .match import Match


class SearchObserver:
    """Interface de eventos da busca. Todos os métodos são opcionais."""

    def on_char(self, position: int, char: str, state: int) -> None:
        """Início do processamento de ``text[position]`` a partir de ``state``."""

    def on_failure(self, source: int, target: int) -> None:
        """Transição pela ligação de falha f(source) = target."""

    def on_goto(self, source: int, char: str, target: int) -> None:
        """Transição pela trie g(source, char) = target."""

    def on_output_link(self, state: int) -> None:
        """Visita a um estado terminal pela cadeia de saída."""

    def on_match(self, match: Match) -> None:
        """Ocorrência reportada."""

    def on_char_end(self, position: int, state: int) -> None:
        """Fim do processamento de ``text[position]``, parado em ``state``."""


class NullObserver(SearchObserver):
    """Observador que ignora todos os eventos."""


class CompositeObserver(SearchObserver):
    """Repassa cada evento para vários observadores."""

    def __init__(self, *observers: SearchObserver) -> None:
        self._observers = observers

    def on_char(self, position: int, char: str, state: int) -> None:
        for obs in self._observers:
            obs.on_char(position, char, state)

    def on_failure(self, source: int, target: int) -> None:
        for obs in self._observers:
            obs.on_failure(source, target)

    def on_goto(self, source: int, char: str, target: int) -> None:
        for obs in self._observers:
            obs.on_goto(source, char, target)

    def on_output_link(self, state: int) -> None:
        for obs in self._observers:
            obs.on_output_link(state)

    def on_match(self, match: Match) -> None:
        for obs in self._observers:
            obs.on_match(match)

    def on_char_end(self, position: int, state: int) -> None:
        for obs in self._observers:
            obs.on_char_end(position, state)


@dataclass(slots=True)
class OperationCounter(SearchObserver):
    """Conta as operações elementares da busca, para comparar com O(n + z)."""

    characters: int = 0
    goto_steps: int = 0
    failure_steps: int = 0
    output_visits: int = 0
    matches: int = 0

    def on_char(self, position: int, char: str, state: int) -> None:
        self.characters += 1

    def on_failure(self, source: int, target: int) -> None:
        self.failure_steps += 1

    def on_goto(self, source: int, char: str, target: int) -> None:
        self.goto_steps += 1

    def on_output_link(self, state: int) -> None:
        self.output_visits += 1

    def on_match(self, match: Match) -> None:
        self.matches += 1

    @property
    def total(self) -> int:
        """Leitura dos caracteres, transições, visitas de saída e emissão das ocorrências."""
        return (
            self.characters
            + self.goto_steps
            + self.failure_steps
            + self.output_visits
            + self.matches
        )


@dataclass(slots=True)
class TraceStep:
    """Registro de um caractere do texto no passo a passo."""

    position: int
    char: str
    state_before: int
    failures: list[tuple[int, int]] = field(default_factory=list)
    goto: tuple[int, int] | None = None
    state_after: int = 0
    matches: list[Match] = field(default_factory=list)


class TraceRecorder(SearchObserver):
    """Guarda cada passo da busca para exibição didática."""

    def __init__(self) -> None:
        self.steps: list[TraceStep] = []

    def on_char(self, position: int, char: str, state: int) -> None:
        self.steps.append(TraceStep(position=position, char=char, state_before=state))

    def on_failure(self, source: int, target: int) -> None:
        self.steps[-1].failures.append((source, target))

    def on_goto(self, source: int, char: str, target: int) -> None:
        self.steps[-1].goto = (source, target)

    def on_match(self, match: Match) -> None:
        self.steps[-1].matches.append(match)

    def on_char_end(self, position: int, state: int) -> None:
        self.steps[-1].state_after = state

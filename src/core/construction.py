"""Observadores e registros da fase de construção (trie e falhas).

Seguem a mesma ideia dos observadores da busca: a ``Trie`` e o
``FailureLinkBuilder`` emitem eventos, e o registro do passo a passo é uma
extensão que não altera o algoritmo.
"""

from __future__ import annotations

from dataclasses import dataclass, field


class TrieObserver:
    """Eventos da inserção de padrões na trie. Todos os métodos são opcionais."""

    def on_pattern(self, index: int, pattern: str) -> None:
        """Início da inserção do padrão ``index``."""

    def on_edge(self, position: int, source: int, char: str, target: int, created: bool) -> None:
        """Caractere ``position`` do padrão: aresta source --char--> target, nova ou reaproveitada."""

    def on_terminal(self, index: int, state: int) -> None:
        """O padrão ``index`` termina em ``state``."""


class FailureObserver:
    """Eventos do cálculo das ligações de falha. Todos os métodos são opcionais."""

    def on_dequeue(self, state: int) -> None:
        """``state`` saiu da fila da BFS e seus filhos serão processados."""

    def on_root_child(self, state: int, char: str) -> None:
        """Filho da raiz: f = raiz por definição."""

    def on_candidate(self, child: int, candidate: int) -> None:
        """Candidato r examinado para f(child): f(pai), f(f(pai)), …"""

    def on_link(self, parent: int, char: str, child: int, fail: int, output_link: int | None) -> None:
        """f(child) e a ligação de saída de ``child`` foram definidas."""


@dataclass(frozen=True, slots=True)
class InsertionStep:
    pattern_index: int
    pattern: str
    position: int
    char: str
    source: int
    target: int
    created: bool
    terminal: bool = False


class InsertionRecorder(TrieObserver):
    """Guarda cada caractere inserido na trie."""

    def __init__(self) -> None:
        self.steps: list[InsertionStep] = []
        self._pattern: tuple[int, str] = (-1, "")

    def on_pattern(self, index: int, pattern: str) -> None:
        self._pattern = (index, pattern)

    def on_edge(self, position: int, source: int, char: str, target: int, created: bool) -> None:
        index, pattern = self._pattern
        self.steps.append(
            InsertionStep(index, pattern, position, char, source, target, created,
                          terminal=position == len(pattern) - 1)
        )


@dataclass(slots=True)
class FailureStep:
    """Cálculo de f para um estado, na ordem em que a BFS o produz."""

    state: int
    parent: int
    char: str
    candidates: list[int] = field(default_factory=list)
    fail: int = 0
    output_link: int | None = None


class FailureRecorder(FailureObserver):
    """Guarda o cálculo de f e da ligação de saída de cada estado."""

    def __init__(self) -> None:
        self.steps: list[FailureStep] = []
        self.bfs_order: list[int] = []
        self._candidates: list[int] = []

    def on_dequeue(self, state: int) -> None:
        self.bfs_order.append(state)

    def on_root_child(self, state: int, char: str) -> None:
        self.steps.append(FailureStep(state=state, parent=0, char=char))

    def on_candidate(self, child: int, candidate: int) -> None:
        self._candidates.append(candidate)

    def on_link(self, parent: int, char: str, child: int, fail: int, output_link: int | None) -> None:
        self.steps.append(FailureStep(child, parent, char, self._candidates, fail, output_link))
        self._candidates = []

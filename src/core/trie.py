"""Trie dos padrões: a função *goto* do autômato."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from .construction import TrieObserver
from .goto_table import NO_STATE, GotoTable
from .state import ROOT, State


class Trie:
    """Armazena os padrões, os estados e a matriz goto.

    A inserção de um padrão de tamanho k faz k consultas/escritas na matriz,
    então construir a trie custa O(m · log σ) no pior caso, ou O(m) com σ
    constante, como na análise do artigo.
    """

    def __init__(self, patterns: Iterable[str] = ()) -> None:
        self._goto = GotoTable()
        self._states: list[State] = []
        self._patterns: list[str] = []
        self._new_state(depth=0, parent=None, char="")
        for pattern in patterns:
            self.insert(pattern)

    def _new_state(self, depth: int, parent: int | None, char: str) -> State:
        state_id = self._goto.add_row()
        state = State(id=state_id, depth=depth, parent=parent, char=char)
        self._states.append(state)
        return state

    def insert(self, pattern: str, observer: TrieObserver | None = None) -> int:
        """Insere ``pattern`` e devolve o índice dele na lista de padrões."""
        if not isinstance(pattern, str) or not pattern:
            raise ValueError("o padrão deve ser uma string não vazia")

        index = len(self._patterns)
        if observer is not None:
            observer.on_pattern(index, pattern)

        current = self._states[ROOT]
        for position, char in enumerate(pattern):
            next_id = self._goto.get(current.id, char)
            created = next_id == NO_STATE
            if created:
                child = self._new_state(depth=current.depth + 1, parent=current.id, char=char)
                self._goto.set(current.id, char, child.id)
                next_id = child.id
            if observer is not None:
                observer.on_edge(position, current.id, char, next_id, created)
            current = self._states[next_id]

        self._patterns.append(pattern)
        current.output.append(index)
        if observer is not None:
            observer.on_terminal(index, current.id)
        return index

    # Função goto ---------------------------------------------------------
    def goto(self, state_id: int, char: str) -> int | None:
        """g(s, a) restrita à trie: ``None`` quando a aresta não existe."""
        target = self._goto.get(state_id, char)
        return None if target == NO_STATE else target

    def column(self, char: str) -> int:
        """Coluna de ``char`` na matriz (``NO_COLUMN`` se fora do alfabeto)."""
        return self._goto.column(char)

    def goto_column(self, state_id: int, column: int) -> int:
        """g(s, a) com a coluna já resolvida; ``NO_STATE`` quando indefinida."""
        return self._goto.get_column(state_id, column)

    def children(self, state_id: int) -> list[tuple[str, int]]:
        """Arestas de ``state_id`` em ordem alfabética."""
        return self._goto.children(state_id)

    # Consultas -----------------------------------------------------------
    def state(self, state_id: int) -> State:
        return self._states[state_id]

    def label(self, state_id: int) -> str:
        """Prefixo representado pelo estado, subindo até a raiz. Custo O(profundidade).

        Uso apenas para exibição: o algoritmo nunca precisa do prefixo.
        """
        chars: list[str] = []
        state = self._states[state_id]
        while state.parent is not None:
            chars.append(state.char)
            state = self._states[state.parent]
        return "".join(reversed(chars))

    @property
    def root(self) -> State:
        return self._states[ROOT]

    @property
    def states(self) -> Sequence[State]:
        return self._states

    @property
    def patterns(self) -> Sequence[str]:
        return self._patterns

    @property
    def goto_table(self) -> GotoTable:
        return self._goto

    @property
    def alphabet(self) -> list[str]:
        return self._goto.alphabet

    @property
    def total_pattern_length(self) -> int:
        """m: soma dos tamanhos dos padrões."""
        return sum(len(p) for p in self._patterns)

    def __len__(self) -> int:
        return len(self._states)

"""Trie dos padrões: a função *goto* do autômato."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from .state import ROOT, State


class Trie:
    """Armazena os padrões e os estados criados ao inseri-los.

    A inserção de um padrão de tamanho k custa O(k), então construir a trie
    para todos os padrões custa O(m), com m a soma dos tamanhos.
    """

    def __init__(self, patterns: Iterable[str] = ()) -> None:
        self._states: list[State] = [State(id=ROOT, depth=0)]
        self._patterns: list[str] = []
        for pattern in patterns:
            self.insert(pattern)

    def insert(self, pattern: str) -> int:
        """Insere ``pattern`` e devolve o índice dele na lista de padrões."""
        if not isinstance(pattern, str) or not pattern:
            raise ValueError("o padrão deve ser uma string não vazia")

        current = self._states[ROOT]
        for char in pattern:
            next_id = current.transitions.get(char)
            if next_id is None:
                next_id = len(self._states)
                self._states.append(
                    State(id=next_id, depth=current.depth + 1, parent=current.id, char=char)
                )
                current.transitions[char] = next_id
            current = self._states[next_id]

        index = len(self._patterns)
        self._patterns.append(pattern)
        current.output.append(index)
        return index

    def goto(self, state_id: int, char: str) -> int | None:
        """g(s, a) restrita à trie: ``None`` quando a aresta não existe."""
        return self._states[state_id].transitions.get(char)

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
    def total_pattern_length(self) -> int:
        """m: soma dos tamanhos dos padrões."""
        return sum(len(p) for p in self._patterns)

    def __len__(self) -> int:
        return len(self._states)

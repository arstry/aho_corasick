"""Cálculo das ligações de falha por busca em largura (BFS)."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from .state import ROOT
from .trie import Trie


@dataclass(slots=True)
class ConstructionStats:
    """Contagem de operações da fase de pré-processamento."""

    states: int = 0
    pattern_length: int = 0
    failure_steps: int = 0
    """Quantas vezes o laço ``while`` subiu por uma ligação de falha."""
    bfs_order: list[int] = field(default_factory=list)


class FailureLinkBuilder:
    """Calcula f(s) e a ligação de saída de cada estado, em ordem de profundidade.

    A BFS garante que, ao processar um estado de profundidade d, todos os
    estados de profundidade menor (onde a falha pode cair) já têm f definida.
    Pelo argumento amortizado clássico, o total de passos de falha durante a
    construção é O(m).
    """

    def build(self, trie: Trie) -> ConstructionStats:
        stats = ConstructionStats(states=len(trie), pattern_length=trie.total_pattern_length)
        root = trie.root
        root.fail = ROOT
        root.dict_link = None

        queue: deque[int] = deque()
        for child_id in root.transitions.values():
            child = trie.state(child_id)
            child.fail = ROOT
            child.dict_link = None
            queue.append(child_id)

        while queue:
            parent_id = queue.popleft()
            stats.bfs_order.append(parent_id)
            parent = trie.state(parent_id)

            for char, child_id in parent.transitions.items():
                fallback = parent.fail
                while fallback != ROOT and trie.goto(fallback, char) is None:
                    fallback = trie.state(fallback).fail
                    stats.failure_steps += 1

                target = trie.goto(fallback, char)
                child = trie.state(child_id)
                child.fail = target if target is not None else ROOT

                fail_state = trie.state(child.fail)
                child.dict_link = fail_state.id if fail_state.is_terminal else fail_state.dict_link
                queue.append(child_id)

        return stats

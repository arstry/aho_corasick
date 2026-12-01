"""Cálculo das ligações de falha por busca em largura (BFS)."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from .construction import FailureObserver
from .goto_table import NO_STATE
from .state import ROOT
from .trie import Trie


@dataclass(slots=True)
class ConstructionStats:
    """Contagem de operações da fase de pré-processamento."""

    states: int = 0
    pattern_length: int = 0
    alphabet_size: int = 0
    failure_steps: int = 0
    """Quantas vezes o laço ``while`` subiu por uma ligação de falha."""
    bfs_order: list[int] = field(default_factory=list)

    @property
    def table_scan(self) -> int:
        """Células lidas para listar os filhos na BFS: estados · σ."""
        return self.states * self.alphabet_size


class FailureLinkBuilder:
    """Calcula f(s) e a ligação de saída de cada estado, em ordem de profundidade.

    A BFS garante que, ao processar um estado de profundidade d, todos os
    estados de profundidade menor (onde a falha pode cair) já têm f definida.
    Pelo argumento amortizado clássico, o total de passos de falha é O(m).
    Listar os filhos de um estado na matriz custa O(σ), então a BFS custa
    O(m · σ) no total (O(m) com σ constante).
    """

    def build(self, trie: Trie, observer: FailureObserver | None = None) -> ConstructionStats:
        obs = observer or FailureObserver()
        stats = ConstructionStats(
            states=len(trie),
            pattern_length=trie.total_pattern_length,
            alphabet_size=len(trie.alphabet),
        )
        root = trie.root
        root.fail = ROOT
        root.output_link = None

        queue: deque[int] = deque()
        for char, child_id in trie.children(ROOT):
            child = trie.state(child_id)
            child.fail = ROOT
            child.output_link = None
            obs.on_root_child(child_id, char)
            queue.append(child_id)

        while queue:
            parent_id = queue.popleft()
            stats.bfs_order.append(parent_id)
            obs.on_dequeue(parent_id)
            parent = trie.state(parent_id)

            for char, child_id in trie.children(parent_id):
                column = trie.column(char)
                fallback = parent.fail
                obs.on_candidate(child_id, fallback)
                while fallback != ROOT and trie.goto_column(fallback, column) == NO_STATE:
                    fallback = trie.state(fallback).fail
                    stats.failure_steps += 1
                    obs.on_candidate(child_id, fallback)

                target = trie.goto_column(fallback, column)
                child = trie.state(child_id)
                child.fail = ROOT if target == NO_STATE else target

                fail_state = trie.state(child.fail)
                child.output_link = fail_state.id if fail_state.is_terminal else fail_state.output_link
                obs.on_link(parent_id, char, child_id, child.fail, child.output_link)
                queue.append(child_id)

        return stats

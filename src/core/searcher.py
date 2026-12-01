"""Varredura do texto pelo autômato."""

from __future__ import annotations

from collections.abc import Iterator

from .goto_table import NO_STATE
from .match import Match
from .observers import NullObserver, SearchObserver
from .state import ROOT
from .trie import Trie


class Searcher:
    """Percorre o texto uma única vez, em O(n + z) depois do pré-processamento.

    - A coluna do caractere na matriz goto é resolvida uma vez por posição
      (O(log σ), busca binária no alfabeto); cada transição depois disso é
      uma leitura O(1) na matriz.
    - Cada caractere faz no máximo uma transição goto, que aumenta a
      profundidade em 1; cada falha a diminui em pelo menos 1. Logo o total
      de falhas é no máximo n, e a varredura é O(n) amortizado.
    - A cadeia de ligações de saída só visita estados terminais, então cada
      visita produz pelo menos uma ocorrência: O(z) no total.

    Um caractere fora do alfabeto não tem coluna: nenhuma transição existe,
    e as falhas levam o estado até a raiz, exatamente como no artigo.
    """

    def __init__(self, trie: Trie) -> None:
        self._trie = trie

    def iter_matches(self, text: str, observer: SearchObserver | None = None) -> Iterator[Match]:
        obs = observer or NullObserver()
        trie = self._trie
        state_id = ROOT

        for position, char in enumerate(text):
            obs.on_char(position, char, state_id)
            column = trie.column(char)

            while state_id != ROOT and trie.goto_column(state_id, column) == NO_STATE:
                target = trie.state(state_id).fail
                obs.on_failure(state_id, target)
                state_id = target

            next_id = trie.goto_column(state_id, column)
            if next_id != NO_STATE:
                obs.on_goto(state_id, char, next_id)
                state_id = next_id

            yield from self._report(state_id, position, obs)
            obs.on_char_end(position, state_id)

    def _report(self, state_id: int, position: int, obs: SearchObserver) -> Iterator[Match]:
        trie = self._trie
        current = trie.state(state_id)
        terminal = current.id if current.is_terminal else current.output_link

        while terminal is not None:
            obs.on_output_link(terminal)
            state = trie.state(terminal)
            for index in state.output:
                pattern = trie.patterns[index]
                match = Match(
                    pattern_index=index,
                    pattern=pattern,
                    start=position - len(pattern) + 1,
                    end=position,
                )
                obs.on_match(match)
                yield match
            terminal = state.output_link

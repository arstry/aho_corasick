"""Fachada do autômato de Aho-Corasick."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from .construction import (
    FailureObserver,
    FailureRecorder,
    FailureStep,
    InsertionRecorder,
    InsertionStep,
    TrieObserver,
)
from .failure import ConstructionStats, FailureLinkBuilder
from .match import Match
from .observers import CompositeObserver, SearchObserver, TraceRecorder, TraceStep
from .searcher import Searcher
from .trie import Trie


@dataclass(frozen=True, slots=True)
class StepByStepTrace:
    """Registro completo das três fases para um texto."""

    insertion: list[InsertionStep]
    failure: list[FailureStep]
    bfs_order: list[int]
    search: list[TraceStep]
    matches: list[Match]


class AhoCorasick:
    """Autômato de Aho-Corasick para busca simultânea de vários padrões.

    Reúne as quatro operações do algoritmo, cada uma delegada a um
    colaborador com responsabilidade única:

    1. ``add_pattern``/``add_patterns``: monta a trie dos padrões (``Trie``,
       com a função goto em matriz numpy);
    2. ``build``: calcula as ligações de falha em largura (``FailureLinkBuilder``);
    3. ``search``: busca em O(n + m + z) (``Searcher``);
    4. ``step_by_step``: refaz as três fases registrando cada passo.

    Exemplo::

        ac = AhoCorasick(["he", "she", "his", "hers"])
        ac.search("ushers")  # she@1, he@2, hers@2
    """

    def __init__(
        self,
        patterns: Iterable[str] = (),
        failure_builder: FailureLinkBuilder | None = None,
    ) -> None:
        self._failure_builder = failure_builder or FailureLinkBuilder()
        self._reset()
        self.add_patterns(patterns)

    def _reset(self) -> None:
        self._trie = Trie()
        self._searcher = Searcher(self._trie)
        self._stats: ConstructionStats | None = None

    # 1. Trie dos padrões -------------------------------------------------
    def add_pattern(self, pattern: str, observer: TrieObserver | None = None) -> int:
        """Insere um padrão. Invalida as ligações de falha já calculadas."""
        self._stats = None
        return self._trie.insert(pattern, observer)

    def add_patterns(
        self, patterns: Iterable[str], observer: TrieObserver | None = None
    ) -> list[int]:
        return [self.add_pattern(p, observer) for p in patterns]

    # 2. Ligações de falha ------------------------------------------------
    def build(self, observer: FailureObserver | None = None) -> ConstructionStats:
        """Calcula f(s) e as ligações de saída. Custo O(m · σ)."""
        self._stats = self._failure_builder.build(self._trie, observer)
        return self._stats

    # 3. Busca ------------------------------------------------------------
    def iter_search(self, text: str, observer: SearchObserver | None = None) -> Iterator[Match]:
        """Gera as ocorrências conforme o texto é lido. Constrói o autômato se preciso."""
        if not self.is_built:
            self.build()
        return self._searcher.iter_matches(text, observer)

    def search(self, text: str, observer: SearchObserver | None = None) -> list[Match]:
        """Todas as ocorrências, em ordem de posição final no texto."""
        return list(self.iter_search(text, observer))

    # 4. Passo a passo ----------------------------------------------------
    def step_by_step(
        self, text: str, observer: SearchObserver | None = None
    ) -> StepByStepTrace:
        """Reconstrói o autômato do zero registrando inserção, falhas e busca.

        A inserção é determinística (mesma ordem de padrões), então o
        autômato final é idêntico ao anterior, com os mesmos ids de estado.
        """
        patterns = list(self._trie.patterns)
        self._reset()

        insertion = InsertionRecorder()
        self.add_patterns(patterns, insertion)

        failure = FailureRecorder()
        self.build(failure)

        recorder = TraceRecorder()
        combined = recorder if observer is None else CompositeObserver(recorder, observer)
        matches = self.search(text, combined)
        return StepByStepTrace(
            insertion=insertion.steps,
            failure=failure.steps,
            bfs_order=failure.bfs_order,
            search=recorder.steps,
            matches=matches,
        )

    # Consultas -----------------------------------------------------------
    @property
    def is_built(self) -> bool:
        return self._stats is not None

    @property
    def trie(self) -> Trie:
        return self._trie

    @property
    def patterns(self) -> list[str]:
        return list(self._trie.patterns)

    @property
    def construction_stats(self) -> ConstructionStats | None:
        return self._stats

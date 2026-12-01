"""Fachada do autômato de Aho-Corasick."""

from __future__ import annotations

from collections.abc import Iterable, Iterator

from .failure import ConstructionStats, FailureLinkBuilder
from .match import Match
from .observers import CompositeObserver, SearchObserver, TraceRecorder, TraceStep
from .searcher import Searcher
from .trie import Trie


class AhoCorasick:
    """Autômato de Aho-Corasick para busca simultânea de vários padrões.

    Reúne as quatro operações do algoritmo, cada uma delegada a um
    colaborador com responsabilidade única:

    1. ``add_pattern``/``add_patterns``: monta a trie dos padrões (``Trie``);
    2. ``build``: calcula as ligações de falha em largura (``FailureLinkBuilder``);
    3. ``search``: busca em O(n + m + z) (``Searcher``);
    4. ``step_by_step``: executa a busca registrando cada passo (``TraceRecorder``).

    Exemplo::

        ac = AhoCorasick(["he", "she", "his", "hers"])
        ac.search("ushers")  # she@1, he@2, hers@2
    """

    def __init__(
        self,
        patterns: Iterable[str] = (),
        failure_builder: FailureLinkBuilder | None = None,
    ) -> None:
        self._trie = Trie()
        self._failure_builder = failure_builder or FailureLinkBuilder()
        self._searcher = Searcher(self._trie)
        self._stats: ConstructionStats | None = None
        self.add_patterns(patterns)

    # 1. Trie dos padrões -------------------------------------------------
    def add_pattern(self, pattern: str) -> int:
        """Insere um padrão. Invalida as ligações de falha já calculadas."""
        self._stats = None
        return self._trie.insert(pattern)

    def add_patterns(self, patterns: Iterable[str]) -> list[int]:
        return [self.add_pattern(p) for p in patterns]

    # 2. Ligações de falha ------------------------------------------------
    def build(self) -> ConstructionStats:
        """Calcula f(s) e as ligações de saída. Custo O(m)."""
        self._stats = self._failure_builder.build(self._trie)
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
    ) -> list[TraceStep]:
        """Executa a busca e devolve o registro de cada caractere processado."""
        recorder = TraceRecorder()
        combined = recorder if observer is None else CompositeObserver(recorder, observer)
        self.search(text, combined)
        return recorder.steps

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

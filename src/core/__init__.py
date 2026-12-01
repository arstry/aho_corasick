"""Núcleo do algoritmo de Aho-Corasick."""

from .automaton import AhoCorasick
from .failure import ConstructionStats, FailureLinkBuilder
from .match import Match
from .observers import (
    CompositeObserver,
    NullObserver,
    OperationCounter,
    SearchObserver,
    TraceRecorder,
    TraceStep,
)
from .searcher import Searcher
from .state import ROOT, State
from .trie import Trie

__all__ = [
    "ROOT",
    "AhoCorasick",
    "CompositeObserver",
    "ConstructionStats",
    "FailureLinkBuilder",
    "Match",
    "NullObserver",
    "OperationCounter",
    "SearchObserver",
    "Searcher",
    "State",
    "TraceRecorder",
    "TraceStep",
    "Trie",
]

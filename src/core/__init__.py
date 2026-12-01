"""Núcleo do algoritmo de Aho-Corasick."""

from .automaton import AhoCorasick, StepByStepTrace
from .construction import (
    FailureObserver,
    FailureRecorder,
    FailureStep,
    InsertionRecorder,
    InsertionStep,
    TrieObserver,
)
from .failure import ConstructionStats, FailureLinkBuilder
from .goto_table import NO_COLUMN, NO_STATE, Alphabet, GotoTable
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
    "NO_COLUMN",
    "NO_STATE",
    "ROOT",
    "AhoCorasick",
    "Alphabet",
    "CompositeObserver",
    "ConstructionStats",
    "FailureLinkBuilder",
    "FailureObserver",
    "FailureRecorder",
    "FailureStep",
    "GotoTable",
    "InsertionRecorder",
    "InsertionStep",
    "Match",
    "NullObserver",
    "OperationCounter",
    "SearchObserver",
    "Searcher",
    "State",
    "StepByStepTrace",
    "TraceRecorder",
    "TraceStep",
    "Trie",
]

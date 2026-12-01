"""Dados de exemplo e geradores de entrada."""

from .generator import RandomTextGenerator
from .samples import CLASSIC, OVERLAPPING, SAMPLES, Sample, find_sample, sample_keys

__all__ = [
    "CLASSIC",
    "OVERLAPPING",
    "SAMPLES",
    "RandomTextGenerator",
    "Sample",
    "find_sample",
    "sample_keys",
]

"""Ponto de entrada: exemplo passo a passo, busca avulsa e análise de complexidade."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from src.core import AhoCorasick
from src.data import find_sample, sample_keys
from src.utils import AutomatonReport, ComplexityAnalyzer


class CommandLineApp:
    """Interpreta os argumentos e despacha para o comando escolhido."""

    def __init__(self) -> None:
        pd.set_option("display.width", 200)
        pd.set_option("display.max_columns", 20)
        pd.set_option("display.max_colwidth", 60)
        self._parser = self._build_parser()

    def run(self, argv: list[str] | None = None) -> int:
        args = self._parser.parse_args(argv)
        handler = getattr(args, "handler", self.example)
        return handler(args)

    # Comandos ------------------------------------------------------------
    def example(self, args: argparse.Namespace) -> int:
        sample = find_sample(getattr(args, "amostra", "classico"))
        automaton = AhoCorasick(sample.patterns)
        trace = automaton.step_by_step(sample.text)
        stats = automaton.construction_stats
        report = AutomatonReport(automaton.trie)

        self._title(f"Exemplo: {sample.name}")
        print(f"Padrões: {list(sample.patterns)}")
        print(f'Texto:   "{sample.text}"')

        self._title("1) Inserção dos padrões na trie (função goto)")
        print(report.insertion(trace.insertion).to_string(index=False))

        rows, sigma = automaton.trie.goto_table.shape
        self._title(f"2) Matriz goto em numpy ({rows} estados × σ = {sigma}; - = indefinida)")
        print(report.goto_matrix().to_string())

        self._title("3) Ligações de falha e de saída, em largura (BFS)")
        print(report.failures(trace.failure).to_string())
        print(f"\nOrdem de saída da fila: {trace.bfs_order}")
        print(f"Passos de falha na construção: {stats.failure_steps}")

        self._title("4) Autômato final")
        print(report.states().to_string())

        self._title("5) Busca passo a passo")
        print(report.trace(trace.search).to_string())

        self._title("6) Ocorrências")
        print(report.matches(trace.matches).to_string(index=False))
        return 0

    def search(self, args: argparse.Namespace) -> int:
        text = Path(args.arquivo).read_text(encoding="utf-8") if args.arquivo else args.texto
        if text is None:
            self._parser.error("informe --texto ou --arquivo")
        automaton = AhoCorasick(args.padroes)
        matches = automaton.search(text)
        print(AutomatonReport.matches(matches).to_string(index=False))
        print(f"\nTotal de ocorrências (z): {len(matches)}")
        return 0

    def analyse(self, args: argparse.Namespace) -> int:
        analyzer = ComplexityAnalyzer(repeats=1 if args.rapida else 3)
        scale = 10 if args.rapida else 1
        columns = ["n", "padrões", "m", "estados", "σ", "z", "ops_total", "ops/(n+m+z)",
                   "construção_ms", "busca_ms"]

        experiments = [
            ("A) n variável, 100 padrões aleatórios sobre {a,c,g,t}",
             analyzer.vary_text_length([v // scale for v in
                                        (50_000, 100_000, 200_000, 400_000, 800_000)])),
            ("B) padrões distintos recortados do texto, n = 100 000",
             analyzer.vary_pattern_count([10, 100, 1_000, 5_000, 20_000],
                                         text_length=100_000 // scale)),
            ('C) z variável: texto "a"*n e padrões "a", "aa", …, "a"*k',
             analyzer.vary_occurrences([1, 5, 10, 25, 50], text_length=20_000 // scale)),
        ]

        for title, frame in experiments:
            self._title(title)
            print(frame[columns].to_string(index=False, float_format=lambda v: f"{v:.3f}"))
            frame = frame.assign(soma=frame["n"] + frame["m"] + frame["z"])
            ops_fit = analyzer.fit(frame, "soma", "ops_total")
            time_fit = analyzer.fit(frame, "soma", "busca_ms")
            print(f"\nops_total ≈ {ops_fit.slope:.3f}·(n+m+z) {ops_fit.intercept:+.0f}"
                  f"   R² = {ops_fit.r2:.4f}")
            print(f"busca_ms  ≈ {time_fit.slope * 1e3:.3f} µs·(n+m+z)"
                  f"   R² = {time_fit.r2:.4f}")
        return 0

    # Infraestrutura ------------------------------------------------------
    def _build_parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(description="Autômato de Aho-Corasick.")
        sub = parser.add_subparsers(title="comandos")

        example = sub.add_parser("exemplo", help="exemplo passo a passo (padrão)")
        example.add_argument("--amostra", choices=sample_keys(), default="classico")
        example.set_defaults(handler=self.example)

        search = sub.add_parser("buscar", help="busca padrões em um texto")
        search.add_argument("--padroes", nargs="+", required=True, help="lista de padrões")
        group = search.add_mutually_exclusive_group()
        group.add_argument("--texto", help="texto a ser varrido")
        group.add_argument("--arquivo", help="arquivo UTF-8 com o texto")
        search.set_defaults(handler=self.search)

        analyse = sub.add_parser("analise", help="análise empírica de O(n + m + z)")
        analyse.add_argument("--rapida", action="store_true", help="entradas 10x menores")
        analyse.set_defaults(handler=self.analyse)
        return parser

    @staticmethod
    def _title(text: str) -> None:
        print(f"\n{text}\n{'-' * len(text)}")


if __name__ == "__main__":
    sys.exit(CommandLineApp().run())

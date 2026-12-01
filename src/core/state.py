"""Estado (nó) do autômato de Aho-Corasick."""

from __future__ import annotations

from dataclasses import dataclass, field

ROOT: int = 0
"""Identificador do estado raiz (string vazia)."""


@dataclass(slots=True)
class State:
    """Um nó da trie, que também é um estado do autômato.

    Atributos seguem a notação de Aho e Corasick (1975):

    - ``transitions``: função *goto* g(s, a), restrita às arestas da trie;
    - ``fail``: função de falha f(s), o maior sufixo próprio do prefixo
      representado por s que também é prefixo de algum padrão;
    - ``output``: índices dos padrões que terminam exatamente neste estado;
    - ``dict_link``: ligação de saída (*dictionary suffix link*), o estado
      terminal mais próximo na cadeia de falhas. Com ela, cada ocorrência é
      reportada em O(1), o que dá o termo O(z) da busca.

    ``parent`` e ``char`` (aresta de entrada) não são usados pelo algoritmo.
    Servem só para reconstruir o prefixo sob demanda (``Trie.label``), com
    custo O(1) por estado na construção.
    """

    id: int
    depth: int
    parent: int | None = None
    char: str = ""
    transitions: dict[str, int] = field(default_factory=dict)
    fail: int = ROOT
    output: list[int] = field(default_factory=list)
    dict_link: int | None = None

    @property
    def is_terminal(self) -> bool:
        return bool(self.output)

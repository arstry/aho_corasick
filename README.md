# Aho-Corasick

Implementação didática do autômato de Aho-Corasick (Aho & Corasick, *Efficient
string matching: an aid to bibliographic search*, CACM 18(6), 1975), feita para
observar o comportamento do algoritmo, e não para competir em desempenho.

## Linguagem e versões

| Item       | Versão                                  |
|------------|-----------------------------------------|
| Linguagem  | Python 3.14.4 (fixada no `mise.toml`)   |
| numpy      | 2.5.5                                   |
| pandas     | 3.1.2                                   |

O algoritmo usa só a biblioteca padrão. O numpy gera as entradas aleatórias e
faz as regressões; o pandas monta as tabelas.

## Como preparar o ambiente

Com o [mise](https://mise.jdx.dev) instalado, na raiz do repositório:

```bash
mise trust                                 # autoriza o mise.toml do repositório
mise install                               # instala o Python 3.14.4
mise exec -- python -m venv .venv          # ambiente virtual com esse Python
source .venv/bin/activate
pip install -r requirements.txt
```

## Como compilar

Python é interpretado e não precisa de compilação. Para gerar o bytecode e
checar a sintaxe de todos os arquivos de antemão:

```bash
python -m compileall -q main.py src
```

## Como executar

```bash
python main.py                                    # exemplo passo a passo clássico (he, she, his, hers em "ushers")
python main.py exemplo --amostra sobreposicao     # outro exemplo, com cadeias de falha mais longas
python main.py buscar --padroes he she his hers --texto "ushers"
python main.py buscar --padroes abc bc --arquivo caminho/do/texto.txt
python main.py analise                            # análise empírica de O(n + m + z) (cerca de 20 s)
python main.py analise --rapida                   # mesma análise com entradas 10x menores
```

## Estrutura

```
main.py                  linha de comando (exemplo, buscar, analise)
src/
├── core/                o algoritmo
│   ├── automaton.py     AhoCorasick: fachada com as quatro operações
│   ├── trie.py          Trie: função goto
│   ├── failure.py       FailureLinkBuilder: falhas e ligações de saída via BFS
│   ├── searcher.py      Searcher: varredura do texto
│   ├── observers.py     eventos da busca (contagem de operações, passo a passo)
│   ├── state.py         State: nó da trie / estado do autômato
│   └── match.py         Match: uma ocorrência
├── data/                entradas
│   ├── samples.py       exemplos clássicos
│   └── generator.py     textos e padrões aleatórios (numpy, semente fixa)
└── utils/               apresentação e análise
    ├── report.py        tabelas pandas de estados, passos e ocorrências
    └── benchmark.py     experimentos variando n, m e z
```

## Uso como biblioteca

```python
from src.core import AhoCorasick, OperationCounter

ac = AhoCorasick(["he", "she", "his", "hers"])   # 1. trie dos padrões
ac.build()                                       # 2. ligações de falha (BFS)
ac.search("ushers")                              # 3. busca -> [she@1..3, he@2..3, hers@2..5]
ac.step_by_step("ushers")                        # 4. um TraceStep por caractere

counter = OperationCounter()
ac.search("ushers", counter)                     # contagem de operações elementares
```

## O algoritmo e a complexidade

Sejam n o tamanho do texto, m a soma dos tamanhos dos padrões e z o número de
ocorrências.

1. **Trie (goto)**: cada padrão é inserido caractere a caractere. Custo O(m).
2. **Ligações de falha**: f(s) é o estado do maior sufixo próprio de `s` que
   também é prefixo de algum padrão. Calcular em largura garante que f já
   existe para todos os estados mais rasos. Cada estado também guarda a
   **ligação de saída**, o terminal mais próximo na cadeia de falhas. Custo
   O(m) amortizado.
3. **Busca**: cada caractere faz no máximo uma transição goto (profundidade +1)
   e cada falha reduz a profundidade, então há no máximo n falhas no total. A
   cadeia de ligações de saída só visita estados terminais, então cada visita
   gera ao menos uma ocorrência. Custo O(n + z). Somando a construção, o total
   é **O(n + m + z)**.

As transições ficam em `dict`, então o tempo esperado de cada transição é O(1),
independente do tamanho do alfabeto.

O comando `analise` conta as operações elementares, que não dependem da
máquina: caracteres lidos, transições goto e de falha, visitas de saída,
ocorrências emitidas e trabalho de construção. Ele roda três experimentos:

- **A**: n cresce, padrões fixos;
- **B**: mais padrões distintos sobre o mesmo texto (m e z crescem);
- **C**: pior caso para z, com texto `aaa…a` e padrões `a`, `aa`, …, `a…a`.

Em todos eles, `ops / (n + m + z)` fica limitado por uma constante pequena
(entre 2 e 3) e o ajuste linear das operações em função de n + m + z dá
R² ≥ 0,99, como prevê a análise teórica.

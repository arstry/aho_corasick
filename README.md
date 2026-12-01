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

No algoritmo, o numpy só armazena a função goto como matriz `int32` (estados ×
alfabeto), acessada célula a célula, sem operações vetorizadas que mascarem o
custo. Fora do algoritmo, o numpy gera as entradas aleatórias e faz as
regressões, e o pandas monta as tabelas. Os testes usam `unittest`, da
biblioteca padrão. O código não usa `dict` em nenhuma estrutura.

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
python main.py                                    # passo a passo clássico (he, she, his, hers em "ushers"):
                                                  # inserção na trie, matriz goto, falhas (BFS), busca
python main.py exemplo --amostra sobreposicao     # outro exemplo, com cadeias de falha mais longas
python main.py buscar --padroes he she his hers --texto "ushers"
python main.py buscar --padroes abc bc --arquivo caminho/do/texto.txt
python main.py analise                            # análise empírica de O(n + m + z) (de 10 a 20 s)
python main.py analise --rapida                   # mesma análise com entradas 10x menores
```

## Como testar

```bash
python -m unittest            # todos os testes (pasta tests/)
python -m unittest -v         # com o nome de cada teste
```

## Estrutura

```
main.py                  linha de comando (exemplo, buscar, analise)
src/
├── core/                o algoritmo
│   ├── automaton.py     AhoCorasick: fachada com as quatro operações
│   ├── goto_table.py    GotoTable (matriz numpy) e Alphabet (busca binária)
│   ├── trie.py          Trie: inserção de padrões sobre a GotoTable
│   ├── failure.py       FailureLinkBuilder: falhas e ligações de saída via BFS
│   ├── searcher.py      Searcher: varredura do texto
│   ├── construction.py  eventos e registros da inserção e do cálculo das falhas
│   ├── observers.py     eventos da busca (contagem de operações, passo a passo)
│   ├── state.py         State: nó da trie / estado do autômato
│   └── match.py         Match: uma ocorrência
├── data/                entradas
│   ├── samples.py       exemplos clássicos
│   └── generator.py     textos e padrões aleatórios (numpy, semente fixa)
└── utils/               apresentação e análise
    ├── report.py        tabelas pandas de cada fase (inserção, matriz, falhas, busca)
    └── benchmark.py     experimentos variando n, m e z
tests/                   testes unittest (goto, trie, falhas, busca, passo a passo, dados, utils, CLI)
```

## Uso como biblioteca

```python
from src.core import AhoCorasick, OperationCounter

ac = AhoCorasick(["he", "she", "his", "hers"])   # 1. trie dos padrões
ac.build()                                       # 2. ligações de falha (BFS)
ac.search("ushers")                              # 3. busca -> [she@1..3, he@2..3, hers@2..5]
trace = ac.step_by_step("ushers")                # 4. refaz tudo registrando cada passo
trace.insertion, trace.failure, trace.search     #    inserção, falhas (BFS) e busca

counter = OperationCounter()
ac.search("ushers", counter)                     # contagem de operações elementares
```

## O algoritmo e a complexidade

Sejam n o tamanho do texto, m a soma dos tamanhos dos padrões e z o número de
ocorrências.

1. **Trie (goto)**: cada padrão é inserido caractere a caractere numa matriz
   estados × alfabeto. Custo O(m · log σ), ou O(m) com σ constante.
2. **Ligações de falha**: f(s) é o estado do maior sufixo próprio de `s` que
   também é prefixo de algum padrão. Calcular em largura garante que f já
   existe para todos os estados mais rasos. Cada estado também guarda a
   **ligação de saída**, o terminal mais próximo na cadeia de falhas. Os
   passos de falha somam O(m) (amortizado). Listar os filhos de cada estado
   lê uma linha inteira da matriz, então a BFS custa O(m · σ).
3. **Busca**: cada caractere faz no máximo uma transição goto (profundidade +1)
   e cada falha reduz a profundidade, então há no máximo n falhas no total. A
   cadeia de ligações de saída só visita estados terminais, então cada visita
   gera ao menos uma ocorrência. Custo O(n + z). Somando a construção, o total
   é **O(n + m + z)**.

A função goto é uma matriz numpy `int32` em que -1 marca uma transição
indefinida. O alfabeto dos padrões fica numa lista ordenada, e achar a coluna
de um caractere é uma busca binária, O(log σ) no pior caso, sem hash. Depois
disso, cada transição é uma leitura O(1) na matriz. Na busca, a coluna é
resolvida uma vez por caractere do texto. Um caractere fora do alfabeto não tem
coluna: as falhas levam o estado até a raiz, como no artigo. A memória é
O(estados · σ), o custo clássico da representação em tabela.

O comando `analise` conta as operações elementares, que não dependem da
máquina: caracteres lidos, transições goto e de falha, visitas de saída,
ocorrências emitidas e trabalho de construção (caracteres inseridos, leitura
das linhas da matriz na BFS, estados · σ, e passos de falha). Ele roda três
experimentos:

- **A**: n cresce, padrões fixos;
- **B**: mais padrões distintos sobre o mesmo texto (m e z crescem);
- **C**: pior caso para z, com texto `aaa…a` e padrões `a`, `aa`, …, `a…a`.

Em todos eles, `ops / (n + m + z)` fica limitado por uma constante pequena
(entre 2 e 3) e o ajuste linear das operações em função de n + m + z dá
R² ≥ 0,99, como prevê a análise teórica.

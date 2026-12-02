# Especificação de trabalho para o Claude Code

Roteiro em fases. Execute **uma fase por vez**. Ao terminar cada fase, pare,
apresente o relatório pedido e espere a confirmação antes de começar a
seguinte. As regras do `CLAUDE.md` valem em todas as fases.

Como pedir: *"Leia docs/ESPECIFICACAO.md e execute a Fase 0."*

---

## Fase 0 — Reconhecimento (somente leitura)

**Objetivo:** entender o que existe no diretório antes de mexer em qualquer
coisa.

Tarefas:

1. Identificar o sistema operacional e o terminal em uso (PowerShell, Git Bash,
   bash).
2. Listar a árvore do projeto até 3 níveis, **com o tamanho dos arquivos**. Em
   `microdados_enem_2024/` liste os arquivos, mas não os abra.
3. Localizar dentro de `microdados_enem_2024/`:
   - a pasta de dados (provavelmente `DADOS/`) e os arquivos
     `RESULTADOS_2024.csv`, `PARTICIPANTES_2024.csv` e `ITENS_PROVA_2024.csv`
     (os nomes podem variar; registre os nomes exatos);
   - o dicionário de dados (`DICIONÁRIO/`), os inputs e o Leia-Me.
4. Ler só o cabeçalho e 3 linhas de cada CSV (`head -n 4`, ou pandas com
   `nrows=3, sep=";", encoding="latin-1", dtype=str`). Conferir se estas
   colunas existem em `RESULTADOS_2024.csv`:
   `SG_UF_ESC, TP_DEPENDENCIA_ADM_ESC, TP_PRESENCA_CN, CO_PROVA_CN,
   TX_RESPOSTAS_CN, TX_GABARITO_CN`.
5. Ler o conteúdo de `src/`, `tests/`, `experimentos/`, `requirements.txt`,
   `.gitignore`, `.vscode/settings.json` e `README.md`.
6. Verificar se já existe `.venv/` e qual Python está disponível
   (`python --version`; no Windows, também `py --version`).
7. Verificar se a pasta é um repositório git.

**Relatório da Fase 0:**

- Árvore resumida com os tamanhos.
- Caminho exato da pasta de dados e dos três CSVs.
- Colunas encontradas e colunas faltando (se faltar alguma, pare aqui).
- Versão do Python e se o venv existe.
- Lista de problemas encontrados (por exemplo, `microdados_enem_2024/` fora do
  `.gitignore`, ou o VS Code indexando a pasta de dados).

---

## Fase 1 — Ambiente

**Objetivo:** ambiente virtual isolado, com as dependências do projeto.

Tarefas:

1. Se não houver Python 3.11 ou superior, pare e avise. Não tente instalar
   Python.
2. Criar `.venv` na raiz, se ainda não existir: `python -m venv .venv`.
3. Ativar o venv e rodar `python -m pip install --upgrade pip`.
4. Instalar `python -m pip install -r requirements.txt`. Não adicionar pacotes
   novos sem perguntar.
5. Conferir a instalação: `python -c "import pandas, numpy, matplotlib, pytest;
   print('ok')"`.
6. Criar `src/ambiente.py`, que grava `resultados/tabelas/ambiente.json` com:
   - sistema operacional e versão;
   - processador (`platform.processor()` e, se possível, o modelo);
   - memória RAM total (se der para obter sem pacote extra; senão, deixe
     `null` e avise);
   - versão do Python e implementação (CPython);
   - versões de pandas, numpy, matplotlib e pytest;
   - data e hora da coleta.
   Esses dados preenchem a tabela de ambiente experimental do artigo.
7. Rodar `python -m src.ambiente` e mostrar o JSON.

**Relatório da Fase 1:** comandos executados, versões instaladas e o
conteúdo de `ambiente.json`.

---

## Fase 2 — Configuração de caminhos e ajustes do projeto

**Objetivo:** o código encontrar os dados onde eles estão, sem copiar nem
mover os gigabytes do INEP.

Tarefas:

1. Criar `src/config.py` com:
   - `RAIZ`: a raiz do projeto, calculada a partir de `__file__`;
   - `PASTA_INEP = RAIZ / "microdados_enem_2024"`;
   - `PASTA_DADOS_INEP`: a pasta de dados encontrada na Fase 0;
   - os caminhos dos três CSVs;
   - `PASTA_PROCESSADOS`, `PASTA_TABELAS`, `PASTA_FIGURAS`;
   - `SEP = ";"`, `ENCODING = "latin-1"`;
   - possibilidade de sobrescrever `PASTA_DADOS_INEP` pela variável de
     ambiente `ENEM_DADOS`.
   Use `pathlib.Path`. Não use caminhos com barra invertida escrita à mão.
2. Ajustar `src/verificar_dados.py` para usar `config.py` como padrão do
   argumento `--pasta`. Manter o argumento funcionando. Mostrar o diff antes de
   aplicar.
3. `.gitignore`: acrescentar `microdados_enem_2024/` e manter o que já existe.
4. `.vscode/settings.json`: acrescentar `**/microdados_enem_2024/**` em
   `files.watcherExclude` e `search.exclude`, para o VS Code não indexar
   gigabytes de CSV. Preservar as outras chaves.
5. Atualizar o `README.md`, na seção "Onde colocar os dados", dizendo que a
   pasta do INEP fica na raiz com o nome `microdados_enem_2024/`.
6. Se a pasta não for repositório git, perguntar se deve rodar `git init` e
   fazer um primeiro commit (os dados ficam de fora por causa do
   `.gitignore`).
7. Criar `tests/test_config.py`, verificando que os caminhos apontam para
   arquivos que existem. Use `pytest.skip` se os dados não estiverem presentes,
   para o teste não quebrar em outra máquina.
8. Rodar `python -m pytest -q`.

**Relatório da Fase 2:** os diffs aplicados e o resultado dos testes.

---

## Fase 3 — Verificação dos dados reais

**Objetivo:** confirmar com os dados de 2024 as premissas do artigo.

Tarefas:

1. Avisar quanto tempo deve levar (o arquivo é grande) e rodar:
   `python -m src.verificar_dados --uf MG`
2. Mostrar o resumo impresso e confirmar que
   `resultados/tabelas/verificacao_dados.json` foi gravado.
3. Responder a cada pergunta abaixo com o número tirado do JSON:
   - **n_máx:** quantos registros há em MG com presença em CN e respostas
     válidas?
   - Quantas linhas têm `SG_UF_ESC` vazio no país?
   - Quais códigos de caderno (`CO_PROVA_CN`) aparecem em MG, e quantos
     registros há por caderno?
   - Em `TX_GABARITO_CN`, o item anulado aparece como `X`? Em que posição, em
     cada caderno?
   - Quais caracteres aparecem em `TX_RESPOSTAS_CN` (esperados: `A`–`E`, `.`,
     `*`)? Algum inesperado?
   - Todos os `TX_RESPOSTAS_CN` têm 45 caracteres?
   - Qual é a distribuição de acertos? O mínimo e o máximo ficam em [0, 44]?
4. Calcular a entropia H = −Σ p_c · log2(p_c) da distribuição de acertos e
   gravar em `resultados/tabelas/distribuicao_acertos.json`, junto com o número
   de chaves distintas.
5. Se alguma resposta contradisser o `CLAUDE.md`, pare e explique a diferença.

**Relatório da Fase 3:** uma tabela com as perguntas e os números
encontrados.

---

## Fase 4 — Estratégia 1: Quicksort de 3 vias + Busca Binária

**Objetivo:** implementar E1 exatamente como na Seção 4.4 do artigo.

Arquivo `src/estrategia1.py`:

1. `quicksort3(registros: list[tuple[int, int]], semente: int) -> None`
   - Ordena **no lugar**, pela chave `c` (índice 1 da tupla).
   - Particionamento de 3 vias (Dijkstra): menores | iguais ao pivô | maiores.
   - Pivô aleatório tirado de `random.Random(semente)`.
   - Recursão só na menor partição; a maior é tratada no laço (iteração). A
     profundidade fica em O(log n) e o limite de recursão do Python não é
     alcançado.
   - Proibido usar `sorted`, `list.sort`, `bisect`.
2. `lower_bound(registros, chave) -> int` e
   `upper_bound(registros, chave) -> int`: buscas binárias iterativas.
3. `localizar(registros_ordenados, chave) -> tuple[int, int]`: devolve o
   intervalo `[ini, fim)`, sem copiar registros.
4. `materializar(registros_ordenados, chave) -> list[int]`: devolve a lista de
   `id` com aquela chave.
5. Versão instrumentada em funções separadas (`quicksort3_contado`,
   `lower_bound_contado`, `upper_bound_contado`), que devolvem também o número
   de comparações de chave e de passos da busca binária. **Não** colocar
   contadores nas funções que serão cronometradas. Com a mesma semente, a
   versão contada tem que produzir a mesma ordem final que a versão normal.

Arquivo `tests/test_estrategia1.py` (dados sintéticos, sem depender do ENEM):

- Oráculo simples: `sorted(..., key=lambda r: r[1])` e filtro por lista. O
  oráculo só existe nos testes.
- Casos: lista vazia; 1 elemento; todos iguais; já ordenada; ordem inversa;
  100 000 registros com chaves aleatórias em 0..44; chave ausente; primeira e
  última chave.
- Conferir que a saída do `quicksort3` está ordenada pela chave e é uma
  permutação da entrada.
- Conferir que `materializar` devolve o mesmo conjunto de ids que o oráculo.
- Conferir que a versão contada e a normal dão o mesmo resultado com a mesma
  semente.
- Teste de profundidade: medir a profundidade máxima de recursão com 10⁵
  registros aleatórios em 0..44 e conferir que fica ≤ 2·log₂n. Separado, 200 000
  registros todos com a mesma chave não podem estourar a recursão.
- Teste de fonte: ler `src/estrategia1.py` e falhar se aparecer `sorted(`,
  `.sort(`, `bisect`, `numpy` ou `pandas`.

Arquivo `src/linha_de_base.py` (só contagem, nunca cronometrado, fora da E1):
`quicksort_hoare_contado`, Quicksort de 2 vias (Hoare, para nos iguais, pivô
aleatório), com teste de que ordena.

Rodar `python -m pytest -q` e mostrar o resultado.

**Relatório da Fase 4:** o código, a saída dos testes e, para n = 10³, 10⁴, 10⁵
e n_máx = 102.004 com chaves sintéticas em 0..44, o número de comparações do
Quicksort 3 vias e de Hoare, e a razão comparações/(n·H) e comparações/(n·log₂n).
Cada condição repetida com 30 sementes (2024 a 2053), com mediana e IQR. Não se
espera igualdade com n·H (o 3 vias faz até 2 comparações por elemento por
partição); o que importa é a razão ficar estável quando n cresce.

---

## Fase 5 — Pré-processamento

**Objetivo:** gerar a base filtrada e as amostras usadas nos experimentos.

Arquivo `src/preprocessar.py` (pandas é permitido: fora da medição). Lê
`RESULTADOS_2024.csv` em blocos (`usecols`, `dtype=str`, `;`, `latin-1`) e
mantém as linhas com `SG_UF_ESC == "MG"`, `TP_PRESENCA_CN == "1"` e
`CO_PROVA_CN` em `CADERNOS_CN_VALIDOS`. Calcula `c` com `contar_acertos`.

Saídas em `dados/processados/` (separador `;`, UTF-8, com cabeçalho):

1. `base_mg.csv`: colunas `id;c;caderno;dependencia`. O `id` é sequencial
   (0, 1, 2, …) na ordem em que as linhas aparecem no arquivo do INEP;
   `caderno` é `CO_PROVA_CN`; `dependencia` é `TP_DEPENDENCIA_ADM_ESC`.
2. `amostra_n{n}.csv`: colunas `id;c`, para
   n ∈ {10³, 2×10³, 5×10³, 10⁴, 2×10⁴, 5×10⁴, n_máx}. Os ids saem de
   `random.Random(semente).sample(range(N), n)`, com N = tamanho da base, e a
   ordem das linhas é a ordem devolvida por `sample` (embaralhada). Semente de
   cada amostra: 2024 + índice do tamanho na lista acima, registrada no
   manifesto. Para n = n_máx a amostra é a base inteira embaralhada.
3. `manifesto.json`: sementes, tamanhos, H (bits) de cada amostra, N da base,
   filtro aplicado, bloco de leitura e data/hora da geração.

**Validação obrigatória:** a distribuição de `c` da base tem de ser idêntica a
`distribuicao_acertos` de `resultados/tabelas/verificacao_dados.json`. Se não
for, o script falha sem gravar o manifesto.

Testes (`tests/test_preprocessar.py`): CSV sintético pequeno, em latin-1, para
conferir filtro, cálculo de `c`, ids sequenciais, reprodutibilidade das amostras
com a mesma semente e ausência de repetição de ids numa amostra.

**Relatório da Fase 5:** tamanho de cada arquivo, N da base, H de cada amostra,
resultado da validação e saída dos testes.

---

## Fase 6 — Estratégia 2: Tabela de Endereçamento Direto

**Objetivo:** implementar E2 com M = 46 posições (chaves 0..45).

Arquivo `src/estrategia2.py`:

1. `construir_tabela(registros) -> list[list[Registro]]`: cria
   `[[] for _ in range(M)]` e faz `tabela[r[1]].append(r)` para cada registro.
   Cada posição guarda as tuplas `(id, c)`, como a E1, para que `materializar`
   faça o mesmo trabalho nas duas estratégias.
2. `localizar(tabela, chave) -> tuple[list[Registro], int]`: devolve a lista da
   posição (sem copiar) e `r = len`. Se a chave estiver fora de `0 <= chave < M`,
   devolve `([], 0)`. Sem essa verificação, `tabela[-1]` devolveria a posição 45
   sem erro.
3. `materializar(tabela, chave) -> list[int]`: `[r[0] for r in lista]`, a mesma
   expressão usada na E1.
4. Sem versão contada: a E2 não é instrumentada (são n inserções e 1 acesso por
   consulta).
5. Proibido: `dict`, `Counter`, `defaultdict`, `sorted`, `.sort(`, numpy e
   pandas. Um teste de fonte confere isso, como na E1.

Arquivo `tests/test_estrategia2.py`:

- os casos sintéticos da E1;
- chaves −1, 46 e 99 devolvendo vazio;
- chave 45 funcionando;
- posições vazias;
- E1 × E2: para cada `amostra_n*.csv` e cada chave de 0 a 45, os dois devolvem
  o mesmo conjunto de ids e o mesmo `r`. A ordem dentro do grupo pode diferir,
  porque o Quicksort não é estável. Se as amostras não existirem, `pytest.skip`.

Rodar `python -m pytest -q` e, com tudo passando, commitar
`Adiciona Estratégia 2 (endereçamento direto)`.

**Relatório da Fase 6:** o código e a saída dos testes.

---

## Fase 7 — Protocolo de medição

**Objetivo:** medir tempos de forma repetível e justa entre E1 e E2.

Arquivo `src/medicao.py`:

1. `medir(preparar, executar, repeticoes=30, aquecimentos=3, lote=1) -> list[int]`.
   Em cada repetição, `estado = preparar()` roda **fora** do cronômetro (ex.:
   copiar a amostra, porque o Quicksort ordena no lugar). Depois: `gc.collect()`,
   `gc.disable()`, `t0 = time.perf_counter_ns()`, `executar(estado)` repetido
   `lote` vezes, `t1`, e `gc.enable()` dentro de `try/finally`. Devolve os tempos
   em ns já divididos por `lote`; os aquecimentos são descartados. `lote > 1` só
   serve para operações idempotentes (consultas), nunca para o Quicksort.
2. `calibrar_lote(executar, estado, alvo_ns=1_000_000) -> int`: dobra o lote
   até uma execução do lote inteiro levar pelo menos 1 ms (o relógio do Windows
   não mede bem uma única consulta). O lote escolhido é gravado com os
   resultados.
3. `custo_laco_vazio(lote) -> int`: mede o mesmo laço chamando uma função que
   não faz nada, para reportar a sobrecarga do lote. **Não** é subtraído dos
   tempos; só registrado.
4. `resumo(tempos) -> dict`: mediana, q1, q3, IQR, mínimo, máximo e R.
5. `medir_par(prep_e1, exec_e1, prep_e2, exec_e2, ...)`: intercala E1 e E2 a
   cada repetição, alternando quem vai primeiro (E1, E2, E2, E1, ...), para o
   aquecimento do notebook não favorecer uma estratégia. Devolve os tempos de
   cada uma e a ordem (1 = rodou primeiro na repetição, 2 = rodou depois).
6. Validação antes de aceitar as medições de cada n: o vetor da E1 está
   ordenado (e é permutação da entrada) e E1 e E2 têm o mesmo `r` e o mesmo
   conjunto de ids nas chaves consultadas. Se falhar, levanta `ErroValidacao` e
   nada é gravado.
7. Saída: tempos **brutos** em CSV longo (`;`) em `resultados/tabelas/`, colunas
   `experimento;estrategia;n;k;modo;chave;repeticao;ordem;lote;ns`. Os resumos
   são calculados a partir desses arquivos. O CSV só é escrito depois de todas
   as validações passarem.

Convenção das colunas (a detalhar na Fase 8): `k` = número de consultas
(Experimento 3), `modo` = `construcao`, `localizar` ou `materializar`, `chave` =
chave consultada (Experimento 2); ficam vazios quando não se aplicam.

Testes (`tests/test_medicao.py`), com funções e relógio falsos, sem medir tempo
de verdade: `preparar` roda a cada repetição e não entra no tempo; o número de
tempos é R; o gc volta ligado mesmo se `executar` levantar exceção; o resumo dá
os valores certos para uma lista conhecida; `medir_par` alterna a ordem; a
validação falha com uma E2 propositalmente errada.

**Ensaio de tempo:** rodar só o Experimento 1 (construção: Quicksort da E1 e
construção da tabela da E2) com n = 10³ e n = n_máx, R = 5, e medir quanto
levou; estimar a duração dos três experimentos com R = 30. Não rodar os
experimentos completos nesta fase.

Ao final: testes, commit `Adiciona protocolo de medição` e push.

---

## Fases seguintes (só depois da Fase 7 aprovada)

- **Fase 8:** scripts dos Experimentos 1, 2 e 3 em `experimentos/`.
- **Fase 9:** figuras e tabelas para o artigo.

Cada uma dessas fases terá a especificação detalhada aqui antes de começar.

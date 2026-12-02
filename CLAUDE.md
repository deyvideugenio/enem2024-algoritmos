# CLAUDE.md — regras do projeto enem2024-algoritmos

Este arquivo é lido automaticamente pelo Claude Code. As regras abaixo valem
para qualquer tarefa neste repositório. O roteiro de trabalho, dividido em
fases, está em `docs/ESPECIFICACAO.md`.

## O que é este projeto

Código experimental de um artigo científico (formato SBC) da disciplina de
Análise de Algoritmos. Autores: Alexsander Antônio da Silva e Deyvid Antônio
Eugênio.

O artigo compara duas estratégias de busca por chave repetida nos microdados
do ENEM 2024:

- **E1:** Quicksort de 3 vias seguido de Busca Binária (lower_bound/upper_bound).
- **E2:** Tabela de Endereçamento Direto com m = 46 posições (chaves 0..45).

A chave é `c`, o número de acertos em Ciências da Natureza (CN), para
participantes de escolas de Minas Gerais (`SG_UF_ESC == "MG"`), presentes na
prova de CN (`TP_PRESENCA_CN == "1"`), **excluídos os cadernos de reaplicação**
(1373, 1374, 1375): o filtro usa `CADERNOS_CN_VALIDOS` de `src/config.py`
(1419, 1420, 1421, 1422, 1423, 1424, 1426, 1427). Motivo: são 5 registros e neles
o item anulado não vem marcado com `X`. Como um item de CN foi anulado, espera-se c ∈ [0, 44].

## Estrutura de pastas

```
enem2024-algoritmos/
├── microdados_enem_2024/   ← pasta original do INEP (SOMENTE LEITURA)
├── dados/processados/      ← amostras geradas pelo pré-processamento
├── docs/                   ← especificação e documentos do INEP
├── src/                    ← código das estratégias e utilitários
├── experimentos/           ← scripts que rodam os Experimentos 1, 2 e 3
├── tests/                  ← testes pytest
├── resultados/tabelas/     ← JSON/CSV de medições
├── resultados/figuras/     ← gráficos para o artigo
└── .vscode/
```

## Regras invioláveis

1. **Nunca modificar, mover, renomear ou apagar nada dentro de
   `microdados_enem_2024/`.** É a fonte oficial. Só leitura.
2. **Nunca abrir um CSV de microdados inteiro** com Read, `cat` ou similares.
   Os arquivos têm gigabytes. Para inspecionar use `head -n 5`, ou pandas com
   `nrows=` / `usecols=` / `chunksize=`.
3. CSVs do INEP: separador `;`, codificação `latin-1`. Ler sempre com
   `dtype=str`.
4. **Não instalar nada fora do `requirements.txt` sem perguntar antes.**
   Instalar sempre dentro do ambiente virtual `.venv`, nunca no Python global.
5. **Código medido (o que entra no cronômetro):** Python puro.
   - Proibido em E1: `sorted()`, `list.sort()`, `bisect`, numpy, pandas.
   - Proibido em E2: `dict`, `collections.Counter`, `defaultdict`. A tabela é
     uma lista de listas com 46 posições.
   - pandas/numpy/matplotlib só no pré-processamento e na análise, fora da
     medição de tempo.
6. Registros em memória são tuplas `(id, c)`.
7. Toda aleatoriedade usa `random.Random(semente)` com semente fixa e
   registrada. Nunca o `random` global.
8. Depois de qualquer alteração em `src/` ou `tests/`, rodar
   `python -m pytest -q` e mostrar o resultado. Não seguir adiante com teste
   falhando.
9. Mudanças pequenas e uma de cada vez. Antes de editar um arquivo existente,
   dizer o que vai mudar e por quê.
10. Não inventar dados nem resultados. Se um número for necessário para o
    artigo, ele precisa sair de um arquivo em `resultados/`.

## Estilo de código

- Python 3.11 ou superior, com type hints.
- Nomes de funções e variáveis em português, sem acentos
  (`contar_acertos`, `localizar`, `materializar`).
- Docstrings e comentários em português, curtos, explicando o porquê.
- Linha com até 88 caracteres.
- Funções pequenas e testáveis. Sem variáveis globais mutáveis.

## Comandos úteis

| Ação | Windows (PowerShell) | Linux/macOS |
|---|---|---|
| Ativar venv | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Instalar dependências | `python -m pip install -r requirements.txt` | idem |
| Testes | `python -m pytest -q` | idem |
| Verificar dados | `python -m src.verificar_dados --pasta "<pasta DADOS>"` | idem |

## Git

- Um commit ao fim de cada fase aprovada, e commits menores dentro da fase
  quando fizer sentido.
- Mensagens em português, no imperativo e curtas (ex.: `Adiciona Estratégia 2`).
- Rodar `python -m pytest -q` antes de cada commit. Nunca commitar com teste
  falhando.
- Nunca commitar os microdados do INEP nem o `.venv`. Arquivos de
  `dados/processados/` só entram se forem gerados pelo `src.preprocessar`, junto
  com o `manifesto.json` atualizado.
- Push após cada fase aprovada (`git push`), sempre depois do commit da fase.
- Nunca usar `git push --force`, `git reset --hard` nem reescrever o histórico
  sem perguntar.

## Quando parar e perguntar

- Antes de instalar qualquer pacote.
- Antes de apagar ou sobrescrever qualquer arquivo que não foi criado na
  tarefa atual.
- Quando os dados reais contradisserem algo desta especificação (por exemplo,
  um nome de coluna diferente, ou acertos fora de [0, 44]).
- Antes de rodar qualquer coisa que leve mais de alguns minutos.

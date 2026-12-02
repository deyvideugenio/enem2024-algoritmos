# Quicksort × Endereçamento Direto nos microdados do ENEM 2024

Código do artigo "Ordenar para Buscar ou Indexar pela Chave? Análise Experimental
de Quicksort com Busca Binária e Tabela de Endereçamento Direto nos Microdados do
ENEM 2024".

## Estrutura

```
enem2024-algoritmos/
├── microdados_enem_2024/  pasta original do INEP, somente leitura
├── dados/
│   └── processados/     registros (id, c) gerados pelo pré-processamento
├── docs/                especificação do trabalho
├── src/                 código: pré-processamento, estratégias E1 e E2, medição
├── experimentos/        um script por experimento (1, 2 e 3)
├── tests/               testes de correção (pytest)
├── resultados/
│   ├── tabelas/         CSVs com os tempos e contagens medidos
│   └── figuras/         gráficos do artigo
├── requirements.txt
└── README.md
```

Regra da pasta `microdados_enem_2024/`: **os arquivos do INEP nunca são editados**. Todo
filtro ou transformação sai em `dados/processados/`, gerado por um script de `src/`.
Essa pasta (`base_mg.csv`, `amostra_n*.csv` e `manifesto.json`, ~3,3 MB, sem dados
pessoais) **é versionada no git**, para rodar os experimentos sem os microdados do
INEP. Só entra no repositório o que o `python -m src.preprocessar` gerou, junto com o
`manifesto.json` atualizado.
Assim qualquer pessoa refaz o trabalho a partir do zip original.

## Preparar o ambiente (uma vez)

1. Instale o **Python 3.12 ou mais novo** (python.org; no Windows, marque
   "Add python.exe to PATH") e o **VS Code**.
2. Abra esta pasta no VS Code (`Arquivo > Abrir Pasta...`). Aceite instalar as
   extensões recomendadas (Python, Pylance, Jupyter, Rainbow CSV).
3. No terminal do VS Code (`Ctrl+'`), crie e ative o ambiente virtual:

   Windows (PowerShell):
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   Se o PowerShell bloquear o script, rode uma vez:
   `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

   Linux ou macOS:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
4. Instale as bibliotecas:
   ```bash
   pip install -r requirements.txt
   ```
5. No VS Code: `Ctrl+Shift+P` > "Python: Select Interpreter" > escolha o `.venv`.

## Colocar os dados

Extraia o zip do INEP **na raiz do projeto**, com o nome
`microdados_enem_2024/`. Não copie nem mova nada: o código lê direto de
`microdados_enem_2024/DADOS/` (`RESULTADOS_2024.csv` e `ITENS_PROVA_2024.csv`).
Os caminhos ficam em `src/config.py`. Para usar outra pasta, defina a variável de
ambiente `ENEM_DADOS` com o caminho da pasta que contém os CSVs. A pasta
`microdados_enem_2024/` está no `.gitignore` e é somente leitura.

O `PARTICIPANTES_2024.csv` **não é usado**: ele não tem chave de ligação com o
arquivo de resultados (Leia-Me, seção 3). O dicionário e os PDFs já estão dentro
da pasta do INEP, para consulta.

Não abra o `RESULTADOS_2024.csv` no VS Code nem no Excel: são vários GB.
Use o script abaixo para olhar o que interessa.

## Primeiro passo: conferir os dados

```bash
python -m src.verificar_dados
```

Lê o arquivo de resultados em blocos de 500 mil linhas e mostra: quantas linhas
sobram em cada filtro (incluindo o **n_máx**), os cadernos de CN presentes, onde
está o item anulado e a prévia da distribuição de acertos. O relatório completo fica
em `resultados/tabelas/verificacao_dados.json`. Se faltar memória, use
`--bloco 200000`.

## Para a Tabela 3 do artigo (ambiente experimental)

```bash
python -m src.ambiente
```

Grava `resultados/tabelas/ambiente.json` com sistema operacional, processador,
memória RAM, versão do Python e versões dos pacotes.

## Dados

Os arquivos de `dados/processados/` (`base_mg.csv`, `amostra_n*.csv` e
`manifesto.json`) foram **derivados dos Microdados do ENEM 2024 (INEP)**: são o
recorte de escolas de Minas Gerais, presentes na prova de Ciências da Natureza, com
o número de acertos `c` calculado pelo `src/preprocessar.py`. Eles não têm dados
pessoais (só id sequencial, acertos, caderno e dependência administrativa).

Os **microdados originais não estão neste repositório**: para refazer o
pré-processamento, baixe-os do site do INEP (link abaixo) e extraia em
`microdados_enem_2024/`.

Fonte oficial:

INSTITUTO NACIONAL DE ESTUDOS E PESQUISAS EDUCACIONAIS ANÍSIO TEIXEIRA. Microdados
do Enem 2024. Brasília: Inep, 2025. Disponível em:
<https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enem>.

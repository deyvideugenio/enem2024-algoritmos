"""Caminhos e parâmetros de leitura do projeto.

Os dados do INEP ficam em microdados_enem_2024/ (somente leitura) e nunca são
copiados. Para usar outra pasta de dados, defina a variável de ambiente
ENEM_DADOS com o caminho da pasta que contém os CSVs.
"""

from __future__ import annotations

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

PASTA_INEP = RAIZ / "microdados_enem_2024"
PASTA_DADOS_INEP = Path(os.environ.get("ENEM_DADOS") or PASTA_INEP / "DADOS")

ARQ_RESULTADOS = PASTA_DADOS_INEP / "RESULTADOS_2024.csv"
ARQ_PARTICIPANTES = PASTA_DADOS_INEP / "PARTICIPANTES_2024.csv"
ARQ_ITENS = PASTA_DADOS_INEP / "ITENS_PROVA_2024.csv"

PASTA_PROCESSADOS = RAIZ / "dados" / "processados"
PASTA_TABELAS = RAIZ / "resultados" / "tabelas"
PASTA_FIGURAS = RAIZ / "resultados" / "figuras"

# Cadernos de CN do recorte. Os de reaplicação (1373, 1374, 1375) ficam de fora:
# têm só 5 registros em MG e o item anulado não vem marcado com "X" neles.
CADERNOS_CN_VALIDOS = {"1419", "1420", "1421", "1422", "1423", "1424", "1426", "1427"}

# Formato dos CSVs do INEP (Leia-Me, seção 3).
SEP = ";"
ENCODING = "latin-1"

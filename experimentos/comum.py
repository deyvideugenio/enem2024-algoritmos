"""Peças comuns dos experimentos (leitura, linhas do CSV, argumentos).

Nada daqui entra no cronômetro: leitura e montagem de linhas acontecem fora
das medições.
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

from src import ambiente
from src.config import PASTA_PROCESSADOS, RAIZ, SEP
from src.medicao import ResultadoPar, custo_laco_vazio

SEMENTE = 2024
REPETICOES = 30
AQUECIMENTOS = 3
TAMANHOS = (1_000, 2_000, 5_000, 10_000, 20_000, 50_000, 102_004)
PASTA_RESULTADOS = RAIZ / "resultados"


def ler_amostra(n: int, pasta: Path = PASTA_PROCESSADOS) -> list[tuple[int, int]]:
    """Lê dados/processados/amostra_n{n}.csv com o módulo csv."""
    with open(pasta / f"amostra_n{n}.csv", encoding="utf-8", newline="") as f:
        leitor = csv.reader(f, delimiter=SEP)
        next(leitor)  # cabeçalho
        return [(int(i), int(c)) for i, c in leitor]


class CacheLaco:
    """custo_laco_vazio(lote) medido uma vez por lote distinto."""

    def __init__(self) -> None:
        self._valores: dict[int, int] = {}

    def __call__(self, lote: int) -> int:
        if lote not in self._valores:
            self._valores[lote] = custo_laco_vazio(lote)
        return self._valores[lote]


def linhas_par(experimento: str, n: int, res: ResultadoPar, lote: int,
               laco_vazio_ns: int, modo: str, k="", chave="", r="") -> list[dict]:
    """Uma linha por repetição e estratégia (E1 e E2 com o mesmo lote)."""
    linhas = []
    for est, tempos, ordens in (("E1", res.tempos_e1, res.ordem_e1),
                                ("E2", res.tempos_e2, res.ordem_e2)):
        for rep, (ns, ordem) in enumerate(zip(tempos, ordens), start=1):
            linhas.append({
                "experimento": experimento, "estrategia": est, "n": n, "k": k,
                "modo": modo, "chave": chave, "repeticao": rep, "ordem": ordem,
                "lote": lote, "ns": ns, "laco_vazio_ns": laco_vazio_ns, "r": r,
            })
    return linhas


def registrar_ambiente(saida_dir: Path = PASTA_RESULTADOS) -> None:
    dados = ambiente.gravar(saida_dir / "tabelas" / "ambiente.json")
    print(f"ambiente.json gravado ({dados['coletado_em']})", flush=True)


def argumentos(descricao: str, extras=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=descricao)
    p.add_argument("--n", type=int, nargs="+", default=list(TAMANHOS))
    p.add_argument("--repeticoes", type=int, default=REPETICOES)
    p.add_argument("--saida-dir", type=Path, default=PASTA_RESULTADOS,
                   help="pasta-base; as tabelas vão em <base>/tabelas")
    if extras:
        extras(p)
    return p.parse_args()


def cronometro_progresso(rotulo: str):
    inicio = time.perf_counter()

    def avisar(msg: str) -> None:
        print(f"[{rotulo}] {msg} ({time.perf_counter() - inicio:.1f} s)", flush=True)

    return avisar

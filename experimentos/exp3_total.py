"""Experimento 3: custo total (preparação + k consultas `localizar`).

Uso: python -m experimentos.exp3_total [--n ...] [--repeticoes 30]
                                       [--saida-dir pasta]
Para cada n e k em {1, 10, 10^2, 10^3, 10^4}: E1 = quicksort3 + k chamadas de
localizar; E2 = construir_tabela + k chamadas de localizar. As k chaves são
sorteadas uniformemente em [0, 44] com random.Random(2024), fora do cronômetro,
e são as mesmas para E1 e E2. Lote = 1.
Arquivo: <saida-dir>/tabelas/exp3_total.csv
"""

from __future__ import annotations

import random
from pathlib import Path

from experimentos.comum import (AQUECIMENTOS, PASTA_RESULTADOS, REPETICOES, SEMENTE,
                                TAMANHOS, CacheLaco, argumentos,
                                cronometro_progresso, ler_amostra, linhas_par,
                                registrar_ambiente)
from src import estrategia1 as e1
from src import estrategia2 as e2
from src.medicao import gravar_tempos, medir_par, validar_e1_e2

KS = (1, 10, 100, 1_000, 10_000)


def gerar_chaves(k: int, semente: int = SEMENTE) -> list[int]:
    """k chaves uniformes em [0, 44]; a de k menor é prefixo da de k maior."""
    rng = random.Random(semente)
    return [rng.randint(0, 44) for _ in range(k)]


def total_e1(estado) -> None:
    a, chaves = estado
    e1.quicksort3(a, SEMENTE)
    for c in chaves:
        e1.localizar(a, c)


def total_e2(estado) -> None:
    registros, chaves = estado
    tabela = e2.construir_tabela(registros)
    for c in chaves:
        e2.localizar(tabela, c)


def rodar(tamanhos=TAMANHOS, repeticoes: int = REPETICOES,
          saida_dir: Path = PASTA_RESULTADOS) -> Path:
    avisar = cronometro_progresso("exp3")
    laco = CacheLaco()
    linhas = []
    for n in tamanhos:
        registros = ler_amostra(n)
        validar_e1_e2(registros, semente=SEMENTE)
        for k in KS:
            chaves = gerar_chaves(k)  # fora do cronômetro, igual para E1 e E2
            res = medir_par(
                prep_e1=lambda: (list(registros), chaves),
                exec_e1=total_e1,
                prep_e2=lambda: (registros, chaves),
                exec_e2=total_e2,
                repeticoes=repeticoes, aquecimentos=AQUECIMENTOS,
            )
            linhas += linhas_par("exp3", n, res, 1, laco(1), "localizar", k=k)
        avisar(f"n={n} ok")
    saida = saida_dir / "tabelas" / "exp3_total.csv"
    gravar_tempos(saida, linhas)
    avisar(f"gravado {saida}")
    return saida


def main() -> None:
    a = argumentos(__doc__.splitlines()[0])
    registrar_ambiente(a.saida_dir)
    rodar(a.n, a.repeticoes, a.saida_dir)


if __name__ == "__main__":
    main()

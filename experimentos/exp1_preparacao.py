"""Experimento 1: preparação (Quicksort da E1 x construção da tabela da E2).

Uso: python -m experimentos.exp1_preparacao [--n ...] [--repeticoes 30]
                                             [--saida-dir pasta]
Grava <saida-dir>/tabelas/exp1_preparacao.csv com os tempos brutos. Cada n é
validado (E1 == E2) antes de medir; se falhar, nada é gravado. Lote = 1.
"""

from __future__ import annotations

from pathlib import Path

from experimentos.comum import (AQUECIMENTOS, PASTA_RESULTADOS, REPETICOES, SEMENTE,
                                TAMANHOS, CacheLaco, argumentos,
                                cronometro_progresso, ler_amostra, linhas_par,
                                registrar_ambiente)
from src.estrategia1 import quicksort3
from src.estrategia2 import construir_tabela
from src.medicao import gravar_tempos, medir_par, validar_e1_e2


def rodar(tamanhos=TAMANHOS, repeticoes: int = REPETICOES,
          saida_dir: Path = PASTA_RESULTADOS) -> Path:
    avisar = cronometro_progresso("exp1")
    laco = CacheLaco()
    linhas = []
    for n in tamanhos:
        registros = ler_amostra(n)
        validar_e1_e2(registros, semente=SEMENTE)
        res = medir_par(
            prep_e1=lambda: list(registros),  # a cópia fica fora do cronômetro
            exec_e1=lambda a: quicksort3(a, SEMENTE),
            prep_e2=lambda: registros,
            exec_e2=construir_tabela,
            repeticoes=repeticoes, aquecimentos=AQUECIMENTOS,
        )
        linhas += linhas_par("exp1", n, res, 1, laco(1), "preparacao")
        avisar(f"n={n} ok")
    saida = saida_dir / "tabelas" / "exp1_preparacao.csv"
    gravar_tempos(saida, linhas)  # só depois de todas as validações
    avisar(f"gravado {saida}")
    return saida


def main() -> None:
    a = argumentos(__doc__.splitlines()[0])
    registrar_ambiente(a.saida_dir)
    rodar(a.n, a.repeticoes, a.saida_dir)


if __name__ == "__main__":
    main()

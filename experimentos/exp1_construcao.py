"""Experimento 1: custo de construção (Quicksort da E1 x tabela da E2) por n.

Uso: python -m experimentos.exp1_construcao [--n 1000 102004] [--repeticoes 30]
                                            [--saida caminho.csv]
Grava os tempos brutos em CSV longo (padrão: resultados/tabelas/exp1_construcao.csv).
Cada n é validado (E1 == E2) antes de medir; se falhar, nada é gravado.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from src.config import PASTA_PROCESSADOS, PASTA_TABELAS, SEP
from src.estrategia1 import quicksort3
from src.estrategia2 import construir_tabela
from src.medicao import gravar_tempos, medir_par, validar_e1_e2

SEMENTE = 2024
TAMANHOS = (1_000, 2_000, 5_000, 10_000, 20_000, 50_000, 102_004)


def ler_amostra(n: int) -> list[tuple[int, int]]:
    caminho = PASTA_PROCESSADOS / f"amostra_n{n}.csv"
    linhas = caminho.read_text(encoding="utf-8").splitlines()[1:]
    return [(int(i), int(c)) for i, c in (l.split(SEP) for l in linhas)]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--n", type=int, nargs="+", default=list(TAMANHOS))
    p.add_argument("--repeticoes", type=int, default=30)
    p.add_argument("--saida", type=Path,
                   default=PASTA_TABELAS / "exp1_construcao.csv")
    args = p.parse_args()

    linhas = []
    inicio = time.perf_counter()
    for n in args.n:
        registros = ler_amostra(n)
        validar_e1_e2(registros, semente=SEMENTE)  # levanta ErroValidacao
        r = medir_par(
            prep_e1=lambda: list(registros),  # cópia fora do cronômetro
            exec_e1=lambda a: quicksort3(a, SEMENTE),
            prep_e2=lambda: registros,
            exec_e2=construir_tabela,
            repeticoes=args.repeticoes,
        )
        for est, tempos, ordens in (("E1", r.tempos_e1, r.ordem_e1),
                                    ("E2", r.tempos_e2, r.ordem_e2)):
            for rep, (ns, ordem) in enumerate(zip(tempos, ordens), start=1):
                linhas.append({"experimento": "exp1", "estrategia": est, "n": n,
                               "k": "", "modo": "construcao", "chave": "",
                               "repeticao": rep, "ordem": ordem, "lote": 1,
                               "ns": ns})
        print(f"  n={n:>7} ok ({time.perf_counter() - inicio:.1f} s acumulados)",
              flush=True)
    gravar_tempos(args.saida, linhas)  # só chega aqui se todas as validações passaram
    print(f"Gravado: {args.saida}  ({time.perf_counter() - inicio:.1f} s no total)")


if __name__ == "__main__":
    main()

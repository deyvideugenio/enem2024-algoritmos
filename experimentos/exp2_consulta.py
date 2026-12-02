"""Experimento 2: consulta isolada (localizar e materializar) por chave.

Uso: python -m experimentos.exp2_consulta [--n ...] [--repeticoes 30]
                                          [--saida-dir pasta]
As estruturas (vetor ordenado da E1 e tabela da E2) são preparadas uma vez por
n, fora do cronômetro. Chaves 10, 20, 30 e 40. O lote é calibrado pela E1 (a
mais lenta) e usado pelas duas. Grava também o r de cada chave.
Arquivo: <saida-dir>/tabelas/exp2_consulta.csv
"""

from __future__ import annotations

from pathlib import Path

from experimentos.comum import (AQUECIMENTOS, PASTA_RESULTADOS, REPETICOES, SEMENTE,
                                TAMANHOS, CacheLaco, argumentos,
                                cronometro_progresso, ler_amostra, linhas_par,
                                registrar_ambiente)
from src import estrategia1 as e1
from src import estrategia2 as e2
from src.medicao import calibrar_lote, gravar_tempos, medir_par, validar_e1_e2

CHAVES = (10, 20, 30, 40)


def funcoes(modo: str, ordenado, tabela, chave: int):
    """(executar_e1, executar_e2) para o modo; o estado não é usado."""
    if modo == "localizar":
        return (lambda _: e1.localizar(ordenado, chave),
                lambda _: e2.localizar(tabela, chave))
    return (lambda _: e1.materializar(ordenado, chave),
            lambda _: e2.materializar(tabela, chave))


def rodar(tamanhos=TAMANHOS, repeticoes: int = REPETICOES,
          saida_dir: Path = PASTA_RESULTADOS) -> Path:
    avisar = cronometro_progresso("exp2")
    laco = CacheLaco()
    linhas = []
    for n in tamanhos:
        registros = ler_amostra(n)
        validar_e1_e2(registros, semente=SEMENTE)
        ordenado = list(registros)
        e1.quicksort3(ordenado, SEMENTE)   # preparação única, fora do cronômetro
        tabela = e2.construir_tabela(registros)
        for modo in ("localizar", "materializar"):
            for chave in CHAVES:
                exec_e1, exec_e2 = funcoes(modo, ordenado, tabela, chave)
                lote = calibrar_lote(exec_e1, None)  # pela mais lenta (E1)
                res = medir_par(lambda: None, exec_e1, lambda: None, exec_e2,
                                repeticoes=repeticoes, aquecimentos=AQUECIMENTOS,
                                lote_e1=lote, lote_e2=lote)
                r = e2.localizar(tabela, chave)[1]
                linhas += linhas_par("exp2", n, res, lote, laco(lote), modo,
                                     chave=chave, r=r)
        avisar(f"n={n} ok")
    saida = saida_dir / "tabelas" / "exp2_consulta.csv"
    gravar_tempos(saida, linhas)
    avisar(f"gravado {saida}")
    return saida


def main() -> None:
    a = argumentos(__doc__.splitlines()[0])
    registrar_ambiente(a.saida_dir)
    rodar(a.n, a.repeticoes, a.saida_dir)


if __name__ == "__main__":
    main()

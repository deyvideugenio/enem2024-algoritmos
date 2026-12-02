"""Fase 4: comparações do Quicksort 3 vias (e de Hoare) versus n·H e n·log2(n).

Uso: python -m experimentos.contagem_fase4
Grava resultados/tabelas/fase4_comparacoes.json.

Duas distribuições sintéticas de chaves em 0..44: uniforme e uma amostrada da
distribuição real de acertos (distribuicao_acertos.json). Cada condição é
repetida com 30 sementes (2024 a 2053); a semente controla os dados e o pivô.
H é calculado sobre cada amostra gerada. Reporta mediana e IQR.
"""

from __future__ import annotations

import json
import math
import random
import statistics
from collections import Counter

from src.config import PASTA_TABELAS
from src.estrategia1 import quicksort3_contado
from src.linha_de_base import quicksort_hoare_contado

SEMENTES = range(2024, 2054)
N_MAX = 102_004
TAMANHOS = (10**3, 10**4, 10**5, N_MAX)


def entropia(chaves: list[int]) -> float:
    n = len(chaves)
    return -sum(v / n * math.log2(v / n) for v in Counter(chaves).values())


def resumo(valores: list[float]) -> dict:
    q1, _, q3 = statistics.quantiles(valores, n=4, method="inclusive")
    return {"mediana": statistics.median(valores), "q1": q1, "q3": q3,
            "iqr": q3 - q1}


def main() -> None:
    real = json.loads((PASTA_TABELAS / "distribuicao_acertos.json").read_text("utf-8"))
    valores = [int(k) for k in real["contagens"]]
    pesos = list(real["contagens"].values())
    algoritmos = {"quicksort_3_vias": quicksort3_contado,
                  "hoare_2_vias": quicksort_hoare_contado}

    linhas = []
    for dist in ("uniforme_0_44", "empirica_enem"):
        for n in TAMANHOS:
            medidas = {nome: {"c": [], "r_nh": [], "r_nlog": []}
                       for nome in algoritmos}
            hs = []
            for semente in SEMENTES:
                rng = random.Random(semente)
                if dist == "uniforme_0_44":
                    chaves = [rng.randint(0, 44) for _ in range(n)]
                else:
                    chaves = rng.choices(valores, weights=pesos, k=n)
                h = entropia(chaves)
                hs.append(h)
                for nome, funcao in algoritmos.items():
                    registros = list(enumerate(chaves))
                    comp = funcao(registros, semente)
                    m = medidas[nome]
                    m["c"].append(comp)
                    m["r_nh"].append(comp / (n * h))
                    m["r_nlog"].append(comp / (n * math.log2(n)))
            for nome, m in medidas.items():
                linhas.append({
                    "distribuicao": dist, "algoritmo": nome, "n": n,
                    "repeticoes": len(SEMENTES),
                    "H_mediana_bits": statistics.median(hs),
                    "comparacoes": resumo(m["c"]),
                    "razao_n_H": resumo(m["r_nh"]),
                    "razao_n_log2n": resumo(m["r_nlog"]),
                })
    saida = {"sementes": [SEMENTES[0], SEMENTES[-1]], "linhas": linhas}
    (PASTA_TABELAS / "fase4_comparacoes.json").write_text(
        json.dumps(saida, ensure_ascii=False, indent=2), "utf-8")
    print(f"{'distribuição':<14}{'algoritmo':<17}{'n':>7} {'H':>6} "
          f"{'comp(med)':>10} {'c/(nH) med [IQR]':>20} {'c/(n log2n) med [IQR]':>24}")
    for r in linhas:
        a, b = r["razao_n_H"], r["razao_n_log2n"]
        print(f"{r['distribuicao']:<14}{r['algoritmo']:<17}{r['n']:>7} "
              f"{r['H_mediana_bits']:>6.3f} {r['comparacoes']['mediana']:>10.0f} "
              f"{a['mediana']:>11.3f} [{a['iqr']:.3f}] "
              f"{b['mediana']:>13.3f} [{b['iqr']:.3f}]")


if __name__ == "__main__":
    main()

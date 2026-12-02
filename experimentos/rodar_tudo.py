"""Roda toda a coleta: o extra, depois (após pausa) os Experimentos 1, 2 e 3.

Uso: python -m experimentos.rodar_tudo [--pausa 180] [--bloco 60]
         [--n ...] [--repeticoes 30] [--saida-dir pasta]
Deixe o notebook na tomada e feche os outros programas antes de começar.
Ordem: ambiente.json -> extra de intercalação -> pausa -> Exp. 1 -> Exp. 2 ->
Exp. 3 -> resumos. Mostra o progresso e o tempo total no fim.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from experimentos import (exp1_preparacao, exp2_consulta, exp3_total,
                          extra_intercalacao, resumir)
from experimentos.comum import (PASTA_RESULTADOS, REPETICOES, TAMANHOS,
                                registrar_ambiente)
from experimentos.extra_intercalacao import pausar
from src.ambiente import estado_git


def exigir_arvore_limpa(estado: dict | None = None) -> None:
    """Para se houver alterações não commitadas (ou se o git não responder).

    Assim o hash gravado em ambiente.json identifica exatamente o código medido.
    """
    estado = estado or estado_git()
    if estado["alteracoes_nao_commitadas"] is None:
        raise SystemExit("Não consegui consultar o git; nada foi rodado.")
    if estado["alteracoes_nao_commitadas"]:
        raise SystemExit(
            "Há alterações não commitadas (git status --porcelain não está "
            "vazio). Faça o commit (ou descarte as alterações) e rode de novo; "
            "nada foi rodado.")


def rodar(pausa: int = 180, bloco: float = 60, tamanhos=TAMANHOS,
          repeticoes: int = REPETICOES,
          saida_dir: Path = PASTA_RESULTADOS) -> float:
    inicio = time.perf_counter()
    registrar_ambiente(saida_dir)
    print("\n=== Etapa 1/5: extra de intercalação ===", flush=True)
    extra_intercalacao.rodar(bloco, pausa, saida_dir)
    pausar(pausa, "Experimento 1")
    print("\n=== Etapa 2/5: Experimento 1 (preparação) ===", flush=True)
    exp1_preparacao.rodar(tamanhos, repeticoes, saida_dir)
    print("\n=== Etapa 3/5: Experimento 2 (consulta isolada) ===", flush=True)
    exp2_consulta.rodar(tamanhos, repeticoes, saida_dir)
    print("\n=== Etapa 4/5: Experimento 3 (custo total) ===", flush=True)
    exp3_total.rodar(tamanhos, repeticoes, saida_dir)
    print("\n=== Etapa 5/5: resumos ===", flush=True)
    resumir.rodar(saida_dir)
    total = time.perf_counter() - inicio
    print(f"\nTempo total: {total / 60:.1f} min ({total:.0f} s)")
    return total


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--pausa", type=int, default=180)
    p.add_argument("--bloco", type=float, default=60)
    p.add_argument("--n", type=int, nargs="+", default=list(TAMANHOS))
    p.add_argument("--repeticoes", type=int, default=REPETICOES)
    p.add_argument("--saida-dir", type=Path, default=PASTA_RESULTADOS)
    a = p.parse_args()
    exigir_arvore_limpa()
    rodar(a.pausa, a.bloco, a.n, a.repeticoes, a.saida_dir)


if __name__ == "__main__":
    main()

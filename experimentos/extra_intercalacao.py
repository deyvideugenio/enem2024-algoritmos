"""Experimento extra (só para apresentação): efeito do aquecimento e da ordem.

Uso: python -m experimentos.extra_intercalacao [--bloco 60] [--pausa 180]
                                               [--saida-dir pasta]
Condição: Experimento 1 com n = n_máx. Três arranjos de duração fixa (a E1 é
~12 vezes mais lenta que a E2, então um R fixo não deixa o aquecimento aparecer):
  A: E1 repetida por 60 s, depois E2 por 60 s;
  B: E2 por 60 s, depois E1 por 60 s;
  C: intercalado por 120 s, alternando quem vai primeiro em cada par.
Pausa de 3 min antes de cada arranjo. Saídas em <saida-dir>/apresentacao/:
intercalacao.csv, resumo_intercalacao.csv e intercalacao.png. Nada daqui entra
nos resumos do artigo.
"""

from __future__ import annotations

import argparse
import csv
import statistics
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from experimentos.comum import PASTA_RESULTADOS, SEMENTE, ler_amostra  # noqa: E402
from src.config import SEP  # noqa: E402
from src.estrategia1 import quicksort3  # noqa: E402
from src.estrategia2 import construir_tabela  # noqa: E402
from src.medicao import medir_uma, resumo, validar_e1_e2  # noqa: E402

N_MAX = 102_004
COR_E1, COR_E2 = "#0072B2", "#E69F00"
COLUNAS = ["arranjo", "estrategia", "indice_execucao", "instante_ns", "ns"]
TITULOS = {
    "A": "A) E1 por {b} s, depois E2 por {b} s",
    "B": "B) E2 por {b} s, depois E1 por {b} s",
    "C": "C) intercalado por {c} s, alternando quem vai primeiro",
}


def pausar(segundos: int, rotulo: str) -> None:
    """Pausa com aviso na tela (a cada 30 s)."""
    restante = segundos
    while restante > 0:
        print(f"  >> Pausa antes do {rotulo}: restam {restante} s "
              "(não use o computador)", flush=True)
        passo = min(30, restante)
        time.sleep(passo)
        restante -= passo


def rodar_arranjo(arranjo: str, registros, duracao_s: float) -> list[dict]:
    """Executa um arranjo e devolve uma linha por execução medida."""
    medidores = {
        "E1": lambda: medir_uma(lambda: list(registros),
                                lambda a: quicksort3(a, SEMENTE)),
        "E2": lambda: medir_uma(lambda: registros, construir_tabela),
    }
    linhas: list[dict] = []
    inicio = time.perf_counter_ns()

    def medir(est: str) -> None:
        instante = time.perf_counter_ns() - inicio
        ns = medidores[est]()
        linhas.append({"arranjo": arranjo, "estrategia": est,
                       "indice_execucao": len(linhas), "instante_ns": instante,
                       "ns": ns})

    def bloco(est: str) -> None:
        fim = time.perf_counter_ns() + int(duracao_s * 1e9)
        while time.perf_counter_ns() < fim:
            medir(est)

    if arranjo == "A":
        bloco("E1")
        bloco("E2")
    elif arranjo == "B":
        bloco("E2")
        bloco("E1")
    else:  # C: pares alternados por 2 blocos de duração
        fim = time.perf_counter_ns() + int(2 * duracao_s * 1e9)
        par = 0
        while time.perf_counter_ns() < fim:
            ordem = ("E1", "E2") if par % 2 == 0 else ("E2", "E1")
            for est in ordem:
                medir(est)
            par += 1
    return linhas


def resumir_arranjos(linhas: list[dict]) -> list[dict]:
    saida = []
    for arranjo in sorted({l["arranjo"] for l in linhas}):
        por = {est: [l["ns"] for l in linhas
                     if l["arranjo"] == arranjo and l["estrategia"] == est]
               for est in ("E1", "E2")}
        r1, r2 = resumo(por["E1"]), resumo(por["E2"])
        saida.append({
            "arranjo": arranjo,
            "execucoes_e1": r1["R"], "mediana_e1": r1["mediana"],
            "iqr_e1": r1["iqr"],
            "execucoes_e2": r2["R"], "mediana_e2": r2["mediana"],
            "iqr_e2": r2["iqr"],
            "razao_t1_t2": round(r1["mediana"] / r2["mediana"], 4),
        })
    return saida


def figura(linhas: list[dict], resumos: list[dict], caminho: Path,
           bloco: float) -> None:
    fig, eixos = plt.subplots(3, 1, figsize=(8, 9), sharex=True, sharey=True)
    nomes = {"E1": "E1: Quicksort 3 vias", "E2": "E2: endereçamento direto"}
    cores = {"E1": COR_E1, "E2": COR_E2}
    for ax, res in zip(eixos, resumos):
        arranjo = res["arranjo"]
        for est in ("E1", "E2"):
            pts = [l for l in linhas
                   if l["arranjo"] == arranjo and l["estrategia"] == est]
            ax.plot([l["instante_ns"] / 1e9 for l in pts],
                    [l["ns"] / 1e6 for l in pts], ".", ms=3, alpha=0.7,
                    color=cores[est], label=nomes[est])
            ax.axhline(res[f"mediana_{est.lower()}"] / 1e6, color=cores[est],
                       lw=1.2, ls="--")
        razao = f"{res['razao_t1_t2']:.1f}".replace(".", ",")
        ax.set_title(TITULOS[arranjo].format(b=f"{bloco:g}", c=f"{2 * bloco:g}")
                     + f"  —  T₁/T₂ = {razao}", loc="left", fontsize=10)
        ax.set_ylabel("Tempo por execução (ms)")
        ax.grid(alpha=0.25, lw=0.5)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
    eixos[0].legend(loc="upper right", frameon=False, fontsize=9,
                    title="linha tracejada = mediana", title_fontsize=8)
    eixos[-1].set_xlabel("Instante desde o início do arranjo (s)")
    fig.tight_layout()
    fig.savefig(caminho, dpi=300)
    plt.close(fig)


def gravar_csv(caminho: Path, colunas: list[str], linhas: list[dict]) -> None:
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colunas, delimiter=SEP,
                           lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)


def rodar(bloco: float = 60, pausa: int = 180,
          saida_dir: Path = PASTA_RESULTADOS, n: int = N_MAX) -> Path:
    registros = ler_amostra(n)
    validar_e1_e2(registros, semente=SEMENTE)
    pasta = saida_dir / "apresentacao"
    pasta.mkdir(parents=True, exist_ok=True)
    linhas: list[dict] = []
    for arranjo in ("A", "B", "C"):
        pausar(pausa, f"arranjo {arranjo}")
        print(f"[extra] arranjo {arranjo} em andamento ...", flush=True)
        linhas += rodar_arranjo(arranjo, registros, bloco)
        print(f"[extra] arranjo {arranjo} concluído "
              f"({sum(l['arranjo'] == arranjo for l in linhas)} execuções)",
              flush=True)
    resumos = resumir_arranjos(linhas)
    gravar_csv(pasta / "intercalacao.csv", COLUNAS, linhas)
    gravar_csv(pasta / "resumo_intercalacao.csv", list(resumos[0]), resumos)
    figura(linhas, resumos, pasta / "intercalacao.png", bloco)
    print(f"[extra] gravado em {pasta}")
    return pasta


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--bloco", type=float, default=60, help="segundos por bloco")
    p.add_argument("--pausa", type=int, default=180, help="segundos antes de cada arranjo")
    p.add_argument("--saida-dir", type=Path, default=PASTA_RESULTADOS)
    a = p.parse_args()
    rodar(a.bloco, a.pausa, a.saida_dir)


if __name__ == "__main__":
    main()

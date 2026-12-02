"""Fase 5: gera a base filtrada (MG) e as amostras dos experimentos.

Uso: python -m src.preprocessar
Saídas em dados/processados/: base_mg.csv, amostra_n{n}.csv e manifesto.json.
Fora da medição de tempo, então pandas é permitido.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.config import (ARQ_RESULTADOS, CADERNOS_CN_VALIDOS, ENCODING,
                        PASTA_PROCESSADOS, PASTA_TABELAS, SEP)
from src.distribuicao import entropia
from src.verificar_dados import contar_acertos

COLUNAS = ["SG_UF_ESC", "TP_DEPENDENCIA_ADM_ESC", "TP_PRESENCA_CN",
           "CO_PROVA_CN", "TX_RESPOSTAS_CN", "TX_GABARITO_CN"]
TAMANHOS = (1_000, 2_000, 5_000, 10_000, 20_000, 50_000, None)  # None = n_máx
SEMENTE_BASE = 2024

Linha = tuple[int, int, str, str]  # id, c, caderno, dependencia


def ler_base(caminho: Path, uf: str = "MG", tamanho_bloco: int = 500_000,
             cadernos: set[str] = CADERNOS_CN_VALIDOS) -> list[Linha]:
    """Lê o CSV do INEP em blocos e devolve (id, c, caderno, dependencia).

    O id é sequencial (0, 1, ...) na ordem das linhas do arquivo.
    """
    base: list[Linha] = []
    leitor = pd.read_csv(caminho, sep=SEP, encoding=ENCODING, usecols=COLUNAS,
                         dtype=str, chunksize=tamanho_bloco)
    for bloco in leitor:
        bloco = bloco[(bloco["SG_UF_ESC"] == uf)
                      & (bloco["TP_PRESENCA_CN"] == "1")
                      & bloco["CO_PROVA_CN"].isin(cadernos)]
        for resp, gab, cad, dep in zip(
                bloco["TX_RESPOSTAS_CN"].fillna(""),
                bloco["TX_GABARITO_CN"].fillna(""),
                bloco["CO_PROVA_CN"],
                bloco["TP_DEPENDENCIA_ADM_ESC"].fillna("")):
            base.append((len(base), contar_acertos(resp, gab), cad, dep))
    return base


def amostrar(n_base: int, n: int, semente: int) -> list[int]:
    """Ids sorteados sem reposição, na ordem devolvida por sample."""
    return random.Random(semente).sample(range(n_base), n)


def distribuicao(base: list[Linha]) -> dict[str, int]:
    contagem = Counter(c for _, c, _, _ in base)
    return {str(k): contagem[k] for k in sorted(contagem)}


def gravar_csv(caminho: Path, cabecalho: str, linhas) -> None:
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        f.write(cabecalho + "\n")
        for linha in linhas:
            f.write(SEP.join(map(str, linha)) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--uf", default="MG")
    parser.add_argument("--bloco", type=int, default=500_000)
    args = parser.parse_args()

    print("Lendo RESULTADOS_2024.csv em blocos (alguns minutos) ...", flush=True)
    base = ler_base(ARQ_RESULTADOS, args.uf, args.bloco)
    dist = distribuicao(base)

    verificado = json.loads(
        (PASTA_TABELAS / "verificacao_dados.json").read_text("utf-8")
    )["resultados"]["distribuicao_acertos"]
    if dist != verificado:
        raise SystemExit("Distribuição de c da base difere de "
                         "verificacao_dados.json; nada foi gravado.")
    print(f"Validação ok: {len(base):,} registros, distribuição idêntica."
          .replace(",", "."))

    PASTA_PROCESSADOS.mkdir(parents=True, exist_ok=True)
    gravar_csv(PASTA_PROCESSADOS / "base_mg.csv", SEP.join(
        ["id", "c", "caderno", "dependencia"]), base)

    por_id = {linha[0]: linha[1] for linha in base}
    amostras = []
    for indice, tam in enumerate(TAMANHOS):
        n = tam or len(base)
        semente = SEMENTE_BASE + indice
        ids = amostrar(len(base), n, semente)
        gravar_csv(PASTA_PROCESSADOS / f"amostra_n{n}.csv", "id;c",
                   ((i, por_id[i]) for i in ids))
        h = entropia(dict(Counter(por_id[i] for i in ids)))
        amostras.append({"n": n, "semente": semente, "H_bits": h,
                         "arquivo": f"amostra_n{n}.csv"})
        print(f"  n={n:>7}  semente={semente}  H={h:.4f} bits")

    manifesto = {
        "gerado_em": datetime.now().astimezone().isoformat(timespec="seconds"),
        "n_base": len(base),
        "filtro": {"uf": args.uf, "TP_PRESENCA_CN": "1",
                   "cadernos": sorted(CADERNOS_CN_VALIDOS)},
        "bloco_leitura": args.bloco,
        "semente_base": SEMENTE_BASE,
        "H_base_bits": entropia({int(k): v for k, v in dist.items()}),
        "validacao_distribuicao_igual_verificacao_dados": True,
        "amostras": amostras,
    }
    (PASTA_PROCESSADOS / "manifesto.json").write_text(
        json.dumps(manifesto, ensure_ascii=False, indent=2), "utf-8")
    print("Manifesto gravado.")


if __name__ == "__main__":
    main()

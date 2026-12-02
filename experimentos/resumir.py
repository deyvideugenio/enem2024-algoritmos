"""Resume os CSVs brutos dos Experimentos 1, 2 e 3.

Uso: python -m experimentos.resumir [--saida-dir pasta]
Lê <saida-dir>/tabelas/exp{1_preparacao,2_consulta,3_total}.csv e grava
resumo_exp1.csv, resumo_exp2.csv e resumo_exp3.csv na mesma pasta, com mediana,
q1, q3 e IQR de cada estratégia e a razão T1/T2 das medianas. No Exp. 2 também
a mediana com o laço vazio descontado (coluna só informativa).
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from src.config import SEP
from src.medicao import resumo

PASTA_RESULTADOS = Path(__file__).resolve().parents[1] / "resultados"

# arquivo bruto -> (arquivo do resumo, colunas que definem a condição)
ARQUIVOS = {
    "exp1_preparacao.csv": ("resumo_exp1.csv", ["n"]),
    "exp2_consulta.csv": ("resumo_exp2.csv", ["n", "modo", "chave"]),
    "exp3_total.csv": ("resumo_exp3.csv", ["n", "k"]),
}


def ler(caminho: Path) -> list[dict]:
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=SEP))


def resumir(linhas: list[dict], grupo: list[str], extras: list[str],
            descontar_laco: bool = False) -> list[dict]:
    """Uma linha de resumo por condição (valores de `grupo`)."""
    condicoes: dict[tuple, dict] = {}
    for l in linhas:
        c = condicoes.setdefault(tuple(l[g] for g in grupo),
                                 {"E1": [], "E2": [], "extra": {}})
        c[l["estrategia"]].append(int(l["ns"]))
        for e in extras:
            c["extra"][e] = l[e]
    saida = []
    for chave in sorted(condicoes, key=lambda t: [int(x) if x.isdigit() else x
                                                  for x in t]):
        c = condicoes[chave]
        r1, r2 = resumo(c["E1"]), resumo(c["E2"])
        linha = dict(zip(grupo, chave))
        linha.update(c["extra"])
        linha["R"] = r1["R"]
        for nome, r in (("e1", r1), ("e2", r2)):
            for campo in ("mediana", "q1", "q3", "iqr"):
                linha[f"{campo}_{nome}"] = r[campo]
        linha["razao_t1_t2"] = round(r1["mediana"] / r2["mediana"], 4)
        if descontar_laco:  # só informativo; não entra nas conclusões
            laco = int(c["extra"]["laco_vazio_ns"])
            linha["mediana_e1_sem_laco"] = r1["mediana"] - laco
            linha["mediana_e2_sem_laco"] = r2["mediana"] - laco
        saida.append(linha)
    return saida


def gravar(caminho: Path, linhas: list[dict]) -> None:
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]), delimiter=SEP,
                           lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)


def rodar(saida_dir: Path = PASTA_RESULTADOS) -> list[Path]:
    pasta = saida_dir / "tabelas"
    gerados = []
    for bruto, (resumo_nome, grupo) in ARQUIVOS.items():
        exp2 = resumo_nome == "resumo_exp2.csv"
        extras = (["r"] if exp2 else []) + ["lote", "laco_vazio_ns"]
        linhas = resumir(ler(pasta / bruto), grupo, extras, descontar_laco=exp2)
        gravar(pasta / resumo_nome, linhas)
        gerados.append(pasta / resumo_nome)
        print(f"gravado {pasta / resumo_nome} ({len(linhas)} condições)")
    return gerados


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--saida-dir", type=Path, default=PASTA_RESULTADOS)
    rodar(p.parse_args().saida_dir)


if __name__ == "__main__":
    main()

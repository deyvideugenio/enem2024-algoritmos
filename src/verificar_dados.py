"""Confere os microdados do ENEM 2024 antes de qualquer experimento.

Responde, com os dados reais, às perguntas que o dicionário não fecha sozinho:

1. Quantas linhas o RESULTADOS_2024.csv tem e quantas ficam em cada filtro
   (SG_UF_ESC preenchida, escola em MG, presente em CN)?
2. Quais cadernos de CN (CO_PROVA_CN) aparecem no recorte?
3. Onde está o item anulado? O dicionário diz que ele aparece como "X" em
   TX_GABARITO no ITENS_PROVA_2024.csv; o script confere se o "X" também
   aparece em TX_GABARITO_CN do arquivo de resultados.
4. Quais caracteres aparecem nas respostas (esperado: A-E, "*" e ".")?
5. Prévia da distribuição de acertos no recorte (a chave c do artigo).

Uso (na pasta do projeto, com o ambiente virtual ativado):
    python -m src.verificar_dados

O relatório sai no terminal e em resultados/tabelas/verificacao_dados.json.
Nada aqui é cronometrado: é a etapa de preparação (Figura 1 do artigo).
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

from src.config import (CADERNOS_CN_VALIDOS, ENCODING, PASTA_DADOS_INEP,
                        PASTA_TABELAS, SEP)

SAIDA_JSON = PASTA_TABELAS / "verificacao_dados.json"

COLUNAS_RESULTADOS = [
    "SG_UF_ESC",
    "TP_DEPENDENCIA_ADM_ESC",
    "TP_PRESENCA_CN",
    "CO_PROVA_CN",
    "TX_RESPOSTAS_CN",
    "TX_GABARITO_CN",
]

# Rótulos dos cadernos de CN (dicionário, aba RESULTADOS_2024).
# 1377, 1378, 1380 e 1428 foram excluídos dos microdados (Leia-Me, seção 3).
CADERNOS_CN = {
    "1419": "Azul", "1420": "Amarela", "1421": "Verde", "1422": "Cinza",
    "1423": "Verde - Ampliada", "1424": "Verde - Superampliada",
    "1426": "Laranja - Adaptada Ledor", "1427": "Roxa - Videoprova - Libras",
    "1428": "Roxa - Videoprova - Libras - Ampliada",
    "1373": "Azul (Reaplicação)", "1374": "Amarela (Reaplicação)",
    "1375": "Cinza (Reaplicação)", "1376": "Verde (Reaplicação)",
    "1377": "Verde - Ampliada (Reaplicação)",
    "1378": "Verde - Superampliada (Reaplicação)",
    "1380": "Laranja - Adaptada Ledor (Reaplicação)",
}


def contar_acertos(respostas: str, gabarito: str) -> int:
    """Total de posições em que a resposta coincide com o gabarito.

    "." (branco) e "*" (dupla marcação) nunca coincidem com uma letra do
    gabarito, e um item anulado ("X") nunca coincide com uma resposta.
    Por isso os três casos contam como não acerto sem tratamento especial.
    """
    return sum(r == g for r, g in zip(respostas[:45], gabarito[:45]))


def verificar_itens(caminho: Path) -> dict:
    """Itens de CN anulados (TX_GABARITO == "X") ou abandonados, por caderno."""
    itens = pd.read_csv(caminho, sep=SEP, encoding=ENCODING, dtype=str)
    cn = itens[itens["SG_AREA"] == "CN"]
    anulados = cn[(cn["TX_GABARITO"] == "X") | (cn["IN_ITEM_ABAN"] == "1")]
    por_caderno = defaultdict(list)
    for _, linha in anulados.iterrows():
        por_caderno[linha["CO_PROVA"]].append(
            {
                "posicao": linha["CO_POSICAO"],
                "co_item": linha["CO_ITEM"],
                "gabarito": linha["TX_GABARITO"],
                "abandonado": linha["IN_ITEM_ABAN"],
                "motivo": linha.get("TX_MOTIVO_ABAN"),
            }
        )
    return {
        "itens_cn": int(len(cn)),
        "cadernos_cn": sorted(cn["CO_PROVA"].unique().tolist()),
        "anulados_ou_abandonados": dict(por_caderno),
    }


def verificar_resultados(caminho: Path, uf: str, tamanho_bloco: int) -> dict:
    """Percorre o arquivo de resultados em blocos e acumula as contagens."""
    total = sem_uf = na_uf = presentes_cn = no_recorte = 0
    por_caderno = Counter()
    por_dependencia = Counter()
    caracteres = Counter()
    tamanhos_resp = Counter()
    gabaritos = defaultdict(Counter)  # caderno -> gabaritos distintos
    acertos = Counter()

    leitor = pd.read_csv(
        caminho,
        sep=SEP,
        encoding=ENCODING,
        usecols=COLUNAS_RESULTADOS,
        dtype=str,
        chunksize=tamanho_bloco,
    )
    for bloco in leitor:
        total += len(bloco)
        sem_uf += int(bloco["SG_UF_ESC"].isna().sum())
        bloco = bloco[bloco["SG_UF_ESC"] == uf]
        na_uf += len(bloco)
        bloco = bloco[bloco["TP_PRESENCA_CN"] == "1"]
        presentes_cn += len(bloco)
        # Exclui cadernos de reaplicação (regra no CLAUDE.md).
        bloco = bloco[bloco["CO_PROVA_CN"].isin(CADERNOS_CN_VALIDOS)]
        no_recorte += len(bloco)

        por_caderno.update(bloco["CO_PROVA_CN"].fillna("vazio"))
        por_dependencia.update(bloco["TP_DEPENDENCIA_ADM_ESC"].fillna("vazio"))
        for resp, gab, cad in zip(
            bloco["TX_RESPOSTAS_CN"].fillna(""),
            bloco["TX_GABARITO_CN"].fillna(""),
            bloco["CO_PROVA_CN"].fillna("vazio"),
        ):
            caracteres.update(resp)
            tamanhos_resp[len(resp)] += 1
            gabaritos[cad][gab] += 1
            acertos[contar_acertos(resp, gab)] += 1
        print(f"  ... {total:,} linhas lidas".replace(",", "."), flush=True)

    gabaritos_resumo = {}
    for cad, contagem in gabaritos.items():
        distintos = list(contagem)
        gabaritos_resumo[cad] = {
            "nome": CADERNOS_CN.get(cad, "?"),
            "gabaritos_distintos": len(distintos),
            "exemplo": distintos[0],
            "posicoes_com_X": [i + 1 for i, ch in enumerate(distintos[0]) if ch == "X"],
        }

    return {
        "linhas_total": total,
        "sg_uf_esc_vazia": sem_uf,
        f"escola_em_{uf}": na_uf,
        f"escola_em_{uf}_e_presente_cn": presentes_cn,
        f"escola_em_{uf}_presente_cn_caderno_valido": no_recorte,
        "excluidos_caderno_reaplicacao": presentes_cn - no_recorte,
        "por_caderno_cn": {
            k: {"nome": CADERNOS_CN.get(k, "?"), "n": v}
            for k, v in sorted(por_caderno.items())
        },
        "por_dependencia_adm": dict(sorted(por_dependencia.items())),
        "caracteres_nas_respostas": dict(sorted(caracteres.items())),
        "tamanhos_das_respostas": dict(sorted(tamanhos_resp.items())),
        "gabaritos_por_caderno": gabaritos_resumo,
        "distribuicao_acertos": {str(k): acertos[k] for k in sorted(acertos)},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pasta", type=Path, default=PASTA_DADOS_INEP,
                        help="pasta com RESULTADOS_2024.csv e ITENS_PROVA_2024.csv")
    parser.add_argument("--uf", default="MG")
    parser.add_argument("--bloco", type=int, default=500_000,
                        help="linhas lidas por vez (diminua se faltar memória)")
    args = parser.parse_args()

    arq_itens = args.pasta / "ITENS_PROVA_2024.csv"
    arq_result = args.pasta / "RESULTADOS_2024.csv"
    for arq in (arq_itens, arq_result):
        if not arq.exists():
            raise SystemExit(f"Arquivo não encontrado: {arq}\n"
                             "Use --pasta ou a variável ENEM_DADOS, ou deixe a pasta "
                             "do INEP em microdados_enem_2024/ na raiz do projeto.")

    print("1/2 Lendo ITENS_PROVA_2024.csv ...")
    rel_itens = verificar_itens(arq_itens)
    print("2/2 Lendo RESULTADOS_2024.csv em blocos (pode levar alguns minutos) ...")
    rel_result = verificar_resultados(arq_result, args.uf, args.bloco)

    relatorio = {"itens_prova": rel_itens, "resultados": rel_result}
    SAIDA_JSON.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_JSON.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8")

    r = rel_result
    print("\n================ RESUMO ================")
    linhas = [
        ("Linhas no arquivo de resultados", r["linhas_total"]),
        ("SG_UF_ESC vazia", r["sg_uf_esc_vazia"]),
        (f"Escola em {args.uf}", r[f"escola_em_{args.uf}"]),
        ("... e presente em CN", r[f"escola_em_{args.uf}_e_presente_cn"]),
        ("... excluídos (reaplicação)", r["excluidos_caderno_reaplicacao"]),
        ("... recorte final (n_máx)",
         r[f"escola_em_{args.uf}_presente_cn_caderno_valido"]),
    ]
    for rotulo, valor in linhas:
        print(f"{rotulo:<32}: {valor:>12,}".replace(",", "."))
    print("\nCadernos de CN no recorte:")
    for cod, info in r["por_caderno_cn"].items():
        print(f"  {cod} {info['nome']:<40} {info['n']:>10,}".replace(",", "."))
    print("\nItem anulado/abandonado (ITENS_PROVA_2024):")
    for cad, itens in rel_itens["anulados_ou_abandonados"].items():
        print(f"  caderno {cad}: posições {[i['posicao'] for i in itens]}")
    print("\n'X' no TX_GABARITO_CN do arquivo de resultados:")
    for cad, info in r["gabaritos_por_caderno"].items():
        print(f"  {cad}: posições {info['posicoes_com_X']} "
              f"({info['gabaritos_distintos']} gabarito(s) distinto(s))")
    print(f"\nCaracteres nas respostas: {''.join(r['caracteres_nas_respostas'])}")
    print(f"Relatório completo: {SAIDA_JSON}")


if __name__ == "__main__":
    main()

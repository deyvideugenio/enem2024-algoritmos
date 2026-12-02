"""Testes dos scripts de experimento: estrutura das saídas, não os tempos."""

import csv

import pytest

from experimentos import (exp1_preparacao, exp2_consulta, exp3_total,
                          extra_intercalacao, resumir)
from experimentos.comum import ler_amostra, linhas_par
from src import config
from src.medicao import COLUNAS_CSV, ResultadoPar

pytestmark_dados = pytest.mark.skipif(
    not (config.PASTA_PROCESSADOS / "amostra_n1000.csv").exists(),
    reason="amostras de dados/processados/ não existem nesta máquina")


def ler_csv(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def test_gerar_chaves_determinista_uniforme_e_prefixo():
    a = exp3_total.gerar_chaves(10_000)
    assert a == exp3_total.gerar_chaves(10_000)
    assert set(a) <= set(range(45)) and len(set(a)) == 45
    assert exp3_total.gerar_chaves(100) == a[:100]


def test_ler_amostra_com_csv(tmp_path):
    (tmp_path / "amostra_n3.csv").write_text("id;c\n7;1\n2;44\n9;0\n",
                                             encoding="utf-8")
    assert ler_amostra(3, tmp_path) == [(7, 1), (2, 44), (9, 0)]


def test_linhas_par_mesmo_lote_e_colunas():
    res = ResultadoPar([10, 11], [1, 2], [1, 2], [2, 1])
    linhas = linhas_par("exp2", 1000, res, 64, 33, "localizar", chave=10, r=5)
    assert len(linhas) == 4
    assert {l["lote"] for l in linhas} == {64}
    assert {l["laco_vazio_ns"] for l in linhas} == {33}
    assert set(linhas[0]) == set(COLUNAS_CSV)
    assert [l["estrategia"] for l in linhas] == ["E1", "E1", "E2", "E2"]


def test_resumir_mediana_quartis_e_razao():
    linhas = []
    for est, base in (("E1", 100), ("E2", 10)):
        for rep in range(1, 10):
            linhas.append({"estrategia": est, "n": "1000", "ns": str(base * rep),
                           "lote": "1", "laco_vazio_ns": "7"})
    r = resumir.resumir(linhas, ["n"], ["lote", "laco_vazio_ns"])[0]
    assert r["mediana_e1"] == 500 and r["q1_e1"] == 300 and r["q3_e1"] == 700
    assert r["iqr_e1"] == 400 and r["mediana_e2"] == 50
    assert r["razao_t1_t2"] == 10
    assert "mediana_e1_sem_laco" not in r
    d = resumir.resumir(linhas, ["n"], ["lote", "laco_vazio_ns"],
                        descontar_laco=True)[0]
    assert d["mediana_e1_sem_laco"] == 493 and d["mediana_e2_sem_laco"] == 43


@pytestmark_dados
def test_experimentos_geram_csvs_corretos(tmp_path):
    exp1_preparacao.rodar([1000], 2, tmp_path)
    exp2_consulta.rodar([1000], 2, tmp_path)
    exp3_total.rodar([1000], 2, tmp_path)
    tab = tmp_path / "tabelas"

    e1 = ler_csv(tab / "exp1_preparacao.csv")
    assert list(e1[0]) == COLUNAS_CSV
    assert len(e1) == 2 * 2 and {l["lote"] for l in e1} == {"1"}
    assert {l["modo"] for l in e1} == {"preparacao"}

    e2 = ler_csv(tab / "exp2_consulta.csv")
    assert len(e2) == 2 * 4 * 2 * 2  # modos x chaves x estratégias x R
    assert {l["chave"] for l in e2} == {"10", "20", "30", "40"}
    assert {l["modo"] for l in e2} == {"localizar", "materializar"}
    for l in e2:  # E1 e E2 sempre com o mesmo lote na mesma condição
        outras = [m for m in e2 if (m["modo"], m["chave"]) == (l["modo"], l["chave"])]
        assert {m["lote"] for m in outras} == {l["lote"]}
        assert l["r"] != "" and int(l["laco_vazio_ns"]) >= 0

    e3 = ler_csv(tab / "exp3_total.csv")
    assert len(e3) == 5 * 2 * 2  # ks x estratégias x R
    assert {l["k"] for l in e3} == {"1", "10", "100", "1000", "10000"}
    assert {l["modo"] for l in e3} == {"localizar"}

    resumir.rodar(tmp_path)
    for nome, linhas in (("resumo_exp1.csv", 1), ("resumo_exp2.csv", 8),
                         ("resumo_exp3.csv", 5)):
        assert len(ler_csv(tab / nome)) == linhas
    assert "mediana_e1_sem_laco" in ler_csv(tab / "resumo_exp2.csv")[0]
    assert "mediana_e1_sem_laco" not in ler_csv(tab / "resumo_exp1.csv")[0]


@pytestmark_dados
def test_extra_gera_csv_resumo_e_figura(tmp_path):
    extra_intercalacao.rodar(bloco=0.1, pausa=0, saida_dir=tmp_path, n=1000)
    pasta = tmp_path / "apresentacao"
    linhas = ler_csv(pasta / "intercalacao.csv")
    assert list(linhas[0]) == ["arranjo", "estrategia", "indice_execucao",
                               "instante_ns", "ns"]
    assert {l["arranjo"] for l in linhas} == {"A", "B", "C"}
    a = [l["estrategia"] for l in linhas if l["arranjo"] == "A"]
    assert a == sorted(a)  # A: todas as E1, depois todas as E2
    b = [l["estrategia"] for l in linhas if l["arranjo"] == "B"]
    assert b == sorted(b, reverse=True)
    c = [l["estrategia"] for l in linhas if l["arranjo"] == "C"]
    assert c[:4] == ["E1", "E2", "E2", "E1"]  # alterna quem vai primeiro
    assert len(ler_csv(pasta / "resumo_intercalacao.csv")) == 3
    assert (pasta / "intercalacao.png").stat().st_size > 10_000


def test_ambiente_registra_commit_e_estado_git():
    from src.ambiente import coletar, estado_git
    g = estado_git()
    assert set(g) == {"commit", "alteracoes_nao_commitadas"}
    assert g["commit"] is None or len(g["commit"]) >= 7
    assert set(coletar()["git"]) == set(g)


def test_rodar_tudo_para_com_alteracoes_nao_commitadas():
    from experimentos.rodar_tudo import exigir_arvore_limpa
    with pytest.raises(SystemExit):
        exigir_arvore_limpa({"commit": "abc1234", "alteracoes_nao_commitadas": True})
    with pytest.raises(SystemExit):
        exigir_arvore_limpa({"commit": None, "alteracoes_nao_commitadas": None})
    exigir_arvore_limpa({"commit": "abc1234", "alteracoes_nao_commitadas": False})

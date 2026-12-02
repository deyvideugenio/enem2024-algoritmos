"""Confere que os caminhos de src/config.py apontam para onde os dados estão."""

import pytest

from src import config

ARQUIVOS = [config.ARQ_RESULTADOS, config.ARQ_PARTICIPANTES, config.ARQ_ITENS]


def test_raiz_contem_src():
    assert (config.RAIZ / "src").is_dir()


def test_pastas_de_saida_sob_a_raiz():
    for pasta in (config.PASTA_PROCESSADOS, config.PASTA_TABELAS, config.PASTA_FIGURAS):
        assert config.RAIZ in pasta.parents


def test_formato_dos_csvs():
    assert config.SEP == ";"
    assert config.ENCODING == "latin-1"


@pytest.mark.parametrize("arquivo", ARQUIVOS, ids=lambda a: a.name)
def test_csvs_do_inep_existem(arquivo):
    if not config.PASTA_DADOS_INEP.is_dir():
        pytest.skip("microdados do INEP não estão nesta máquina")
    assert arquivo.is_file()

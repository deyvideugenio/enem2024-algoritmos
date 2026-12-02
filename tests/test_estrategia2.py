"""Testes da E2 e comparação E1 × E2. Os oráculos só existem aqui."""

import random
from pathlib import Path

import pytest

from src import config
from src.estrategia1 import localizar as localizar_e1
from src.estrategia1 import materializar as materializar_e1
from src.estrategia1 import quicksort3
from src.estrategia2 import M, construir_tabela, localizar, materializar

SEMENTE = 2024


def gerar(n: int, maximo: int = 44, semente: int = 1) -> list[tuple[int, int]]:
    rng = random.Random(semente)
    return [(i, rng.randint(0, maximo)) for i in range(n)]


CASOS = {
    "vazia": [],
    "um": [(0, 7)],
    "iguais": [(i, 5) for i in range(1000)],
    "ordenada": sorted(((i, i % 45) for i in range(45)), key=lambda r: r[1]),
    "inversa": sorted(((i, 44 - i % 45) for i in range(500)), key=lambda r: -r[1]),
    "aleatoria": gerar(100_000),
}


@pytest.mark.parametrize("nome", CASOS)
def test_tabela_agrupa_como_o_oraculo(nome):
    entrada = CASOS[nome]
    tabela = construir_tabela(entrada)
    assert len(tabela) == M == 46
    assert sum(len(p) for p in tabela) == len(entrada)
    for chave in range(M):
        esperado = [r for r in entrada if r[1] == chave]
        lista, r = localizar(tabela, chave)
        assert r == len(esperado)
        assert lista == esperado  # E2 preserva a ordem de entrada
        assert materializar(tabela, chave) == [i for i, _ in esperado]


@pytest.mark.parametrize("chave", [-1, 46, 99, -46])
def test_chave_fora_da_faixa_devolve_vazio(chave):
    tabela = construir_tabela(gerar(1000, maximo=45))
    assert localizar(tabela, chave) == ([], 0)
    assert materializar(tabela, chave) == []


def test_chave_45_funciona():
    entrada = [(0, 45), (1, 3), (2, 45)]
    tabela = construir_tabela(entrada)
    lista, r = localizar(tabela, 45)
    assert r == 2 and materializar(tabela, 45) == [0, 2]
    # tabela[-1] é a posição 45: chave -1 não pode vazar para ela.
    assert localizar(tabela, -1) == ([], 0)


def test_posicoes_vazias():
    tabela = construir_tabela([(0, 10), (1, 10)])
    for chave in range(M):
        lista, r = localizar(tabela, chave)
        if chave != 10:
            assert lista == [] and r == 0
    assert localizar(tabela, 10)[1] == 2


def test_localizar_nao_copia():
    tabela = construir_tabela(gerar(100))
    lista, _ = localizar(tabela, 3)
    assert lista is tabela[3]


def test_estrategia2_sem_proibidos():
    """E2 é lista de listas: nada de mapas, contadores, ordenação ou bibliotecas."""
    fonte = Path(__file__).resolve().parents[1] / "src" / "estrategia2.py"
    texto = fonte.read_text(encoding="utf-8").lower()
    for proibido in ("dict", "counter", "defaultdict", "sorted(", ".sort(",
                     "numpy", "pandas"):
        assert proibido not in texto, f"'{proibido}' apareceu em estrategia2.py"


def amostras() -> list[Path]:
    return sorted(config.PASTA_PROCESSADOS.glob("amostra_n*.csv"))


def ler_amostra(caminho: Path) -> list[tuple[int, int]]:
    linhas = caminho.read_text(encoding="utf-8").splitlines()[1:]
    return [(int(i), int(c)) for i, c in (l.split(config.SEP) for l in linhas)]


def test_e1_igual_e2_nas_amostras():
    arquivos = amostras()
    if not arquivos:
        pytest.skip("amostras de dados/processados/ não existem nesta máquina")
    for arquivo in arquivos:
        registros = ler_amostra(arquivo)
        tabela = construir_tabela(registros)
        ordenados = list(registros)
        quicksort3(ordenados, SEMENTE)
        for chave in range(M):
            ini, fim = localizar_e1(ordenados, chave)
            ids_e1 = materializar_e1(ordenados, chave)
            ids_e2 = materializar(tabela, chave)
            assert fim - ini == localizar(tabela, chave)[1], (arquivo.name, chave)
            assert len(ids_e1) == len(ids_e2), (arquivo.name, chave)
            assert set(ids_e1) == set(ids_e2), (arquivo.name, chave)

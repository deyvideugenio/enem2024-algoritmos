"""Testes da E1 com dados sintéticos. O oráculo (sorted, filtro) só existe aqui."""

import math
import random
import sys
from pathlib import Path

import pytest

from src.estrategia1 import (localizar, lower_bound, lower_bound_contado,
                             materializar, quicksort3, quicksort3_contado,
                             upper_bound, upper_bound_contado)

SEMENTE = 2024


def gerar(n: int, maximo: int = 44, semente: int = 1) -> list[tuple[int, int]]:
    rng = random.Random(semente)
    return [(i, rng.randint(0, maximo)) for i in range(n)]


CASOS = {
    "vazia": [],
    "um": [(0, 7)],
    "iguais": [(i, 5) for i in range(1000)],
    "ordenada": [(i, i % 45) for i in range(45)],
    "inversa": [(i, 44 - i % 45) for i in range(500)],
    "aleatoria": gerar(100_000),
}
CASOS["ordenada"].sort(key=lambda r: r[1])
CASOS["inversa"].sort(key=lambda r: -r[1])


@pytest.mark.parametrize("nome", CASOS)
def test_quicksort_ordena_e_e_permutacao(nome):
    entrada = CASOS[nome]
    a = list(entrada)
    quicksort3(a, SEMENTE)
    chaves = [r[1] for r in a]
    assert chaves == sorted(r[1] for r in entrada)
    assert sorted(a) == sorted(entrada)


@pytest.mark.parametrize("nome", CASOS)
def test_contado_igual_ao_normal(nome):
    normal, contado = list(CASOS[nome]), list(CASOS[nome])
    quicksort3(normal, SEMENTE)
    comparacoes = quicksort3_contado(contado, SEMENTE)
    assert normal == contado
    assert comparacoes >= 0


def test_buscas_contadas_iguais_as_normais():
    a = list(CASOS["aleatoria"])
    quicksort3(a, SEMENTE)
    for chave in (-1, 0, 20, 44, 99):
        assert lower_bound_contado(a, chave)[0] == lower_bound(a, chave)
        assert upper_bound_contado(a, chave)[0] == upper_bound(a, chave)
    assert lower_bound_contado(a, 20)[1] <= len(a).bit_length()


@pytest.mark.parametrize("nome", CASOS)
def test_materializar_igual_ao_oraculo(nome):
    entrada = CASOS[nome]
    a = list(entrada)
    quicksort3(a, SEMENTE)
    for chave in (0, 5, 44):
        esperado = {i for i, c in entrada if c == chave}
        obtido = materializar(a, chave)
        assert set(obtido) == esperado
        assert len(obtido) == len(esperado)


def test_chave_ausente_e_extremos():
    a = gerar(1000, maximo=30)
    quicksort3(a, SEMENTE)
    ini, fim = localizar(a, 44)
    assert ini == fim == len(a)
    assert localizar(a, -1) == (0, 0)
    menor, maior = a[0][1], a[-1][1]
    assert localizar(a, menor)[0] == 0
    assert localizar(a, maior)[1] == len(a)
    assert materializar(a, 44) == []


def test_localizar_nao_copia_e_da_intervalo_correto():
    a = gerar(5000)
    quicksort3(a, SEMENTE)
    ini, fim = localizar(a, 11)
    assert all(a[k][1] == 11 for k in range(ini, fim))
    assert fim - ini == sum(1 for r in a if r[1] == 11)


def profundidade_maxima(registros: list[tuple[int, int]]) -> int:
    """Maior número de chamadas de _ordenar empilhadas durante quicksort3."""
    atual = maximo = 0

    def perfil(frame, evento, _arg):
        nonlocal atual, maximo
        if frame.f_code.co_name != "_ordenar":
            return
        if evento == "call":
            atual += 1
            maximo = max(maximo, atual)
        elif evento == "return":
            atual -= 1

    sys.setprofile(perfil)
    try:
        quicksort3(registros, SEMENTE)
    finally:
        sys.setprofile(None)
    return maximo


def test_profundidade_de_recursao_logaritmica():
    n = 100_000
    a = gerar(n)
    profundidade = profundidade_maxima(a)
    assert 1 <= profundidade <= 2 * math.log2(n)
    assert [r[1] for r in a] == sorted(r[1] for r in a)


def test_chaves_iguais_nao_estouram_recursao():
    a = [(i, 3) for i in range(200_000)]
    quicksort3(a, SEMENTE)
    assert all(r[1] == 3 for r in a)


def test_estrategia1_sem_proibidos():
    """E1 é Python puro: nada de sorted(, .sort(, bisect, numpy ou pandas."""
    fonte = (Path(__file__).resolve().parents[1] / "src" / "estrategia1.py")
    texto = fonte.read_text(encoding="utf-8").lower()
    for proibido in ("sorted(", ".sort(", "bisect", "numpy", "pandas"):
        assert proibido not in texto, f"'{proibido}' apareceu em estrategia1.py"

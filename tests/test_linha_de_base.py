"""A linha de base de Hoare precisa ordenar de verdade, senão a contagem não vale."""

import random

import pytest

from src.linha_de_base import quicksort_hoare_contado


@pytest.mark.parametrize("n", [0, 1, 2, 3, 10, 1000, 20_000])
@pytest.mark.parametrize("maximo", [0, 1, 44])
def test_hoare_ordena(n, maximo):
    rng = random.Random(n + maximo)
    entrada = [(i, rng.randint(0, maximo)) for i in range(n)]
    a = list(entrada)
    comparacoes = quicksort_hoare_contado(a, 7)
    assert [r[1] for r in a] == sorted(r[1] for r in entrada)
    assert sorted(a) == sorted(entrada)
    assert comparacoes >= 0

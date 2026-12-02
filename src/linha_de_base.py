"""Linha de base só para contagem: Quicksort de 2 vias (Hoare).

Não faz parte da E1 e nunca é cronometrado. Serve para mostrar, na Fase 4,
quanto o particionamento de 3 vias economiza com chaves muito repetidas.
Hoare para nos elementos iguais ao pivô; o pivô é aleatório (random.Random).
"""

from __future__ import annotations

import random

Registro = tuple[int, int]


def quicksort_hoare_contado(registros: list[Registro], semente: int) -> int:
    """Ordena no lugar pela chave c e devolve o número de comparações de chave."""
    return _hoare(registros, 0, len(registros) - 1, random.Random(semente))


def _hoare(a: list[Registro], ini: int, fim: int, rng: random.Random) -> int:
    comparacoes = 0
    while ini < fim:
        # Pivô aleatório levado para a posição ini (exigência do esquema de Hoare).
        k = rng.randint(ini, fim)
        a[ini], a[k] = a[k], a[ini]
        pivo = a[ini][1]
        i, j = ini - 1, fim + 1
        while True:
            i += 1
            comparacoes += 1
            while a[i][1] < pivo:
                i += 1
                comparacoes += 1
            j -= 1
            comparacoes += 1
            while a[j][1] > pivo:
                j -= 1
                comparacoes += 1
            if i >= j:
                break
            a[i], a[j] = a[j], a[i]
        # Partições [ini, j] e [j+1, fim]; recursa na menor, itera na maior.
        if j - ini < fim - j - 1:
            comparacoes += _hoare(a, ini, j, rng)
            ini = j + 1
        else:
            comparacoes += _hoare(a, j + 1, fim, rng)
            fim = j
    return comparacoes

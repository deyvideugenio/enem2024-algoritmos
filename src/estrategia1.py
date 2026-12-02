"""Estratégia 1 (E1): Quicksort de 3 vias + Busca Binária.

Código medido: Python puro, sem ordenação nem busca prontas e sem bibliotecas
(um teste confere isso lendo este arquivo).
Os registros são tuplas (id, c) e a chave é c (índice 1).

As versões *_contado repetem o algoritmo com contadores e ficam separadas para
que a contagem não entre no cronômetro das versões normais.
"""

from __future__ import annotations

import random

Registro = tuple[int, int]


def quicksort3(registros: list[Registro], semente: int) -> None:
    """Ordena no lugar pela chave c, com partição de 3 vias (Dijkstra).

    Recursa só na menor partição e itera sobre a maior: a profundidade fica em
    O(log n), então o limite de recursão do Python nunca é alcançado.
    """
    _ordenar(registros, 0, len(registros) - 1, random.Random(semente))


def _ordenar(a: list[Registro], ini: int, fim: int, rng: random.Random) -> None:
    while ini < fim:
        pivo = a[rng.randint(ini, fim)][1]
        # Invariante: a[ini:lt] < pivo, a[lt:i] == pivo, a[gt+1:fim+1] > pivo.
        lt, i, gt = ini, ini, fim
        while i <= gt:
            c = a[i][1]
            if c < pivo:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif c > pivo:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1
            else:
                i += 1
        # Os iguais ao pivô já estão no lugar; restam [ini, lt-1] e [gt+1, fim].
        if lt - ini < fim - gt:
            _ordenar(a, ini, lt - 1, rng)
            ini = gt + 1
        else:
            _ordenar(a, gt + 1, fim, rng)
            fim = lt - 1


def lower_bound(registros: list[Registro], chave: int) -> int:
    """Primeiro índice cuja chave é >= chave (len se não houver)."""
    ini, fim = 0, len(registros)
    while ini < fim:
        meio = (ini + fim) // 2
        if registros[meio][1] < chave:
            ini = meio + 1
        else:
            fim = meio
    return ini


def upper_bound(registros: list[Registro], chave: int) -> int:
    """Primeiro índice cuja chave é > chave (len se não houver)."""
    ini, fim = 0, len(registros)
    while ini < fim:
        meio = (ini + fim) // 2
        if registros[meio][1] <= chave:
            ini = meio + 1
        else:
            fim = meio
    return ini


def localizar(registros_ordenados: list[Registro], chave: int) -> tuple[int, int]:
    """Intervalo [ini, fim) dos registros com a chave, sem copiar registros."""
    return (lower_bound(registros_ordenados, chave),
            upper_bound(registros_ordenados, chave))


def materializar(registros_ordenados: list[Registro], chave: int) -> list[int]:
    """Lista dos id dos registros com a chave."""
    ini, fim = localizar(registros_ordenados, chave)
    return [registros_ordenados[k][0] for k in range(ini, fim)]


# ---------------------------------------------------------------------------
# Versões instrumentadas (fora do cronômetro)
# ---------------------------------------------------------------------------

def quicksort3_contado(registros: list[Registro], semente: int) -> int:
    """Igual a quicksort3, mas devolve o número de comparações de chave.

    Cada elemento examinado custa 1 comparação (c < pivô) e, se não for menor,
    mais 1 (c > pivô). Com a mesma semente a ordem final é a da versão normal.
    """
    return _ordenar_contado(registros, 0, len(registros) - 1,
                            random.Random(semente))


def _ordenar_contado(a: list[Registro], ini: int, fim: int,
                     rng: random.Random) -> int:
    comparacoes = 0
    while ini < fim:
        pivo = a[rng.randint(ini, fim)][1]
        lt, i, gt = ini, ini, fim
        while i <= gt:
            c = a[i][1]
            comparacoes += 1
            if c < pivo:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            else:
                comparacoes += 1
                if c > pivo:
                    a[i], a[gt] = a[gt], a[i]
                    gt -= 1
                else:
                    i += 1
        if lt - ini < fim - gt:
            comparacoes += _ordenar_contado(a, ini, lt - 1, rng)
            ini = gt + 1
        else:
            comparacoes += _ordenar_contado(a, gt + 1, fim, rng)
            fim = lt - 1
    return comparacoes


def lower_bound_contado(registros: list[Registro], chave: int) -> tuple[int, int]:
    """Devolve (índice, passos da busca binária)."""
    ini, fim, passos = 0, len(registros), 0
    while ini < fim:
        passos += 1
        meio = (ini + fim) // 2
        if registros[meio][1] < chave:
            ini = meio + 1
        else:
            fim = meio
    return ini, passos


def upper_bound_contado(registros: list[Registro], chave: int) -> tuple[int, int]:
    """Devolve (índice, passos da busca binária)."""
    ini, fim, passos = 0, len(registros), 0
    while ini < fim:
        passos += 1
        meio = (ini + fim) // 2
        if registros[meio][1] <= chave:
            ini = meio + 1
        else:
            fim = meio
    return ini, passos

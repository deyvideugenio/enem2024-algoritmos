"""Estratégia 2 (E2): Tabela de Endereçamento Direto com M = 46 posições.

A chave c (acertos em CN) vai de 0 a 45, então ela mesma é o índice da tabela.
Código medido: Python puro, só lista de listas, sem mapas prontos, contadores,
ordenação nem bibliotecas (um teste confere isso lendo este arquivo).
Não há versão contada: são n inserções e 1 acesso por consulta.
"""

from __future__ import annotations

Registro = tuple[int, int]

M = 46  # chaves 0..45


def construir_tabela(registros: list[Registro]) -> list[list[Registro]]:
    """Insere cada registro (id, c) na posição c: n inserções O(1)."""
    tabela: list[list[Registro]] = [[] for _ in range(M)]
    for r in registros:
        tabela[r[1]].append(r)
    return tabela


def localizar(tabela: list[list[Registro]], chave: int) -> tuple[list[Registro], int]:
    """Lista da posição (sem copiar) e r = len. Fora de 0..M-1, devolve ([], 0).

    A checagem é necessária: tabela[-1] devolveria a posição 45 sem dar erro.
    """
    if chave < 0 or chave >= M:
        return [], 0
    lista = tabela[chave]
    return lista, len(lista)


def materializar(tabela: list[list[Registro]], chave: int) -> list[int]:
    """Lista dos id dos registros com a chave (mesma expressão da E1)."""
    lista, _ = localizar(tabela, chave)
    return [r[0] for r in lista]

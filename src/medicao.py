"""Protocolo de medição de tempo (Fase 7).

Fora do código medido: aqui pode usar sorted, statistics etc. O que entra no
cronômetro é só a chamada de `executar`.

Cuidados do protocolo:
- `preparar` (ex.: copiar a amostra) roda fora do cronômetro;
- coleta de lixo desligada durante a medição e religada em `finally`;
- aquecimentos descartados;
- `lote` > 1 só para operações idempotentes (consultas), nunca para ordenar.
"""

from __future__ import annotations

import csv
import gc
import statistics
import time
from pathlib import Path
from typing import Any, Callable, NamedTuple

from src import estrategia1 as e1
from src import estrategia2 as e2

Relogio = Callable[[], int]

COLUNAS_CSV = ["experimento", "estrategia", "n", "k", "modo", "chave",
               "repeticao", "ordem", "lote", "ns", "laco_vazio_ns", "r"]


class ErroValidacao(RuntimeError):
    """E1 e E2 discordam, ou o vetor da E1 não ficou ordenado."""


def medir_uma(preparar: Callable[[], Any], executar: Callable[[Any], Any],
              lote: int = 1, relogio: Relogio = time.perf_counter_ns) -> int:
    """Uma medição: tempo de `lote` execuções, dividido por `lote` (ns)."""
    estado = preparar()
    gc.collect()
    ligado = gc.isenabled()
    gc.disable()
    try:
        t0 = relogio()
        for _ in range(lote):
            resultado = executar(estado)
        t1 = relogio()
    finally:
        if ligado:
            gc.enable()
    del resultado  # a liberação do resultado fica fora do cronômetro
    return (t1 - t0) // lote


def medir(preparar: Callable[[], Any], executar: Callable[[Any], Any],
          repeticoes: int = 30, aquecimentos: int = 3, lote: int = 1,
          relogio: Relogio = time.perf_counter_ns) -> list[int]:
    """Tempos em ns (já divididos por `lote`), sem os aquecimentos."""
    tempos = []
    for i in range(aquecimentos + repeticoes):
        t = medir_uma(preparar, executar, lote, relogio)
        if i >= aquecimentos:
            tempos.append(t)
    return tempos


def calibrar_lote(executar: Callable[[Any], Any], estado: Any,
                  alvo_ns: int = 1_000_000, lote_maximo: int = 1 << 26,
                  relogio: Relogio = time.perf_counter_ns) -> int:
    """Dobra o lote até uma execução do lote inteiro levar >= alvo_ns."""
    lote = 1
    while lote < lote_maximo:
        gc.collect()
        ligado = gc.isenabled()
        gc.disable()
        try:
            t0 = relogio()
            for _ in range(lote):
                executar(estado)
            t1 = relogio()
        finally:
            if ligado:
                gc.enable()
        if t1 - t0 >= alvo_ns:
            return lote
        lote *= 2
    return lote


def _nada(_estado: Any) -> None:
    return None


def custo_laco_vazio(lote: int, relogio: Relogio = time.perf_counter_ns) -> int:
    """Mediana (ns por chamada) do mesmo laço chamando uma função vazia.

    Só é registrado; nunca subtraído dos tempos medidos.
    """
    tempos = medir(lambda: None, _nada, lote=lote, relogio=relogio)
    return int(statistics.median(tempos))


def resumo(tempos: list[int]) -> dict:
    """Mediana, quartis (método inclusivo), IQR, mínimo, máximo e R."""
    if len(tempos) == 1:
        q1 = q3 = float(tempos[0])
    else:
        q1, _, q3 = statistics.quantiles(tempos, n=4, method="inclusive")
    return {"mediana": statistics.median(tempos), "q1": q1, "q3": q3,
            "iqr": q3 - q1, "minimo": min(tempos), "maximo": max(tempos),
            "R": len(tempos)}


class ResultadoPar(NamedTuple):
    tempos_e1: list[int]
    tempos_e2: list[int]
    ordem_e1: list[int]  # 1 = E1 rodou primeiro; 2 = rodou depois
    ordem_e2: list[int]


def medir_par(prep_e1: Callable[[], Any], exec_e1: Callable[[Any], Any],
              prep_e2: Callable[[], Any], exec_e2: Callable[[Any], Any],
              repeticoes: int = 30, aquecimentos: int = 3,
              lote_e1: int = 1, lote_e2: int = 1,
              relogio: Relogio = time.perf_counter_ns) -> ResultadoPar:
    """Intercala E1 e E2 a cada repetição, alternando quem vai primeiro.

    Sequência de execuções: E1, E2, E2, E1, E1, E2, ... (os aquecimentos
    também alternam e são descartados).
    """
    t1s: list[int] = []
    t2s: list[int] = []
    o1: list[int] = []
    o2: list[int] = []
    for i in range(aquecimentos + repeticoes):
        e1_primeiro = i % 2 == 0
        if e1_primeiro:
            a = medir_uma(prep_e1, exec_e1, lote_e1, relogio)
            b = medir_uma(prep_e2, exec_e2, lote_e2, relogio)
        else:
            b = medir_uma(prep_e2, exec_e2, lote_e2, relogio)
            a = medir_uma(prep_e1, exec_e1, lote_e1, relogio)
        if i >= aquecimentos:
            t1s.append(a)
            t2s.append(b)
            o1.append(1 if e1_primeiro else 2)
            o2.append(2 if e1_primeiro else 1)
    return ResultadoPar(t1s, t2s, o1, o2)


def validar_e1_e2(registros: list[tuple[int, int]], chaves=range(e2.M),
                  semente: int = 2024, ordenar=e1.quicksort3,
                  construir=e2.construir_tabela,
                  materializar_e2=e2.materializar) -> None:
    """Levanta ErroValidacao se E1 e E2 discordarem. Fora do cronômetro."""
    ordenado = list(registros)
    ordenar(ordenado, semente)
    if any(ordenado[i][1] > ordenado[i + 1][1] for i in range(len(ordenado) - 1)):
        raise ErroValidacao("vetor da E1 não está ordenado pela chave")
    if sorted(ordenado) != sorted(registros):
        raise ErroValidacao("vetor da E1 não é permutação da entrada")
    tabela = construir(registros)
    for chave in chaves:
        ids1 = e1.materializar(ordenado, chave)
        ids2 = materializar_e2(tabela, chave)
        ini, fim = e1.localizar(ordenado, chave)
        if fim - ini != len(ids1) or len(ids1) != len(ids2):
            raise ErroValidacao(f"r diferente na chave {chave}: "
                                f"E1={len(ids1)} E2={len(ids2)}")
        if set(ids1) != set(ids2):
            raise ErroValidacao(f"conjuntos de ids diferentes na chave {chave}")


def gravar_tempos(caminho: Path, linhas: list[dict]) -> None:
    """CSV longo com os tempos brutos (separador ';', UTF-8)."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS_CSV, delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)

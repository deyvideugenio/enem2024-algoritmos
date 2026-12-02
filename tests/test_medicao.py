"""Testes do protocolo de medição com relógio e funções falsas."""

import gc
import random

import pytest

from src import estrategia2 as e2
from src.medicao import (COLUNAS_CSV, ErroValidacao, calibrar_lote,
                         custo_laco_vazio, gravar_tempos, medir, medir_par,
                         resumo, validar_e1_e2)


class RelogioFalso:
    """Só anda quando alguém chama avancar(); ler o relógio não custa nada."""

    def __init__(self):
        self.agora = 0

    def __call__(self) -> int:
        return self.agora

    def avancar(self, ns: int) -> None:
        self.agora += ns


def test_preparar_roda_a_cada_repeticao_e_fica_fora_do_tempo():
    rel = RelogioFalso()
    chamadas = []

    def preparar():
        chamadas.append(1)
        rel.avancar(10_000)  # custo da preparação: não pode aparecer no tempo
        return "estado"

    def executar(estado):
        assert estado == "estado"
        rel.avancar(100)

    tempos = medir(preparar, executar, repeticoes=5, aquecimentos=3, relogio=rel)
    assert len(chamadas) == 3 + 5
    assert tempos == [100] * 5


def test_numero_de_tempos_e_R_e_aquecimentos_sao_descartados():
    rel = RelogioFalso()
    n_exec = []

    def executar(_):
        n_exec.append(1)
        rel.avancar(len(n_exec))  # cresce a cada execução

    tempos = medir(lambda: None, executar, repeticoes=4, aquecimentos=3, relogio=rel)
    assert len(tempos) == 4
    assert tempos == [4, 5, 6, 7]  # as execuções 1..3 (aquecimento) sumiram


def test_lote_divide_o_tempo():
    rel = RelogioFalso()
    tempos = medir(lambda: None, lambda _: rel.avancar(50), repeticoes=3,
                   aquecimentos=1, lote=8, relogio=rel)
    assert tempos == [50, 50, 50]


def test_gc_desligado_durante_e_ligado_depois():
    gc.enable()
    estados = []
    medir(lambda: None, lambda _: estados.append(gc.isenabled()), repeticoes=2,
          aquecimentos=1)
    assert estados == [False] * 3
    assert gc.isenabled()


def test_gc_volta_ligado_mesmo_com_excecao():
    gc.enable()

    def falha(_):
        raise ValueError("boom")

    with pytest.raises(ValueError):
        medir(lambda: None, falha, repeticoes=2, aquecimentos=1)
    assert gc.isenabled()


def test_resumo_valores_conhecidos():
    r = resumo([1, 2, 3, 4, 5, 6, 7, 8, 9])
    assert r == {"mediana": 5, "q1": 3, "q3": 7, "iqr": 4, "minimo": 1,
                 "maximo": 9, "R": 9}
    assert resumo([10])["iqr"] == 0


def test_calibrar_lote_dobra_ate_o_alvo():
    rel = RelogioFalso()
    lote = calibrar_lote(lambda _: rel.avancar(100), None, alvo_ns=1000, relogio=rel)
    assert lote == 16  # 8 x 100 = 800 < 1000 <= 16 x 100


def test_custo_laco_vazio_nao_mede_tempo_real():
    rel = RelogioFalso()
    # a função vazia não avança o relógio falso: custo medido é 0
    assert custo_laco_vazio(100, relogio=rel) == 0


def test_medir_par_alterna_a_ordem():
    rel = RelogioFalso()
    log = []

    def exec_a(_):
        log.append("E1")
        rel.avancar(10)

    def exec_b(_):
        log.append("E2")
        rel.avancar(20)

    r = medir_par(lambda: None, exec_a, lambda: None, exec_b, repeticoes=4,
                  aquecimentos=2, relogio=rel)
    assert log == ["E1", "E2", "E2", "E1", "E1", "E2", "E2", "E1", "E1", "E2",
                   "E2", "E1"]
    assert r.ordem_e1 == [1, 2, 1, 2]  # aquecimentos (2) já descartados
    assert r.ordem_e2 == [2, 1, 2, 1]
    assert r.tempos_e1 == [10] * 4 and r.tempos_e2 == [20] * 4


def dados(n=2000, semente=3):
    rng = random.Random(semente)
    return [(i, rng.randint(0, 44)) for i in range(n)]


def test_validacao_passa_com_e1_e_e2_corretas():
    validar_e1_e2(dados())


def test_validacao_falha_com_e2_errada():
    def construir_errada(registros):
        # descarta um registro: a E2 passa a ter r menor numa chave
        return e2.construir_tabela(registros[1:])

    with pytest.raises(ErroValidacao):
        validar_e1_e2(dados(), construir=construir_errada)


def test_validacao_falha_com_materializar_errado():
    with pytest.raises(ErroValidacao):
        validar_e1_e2(dados(), materializar_e2=lambda t, c: [])


def test_validacao_falha_se_vetor_nao_ordenou():
    with pytest.raises(ErroValidacao):
        validar_e1_e2(dados(), ordenar=lambda a, s: None)


def test_gravar_tempos_csv_longo(tmp_path):
    caminho = tmp_path / "t.csv"
    gravar_tempos(caminho, [{"experimento": "exp1", "estrategia": "E1", "n": 1000,
                             "k": "", "modo": "construcao", "chave": "",
                             "repeticao": 1, "ordem": 1, "lote": 1, "ns": 123,
                             "laco_vazio_ns": 40}])
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    assert linhas[0] == ";".join(COLUNAS_CSV)
    assert linhas[0].endswith(";ns;laco_vazio_ns;r")
    assert linhas[1] == "exp1;E1;1000;;construcao;;1;1;1;123;40;"

"""Testes do pré-processamento com um CSV sintético pequeno (latin-1)."""

from src.preprocessar import amostrar, distribuicao, ler_base

GAB = "ABCDE" * 9  # 45 letras


def resp(acertos: int) -> str:
    """Resposta com exatamente `acertos` acertos sobre o gabarito GAB."""
    return GAB[:acertos] + "." * (45 - acertos)


def escrever(caminho, linhas):
    cab = ("SG_UF_ESC;TP_DEPENDENCIA_ADM_ESC;TP_PRESENCA_CN;CO_PROVA_CN;"
           "TX_RESPOSTAS_CN;TX_GABARITO_CN;NOME")
    corpo = [f"{uf};{dep};{pres};{cad};{r};{GAB};São Luís"
             for uf, dep, pres, cad, r in linhas]
    caminho.write_text("\n".join([cab] + corpo) + "\n", encoding="latin-1")


def test_filtro_calculo_e_ids(tmp_path):
    arq = tmp_path / "r.csv"
    escrever(arq, [
        ("MG", "2", "1", "1419", resp(10)),   # entra: id 0
        ("SP", "2", "1", "1419", resp(20)),   # outra UF
        ("MG", "2", "0", "1419", resp(30)),   # ausente em CN
        ("MG", "4", "1", "1373", resp(5)),    # caderno de reaplicação
        ("", "2", "1", "1420", resp(7)),      # sem UF
        ("MG", "4", "1", "1420", resp(0)),    # entra: id 1
        ("MG", "1", "1", "1422", resp(44)),   # entra: id 2
    ])
    base = ler_base(arq, tamanho_bloco=2)  # blocos pequenos: ids seguem contínuos
    assert base == [(0, 10, "1419", "2"), (1, 0, "1420", "4"),
                    (2, 44, "1422", "1")]
    assert distribuicao(base) == {"0": 1, "10": 1, "44": 1}


def test_amostra_reprodutivel_e_sem_repeticao():
    a = amostrar(5000, 1000, 2024)
    assert a == amostrar(5000, 1000, 2024)
    assert a != amostrar(5000, 1000, 2025)
    assert len(set(a)) == 1000
    assert all(0 <= i < 5000 for i in a)


def test_amostra_n_max_e_permutacao():
    a = amostrar(300, 300, 2030)
    assert sorted(a) == list(range(300))

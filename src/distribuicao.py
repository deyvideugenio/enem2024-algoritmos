"""Entropia da distribuição de acertos (chave c) lida de verificacao_dados.json.

Uso: python -m src.distribuicao
Grava resultados/tabelas/distribuicao_acertos.json.
"""

from __future__ import annotations

import json
import math

from src.config import PASTA_TABELAS

ENTRADA = PASTA_TABELAS / "verificacao_dados.json"
SAIDA = PASTA_TABELAS / "distribuicao_acertos.json"


def entropia(contagens: dict[int, int]) -> float:
    """H = -soma(p_c * log2(p_c)), em bits, ignorando contagens nulas."""
    n = sum(contagens.values())
    return -sum(v / n * math.log2(v / n) for v in contagens.values() if v)


def main() -> None:
    bruto = json.loads(ENTRADA.read_text(encoding="utf-8"))
    contagens = {int(k): v for k, v in
                 bruto["resultados"]["distribuicao_acertos"].items()}
    n = sum(contagens.values())
    h = entropia(contagens)
    moda = max(contagens, key=contagens.get)
    saida = {
        "n": n,
        "chaves_distintas": len(contagens),
        "minimo": min(contagens),
        "maximo": max(contagens),
        "moda": moda,
        "entropia_bits": h,
        "entropia_maxima_bits": math.log2(len(contagens)),
        "log2_n": math.log2(n),
        "contagens": {str(k): contagens[k] for k in sorted(contagens)},
    }
    SAIDA.write_text(json.dumps(saida, ensure_ascii=False, indent=2), "utf-8")
    print(json.dumps({k: v for k, v in saida.items() if k != "contagens"},
                     indent=2))


if __name__ == "__main__":
    main()

"""Registra o ambiente experimental (tabela de ambiente do artigo).

Uso: python -m src.ambiente
Grava resultados/tabelas/ambiente.json. Só biblioteca padrão, exceto as
versões dos pacotes, lidas de importlib.metadata.
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
from datetime import datetime
from importlib import metadata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "resultados" / "tabelas" / "ambiente.json"
PACOTES = ("pandas", "numpy", "matplotlib", "pytest")


def modelo_processador() -> str | None:
    """Nome comercial da CPU; None se não der para obter sem pacote extra."""
    if sys.platform == "win32":
        try:
            import winreg

            chave = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            )
            return winreg.QueryValueEx(chave, "ProcessorNameString")[0].strip()
        except OSError:
            return None
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            for linha in f:
                if linha.startswith("model name"):
                    return linha.split(":", 1)[1].strip()
    except OSError:
        pass
    return None


def memoria_ram_bytes() -> int | None:
    """RAM física total em bytes; None se não for possível obter."""
    try:
        if sys.platform == "win32":
            import ctypes

            class Status(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            s = Status()
            s.dwLength = ctypes.sizeof(Status)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
            return int(s.ullTotalPhys)
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (OSError, ValueError, AttributeError):
        return None


def estado_git() -> dict:
    """Hash curto do commit atual e se há alterações não commitadas.

    Valores None se o git não estiver disponível ou a pasta não for repositório.
    """
    def git(*args: str) -> str | None:
        try:
            r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True,
                               text=True, check=True)
            return r.stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return None

    commit = git("rev-parse", "--short", "HEAD")
    status = git("status", "--porcelain")
    return {"commit": commit,
            "alteracoes_nao_commitadas": None if status is None else status != ""}


def coletar() -> dict:
    ram = memoria_ram_bytes()
    return {
        "sistema_operacional": platform.system(),
        "versao_so": platform.version(),
        "release_so": platform.release(),
        "arquitetura": platform.machine(),
        "processador": platform.processor(),
        "modelo_processador": modelo_processador(),
        "nucleos_logicos": os.cpu_count(),
        "ram_total_bytes": ram,
        "ram_total_gib": round(ram / 2**30, 2) if ram else None,
        "python": platform.python_version(),
        "implementacao": platform.python_implementation(),
        "pacotes": {p: metadata.version(p) for p in PACOTES},
        "git": estado_git(),
        "coletado_em": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def gravar(caminho: Path = SAIDA) -> dict:
    """Coleta o ambiente agora (com data e hora) e grava o JSON."""
    dados = coletar()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), "utf-8")
    return dados


def main() -> None:
    print(json.dumps(gravar(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

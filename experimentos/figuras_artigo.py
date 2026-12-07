"""Fase 9: Figuras 3 a 6 do artigo, a partir dos resumos da Fase 8.

Uso: python -m experimentos.figuras_artigo
Lê resultados/tabelas/ e grava os PNG (300 dpi) em resultados/figuras/.
"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import numpy as np
import pandas as pd

from src.config import PASTA_FIGURAS, PASTA_TABELAS

R = str(PASTA_TABELAS) + "/"
OUT = str(PASTA_FIGURAS) + "/"
E1C, E2C = "#0072B2", "#E69F00"
TXT, GRID = "#222222", "#DDDDDD"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#555555",
                     "axes.labelcolor": TXT, "xtick.color": "#444444", "ytick.color": "#444444",
                     "axes.spines.top": False, "axes.spines.right": False})
NOMES = {"E1": "E1: Quicksort 3 vias + Busca Binária", "E2": "E2: Endereçamento Direto"}


def br(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def grade(ax):
    ax.grid(True, color=GRID, lw=0.5)
    ax.set_axisbelow(True)


def fmt_n(ax):
    ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: br(v)))
    ax.xaxis.set_minor_formatter(mt.NullFormatter())


# ---------- Figura 3: distribuição de c ----------
dist = json.load(open(R + "distribuicao_acertos.json"))
cont = {int(k): v for k, v in dist["contagens"].items()}
xs = list(range(0, 45))
ys = [cont.get(c, 0) for c in xs]
tot = sum(cont.values())
H = -sum(v / tot * np.log2(v / tot) for v in cont.values() if v)
ndist = sum(1 for v in cont.values() if v)
fig, ax = plt.subplots(figsize=(6.3, 2.7))
cores = ["#3A3A3A" if c in (10, 20, 30, 40) else "#BBBBBB" for c in xs]
ax.bar(xs, ys, width=0.82, color=cores, edgecolor="white", linewidth=0.6)
for c in (10, 20, 30, 40):
    ax.annotate(br(cont[c]), (c, cont[c]), xytext=(0, 3), textcoords="offset points",
                ha="center", fontsize=7.5, color=TXT)
ax.set_xlabel("Total de acertos em Ciências da Natureza (c)")
ax.set_ylabel("Participantes")
ax.set_xticks(range(0, 45, 5))
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: br(v)))
grade(ax); ax.grid(axis="x", visible=False)
ax.text(0.99, 0.95, f"n = {br(dist['n'])}  ·  {ndist} valores  ·  H = {br(H, 3)} bits\n"
        "em destaque: chaves consultadas no Experimento 2",
        transform=ax.transAxes, ha="right", va="top", fontsize=7.5, color="#444444")
fig.tight_layout(); fig.savefig(OUT + "fig3_distribuicao.png", dpi=300); plt.close(fig)

# ---------- Figura 4: preparação ----------
r1 = pd.read_csv(R + "resumo_exp1.csv", sep=";")
fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.9))
for e, cor, mk in (("e1", E1C, "o"), ("e2", E2C, "s")):
    med = r1[f"mediana_{e}"] / 1e6
    lo = med - r1[f"q1_{e}"] / 1e6
    hi = r1[f"q3_{e}"] / 1e6 - med
    a.errorbar(r1.n, med, yerr=[lo, hi], color=cor, marker=mk, ms=4.5, lw=1.6, capsize=2,
               label=NOMES[e.upper()])
    b.plot(r1.n, r1[f"mediana_{e}"] / r1.n, color=cor, marker=mk, ms=4.5, lw=1.6)
a.set_xscale("log"); a.set_yscale("log")
a.set_xlabel("n (registros)"); a.set_ylabel("Tempo de preparação (ms)")
a.set_title("(a) tempo total, escalas log", fontsize=9, loc="left", color=TXT)
b.set_xscale("log"); b.set_ylim(0, 520)
b.set_xlabel("n (registros)"); b.set_ylabel("Tempo por registro (ns)")
b.set_title("(b) tempo dividido por n", fontsize=9, loc="left", color=TXT)
for ax in (a, b):
    fmt_n(ax); ax.set_xticks([1e3, 1e4, 1e5]); grade(ax)
a.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: br(v, 1) if v < 1 else br(v)))
b.text(1.15e5, r1.mediana_e1.iloc[-1] / r1.n.iloc[-1] + 18, "E1", color=TXT, fontsize=8)
b.text(1.15e5, r1.mediana_e2.iloc[-1] / r1.n.iloc[-1] + 18, "E2", color=TXT, fontsize=8)
fig.legend(*a.get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False, fontsize=8)
fig.tight_layout(rect=(0, 0.08, 1, 1)); fig.savefig(OUT + "fig4_preparacao.png", dpi=300); plt.close(fig)

# ---------- Figura 5: consultas ----------
r2 = pd.read_csv(R + "resumo_exp2.csv", sep=";")
L = r2[r2.modo == "localizar"].groupby("n")
fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.9))
for e, cor, mk in (("e1", E1C, "o"), ("e2", E2C, "s")):
    med = L[f"mediana_{e}"].median() / 1e3
    mn = L[f"mediana_{e}"].min() / 1e3
    mx = L[f"mediana_{e}"].max() / 1e3
    a.fill_between(med.index, mn, mx, color=cor, alpha=0.18, lw=0)
    a.plot(med.index, med, color=cor, marker=mk, ms=4.5, lw=1.6, label=NOMES[e.upper()])
a.set_xscale("log"); a.set_ylim(0, 2.7)
a.set_xlabel("n (registros)"); a.set_ylabel("Tempo por consulta (µs)")
a.set_title("(a) localizar: mediana das 4 chaves\n(faixa = menor e maior chave)", fontsize=8.5, loc="left", color=TXT)
fmt_n(a); a.set_xticks([1e3, 1e4, 1e5]); grade(a)
a.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: br(v, 1)))
M = r2[(r2.modo == "materializar") & (r2.r > 0)]
for e, cor, mk in (("e1", E1C, "o"), ("e2", E2C, "s")):
    b.scatter(M.r, M[f"mediana_{e}"] / 1e3, color=cor, marker=mk, s=16, edgecolor="white", lw=0.5, zorder=3)
rr = np.logspace(0, 4.1, 50)
b.set_xscale("log"); b.set_yscale("log")
b.set_xlabel("r (registros devolvidos)"); b.set_ylabel("Tempo por consulta (µs)")
b.set_title("(b) materializar: todas as combinações\nde n e chave com r > 0", fontsize=8.5, loc="left", color=TXT)
b.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: br(v)))
b.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: br(v, 1) if v < 1 else br(v)))
grade(b)
fig.legend(*a.get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False, fontsize=8)
fig.tight_layout(rect=(0, 0.08, 1, 1)); fig.savefig(OUT + "fig5_consultas.png", dpi=300); plt.close(fig)

# ---------- Figura 6: custo total ----------
r3 = pd.read_csv(R + "resumo_exp3.csv", sep=";")
fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.9))
g = r3[r3.n == 102004].sort_values("k")
for e, cor, mk in (("e1", E1C, "o"), ("e2", E2C, "s")):
    a.plot(g.k, g[f"mediana_{e}"] / 1e6, color=cor, marker=mk, ms=4.5, lw=1.6, label=NOMES[e.upper()])
a.set_xscale("log"); a.set_ylim(0, 62)
a.set_xlabel("k (consultas)"); a.set_ylabel("Tempo total (ms)")
a.set_title("(a) custo total com n = 102.004", fontsize=9, loc="left", color=TXT)
sel = [(1000, "#9ECAE1", "n = 1.000"), (10000, "#4292C6", "n = 10.000"), (102004, "#08306B", "n = 102.004")]
for n, cor, rot in sel:
    h = r3[r3.n == n].sort_values("k")
    b.plot(h.k, h.razao_t1_t2, color=cor, marker="o", ms=4, lw=1.6)
    b.text(1.4e4, h.razao_t1_t2.iloc[-1], rot, fontsize=7.5, color=TXT, va="center")
b.set_xscale("log"); b.set_xlim(0.7, 1.5e5); b.set_ylim(0, 21)
b.axhline(1, color="#777777", lw=0.9, ls="--")
b.text(0.8, 1.6, "empate (T₁/T₂ = 1)", fontsize=7, color="#555555")
b.set_xlabel("k (consultas)"); b.set_ylabel("T₁ / T₂ (medianas)")
b.set_title("(b) razão entre E1 e E2", fontsize=9, loc="left", color=TXT)
for ax in (a, b):
    ax.set_xticks([1, 10, 100, 1000, 10000])
    ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: br(v)))
    ax.xaxis.set_minor_formatter(mt.NullFormatter())
    grade(ax)
b.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: br(v)))
fig.legend(*a.get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False, fontsize=8)
fig.tight_layout(rect=(0, 0.08, 1, 1)); fig.savefig(OUT + "fig6_total.png", dpi=300); plt.close(fig)
print("ok")

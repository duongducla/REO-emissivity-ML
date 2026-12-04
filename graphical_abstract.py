# -*- coding: utf-8 -*-
"""Graphical abstract for Computational Materials Science (13 cm x 5 cm; >= 1328 px wide)."""
import json, sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sci_plot import set_style
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
set_style("elsevier")
plt.rcParams.update({"font.size": 6.5, "axes.labelsize": 6.5, "xtick.labelsize": 6, "ytick.labelsize": 6, "axes.linewidth": 0.7})
CV = json.load(open("results/cv_metrics_v2.json"))
d = pd.read_csv("results/dataset_with_delta_v2.csv")
W, H = 13 / 2.54, 6.2 / 2.54
fig = plt.figure(figsize=(W, H))
BLUE, RED = "#0000FF", "#FF0000"
xs = [0.0, 0.345, 0.69]; wd = 0.31
heads = ["Provenance-tracked dataset", "Validation decides the verdict", "What transfers"]
subs = ["29 studies, 265 values, 92 samples;\nthe source study explains 58% of variance",
        "R$^2$ is high only when the same\nstudy is in training and test sets",
        "Minimum at intermediate doping (vs. undoped\nreference, Δε = 0); in-study model R$^2$ = 0.76"]
for x, t, u in zip(xs, heads, subs):
    fig.text(x + wd / 2 + 0.02, 0.975, t, ha="center", va="top", fontsize=7, fontweight="bold")
    fig.text(x + wd / 2 + 0.02, 0.885, u, ha="center", va="top", fontsize=6.2)
for x in (0.325, 0.67):
    fig.patches.append(FancyArrowPatch((x - 0.012, 0.42), (x + 0.012, 0.42), transform=fig.transFigure, arrowstyle="-|>", mutation_scale=7, color="0.35", lw=0.9))
AX = dict(bottom=0.17, height=0.52)
a = fig.add_axes([xs[0] + 0.085, AX["bottom"], wd - 0.095, AX["height"]])
ce = d[(d.Composition == "CeO2") & (d.BandLo == 3) & (d["T"] <= 30) & (d.Instrument == "IR-2")].sort_values("Eps")
a.vlines(range(len(ce)), 0.33, ce.Eps, color="0.6", lw=0.6)
a.scatter(range(len(ce)), ce.Eps, s=14, marker="o", facecolor=RED, edgecolor="k", lw=0.4, zorder=3)
a.set_xticks(range(len(ce))); a.set_xticklabels([str(i + 1) for i in range(len(ce))], fontsize=5.6)
a.set_xlabel("Study (undoped CeO$_2$, IR-2)", fontsize=6); a.set_xlim(-0.6, len(ce) - 0.4)
a.set_ylim(0.33, 0.55); a.set_ylabel("ε (3–5 µm, RT)", fontsize=6); a.minorticks_off(); a.tick_params(axis="x", length=0)
b = fig.add_axes([xs[1] + 0.085, AX["bottom"], wd - 0.095, AX["height"]])
labs = ["Random\n10-fold", "Held-out\nstudy"]
rA = [CV["abs_random10"]["RF"]["R2"], CV["abs_LOPO"]["RF"]["R2"]]; rD = [CV["delta_random10"]["Ridge"]["R2"], CV["delta_LOPO"]["Ridge"]["R2"]]
xx = np.arange(2); w = 0.36
b.bar(xx - w / 2, rA, w, color="white", edgecolor="k", hatch="////", lw=0.6, label="Absolute ε")
b.bar(xx + w / 2, rD, w, color=BLUE, edgecolor="k", lw=0.6, label="Δε")
for x_, v in list(zip(xx - w / 2, rA)) + list(zip(xx + w / 2, rD)):
    b.text(x_, v + (0.04 if v >= 0 else -0.04), f"{v:.2f}".replace("-", "−"), ha="center", va="bottom" if v >= 0 else "top", fontsize=5.4)
b.axhline(0, color="0.3", lw=0.6); b.set_xticks(xx); b.set_xticklabels(labs, fontsize=5.8); b.minorticks_off(); b.tick_params(axis="x", length=0)
b.set_ylim(-0.55, 1.0); b.set_ylabel("R$^2$ (out-of-fold)", fontsize=6); b.set_xlim(-0.6, 1.6)
b.legend(loc="lower left", fontsize=5.2, handlelength=1.1, borderpad=0.3, labelspacing=0.25)
c = fig.add_axes([xs[2] + 0.085, AX["bottom"], wd - 0.095, AX["height"]])
for p, T, col, mk, lab in (("P01", 600, "#000000", "s", "CeO$_2$:Y"), ("P04", 600, RED, "o", "CeO$_2$:Y,Ca"), ("P20", 600, "#008080", "^", "CeO$_2$:Sm,Ca")):
    s_ = d[(d.PID == p) & (d.BandLo == 3) & (d["T"] == T)].assign(aq=lambda z: z.q.abs())
    s_ = s_.assign(dE=np.where(s_.Sample == s_.Ref, 0.0, s_.dEps)).dropna(subset=["dE"]).sort_values("aq")
    c.plot(s_.aq, s_.dE, marker=mk, color=col, mfc=col, ms=2.8, lw=0.8, label=lab)
c.axvspan(0.20, 0.25, color="0.85", lw=0); c.axhline(0, color="0.4", lw=0.5)
c.set_xlabel("|q| per cation", fontsize=6); c.set_ylabel("Δε (3–5 µm, 600 °C)", fontsize=6); c.set_xlim(-0.02, 0.42); c.set_ylim(-0.28, 0.03)
c.legend(loc="lower left", fontsize=4.8, handlelength=1.0, borderpad=0.25, labelspacing=0.15, markerscale=0.8)
for ax_ in (a, b, c):
    ax_.tick_params(labelsize=6)
os.makedirs("figs_out_v2", exist_ok=True)
for ext in ("tiff", "pdf", "png"):
    fig.savefig(f"figs_out_v2/Graphical_abstract.{ext}", dpi=600, **({"pil_kwargs": {"compression": "tiff_lzw"}} if ext == "tiff" else {}))
print("ok")

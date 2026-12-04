# -*- coding: utf-8 -*-
"""Figures for manuscript v2 (group style, Elsevier widths). Run after analysis_v2.py."""
import sys, json, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sci_plot.py (group figure style) shipped alongside
from sci_plot import set_style, new_figure, label_panels, save_all, MARKERS
import matplotlib.pyplot as plt

set_style("elsevier")
COLORS = ["#000000", "#FF0000", "#0000FF", "#008080", "#FF00FF", "#808000", "#000080", "#8000FF", "#800000", "#FF8000"]
OUT = "figs_out_v2"; os.makedirs(OUT, exist_ok=True)
ALL = pd.read_csv("results/dataset_with_delta_v2.csv")
df = ALL[ALL.Aim == "low"]
R = json.load(open("results/analysis_v2.json")); M = R["ML"]
FAM = ["fluorite", "perovskite", "wurtzite", "langasite", "pyrochlore", "rutile", "disilicate"]
FAMLAB = {f: f.capitalize() for f in FAM}
FCOL = dict(zip(FAM, COLORS)); FMK = dict(zip(FAM, MARKERS))
MODEL = {"Ridge": "ridge", "RF": "random forest", "HGB": "gradient boosting"}
LAB = {"P01": "Bu 2018", "P03": "Hu 2021", "P04": "Zhao 2018", "P06": "Guo 2024", "P20": "Hao 2025", "P08": "Guo 2025", "P09": "Wang 2026"}


def tag(ax, text, x=0.96, y=0.96, ha="right", va="top", fs=7, bold=True):
    ax.text(x, y, text, transform=ax.transAxes, ha=ha, va=va, fontsize=fs, fontweight="bold" if bold else "normal")


def move_label(ax, x, y, ha="left", va="top"):
    t = ax.texts[-1]; t.set_position((x, y)); t.set_ha(ha); t.set_va(va)


# ---------------- Fig. 1 dataset overview
fig, ax = new_figure("elsevier", "double", 1, 2, aspect=0.40)
a = ax[0]
forms = ["powder", "bulk", "composite", "coating-APS"]
cnt = ALL.groupby(["Family", "Form"]).size().unstack(fill_value=0).reindex(FAM).reindex(columns=forms, fill_value=0)
left = np.zeros(len(FAM)); hatches = ["", "////", "....", "xxxx"]
for f, h, c in zip(forms, hatches, ["#FFFFFF", "#BBBBBB", "#FFFFFF", "#666666"]):
    a.barh(range(len(FAM)), cnt[f].values, left=left, color=c, edgecolor="k", hatch=h, lw=0.6, label=f.replace("coating-APS", "APS coating"))
    left += cnt[f].values
npap = ALL.groupby("Family").PID.nunique().reindex(FAM)
for i, (n, p) in enumerate(zip(left, npap)):
    a.text(n + 2, i, f"{int(p)} stud" + ("ies" if p > 1 else "y"), va="center", fontsize=7)
a.set_yticks(range(len(FAM))); a.set_yticklabels([FAMLAB[f] for f in FAM]); a.invert_yaxis()
a.set_xlabel("Number of data rows"); a.set_xlim(0, 195); a.minorticks_off(); a.tick_params(axis="y", length=0)
a.legend(loc="lower right", fontsize=7)
b = ax[1]
mod = ALL.dropna(subset=["T", "BandLo"])
for f in FAM:
    s = mod[(mod.Family == f) & (mod.Aim == "low")]
    if len(s):
        b.scatter(s["T"], s.Eps, s=12, marker=FMK[f], facecolor=FCOL[f], edgecolor="k", lw=0.3, label=FAMLAB[f], alpha=0.85)
s = mod[mod.Aim == "high"]
b.scatter(s["T"], s.Eps, s=12, marker="o", facecolor="white", edgecolor="0.45", lw=0.6, label="High-ε aim (contrast)")
b.set_xlabel("Measurement temperature (°C)"); b.set_ylabel("Emissivity"); b.set_ylim(0, 1.0); b.set_xlim(-30, 1250)
b.legend(loc="lower right", fontsize=6.2, ncol=2, handletextpad=0.2, columnspacing=0.6)
label_panels(ax, loc="upper left")
move_label(ax[0], 0.96, 0.96, ha="right"); move_label(ax[1], 0.96, 0.96, ha="right")
save_all(fig, f"{OUT}/Fig1_dataset_overview", formats=("png", "tiff", "pdf")); plt.close(fig)

# ---------------- Fig. 2 nominally identical materials and processing
fig, axs = new_figure("elsevier", "double", 2, 2, aspect=0.72)
ax = axs.ravel()
a = ax[0]
for i, p in enumerate(["P01", "P03", "P04", "P06", "P20"]):
    s = df[(df.PID == p) & (df.Composition == "CeO2") & (df.BandLo == 3)].sort_values("T")
    a.plot(s["T"], s.Eps, marker=MARKERS[i], color=COLORS[i], mfc=COLORS[i], ms=4, lw=0.9,
           label=LAB[p] + (" (bulk)" if p in ("P06", "P20") else " (powder)"))
a.set_xlabel("Temperature (°C)"); a.set_ylabel("Emissivity (3–5 µm)"); a.set_ylim(0.0, 0.62); a.set_xlim(-30, 850)
a.legend(loc="lower left", fontsize=6.2, ncol=2, columnspacing=0.8)
tag(a, "Undoped CeO$_2$, IR-2")
b = ax[1]
for p, mk in (("P08", "s"), ("P09", "o")):
    for lo, ls, fill in ((3, "-", True), (8, "--", False)):
        s = df[(df.PID == p) & (df.BandLo == lo) & (df["T"] == 25) & (df.q < 0)].copy()
        s["x"] = -2 * s.q; s = s.sort_values("x")
        c = COLORS[1] if p == "P08" else COLORS[2]
        b.plot(s.x, s.Eps, ls=ls, marker=mk, color=c, mfc=c if fill else "white", ms=4, lw=0.9,
               label=f"{LAB[p]}, {'3–5' if lo == 3 else '8–14'} µm")
b.axvline(0.5, color="0.5", lw=0.6, ls=":")
b.set_xlabel("x in La$_{1-x}$Ba$_x$CoO$_3$"); b.set_ylabel("Emissivity (RT)"); b.set_ylim(0.2, 0.95); b.set_xlim(0.25, 0.75)
b.legend(loc="upper center", fontsize=6, ncol=2, columnspacing=0.8)
c = ax[2]
bars = [("YSZ", "P15", "YSZ", "Bulk\n(P15)"), ("YSZ", "P16", "YSZ", "Bulk\n(P16)*"), ("YSZ", "P25", "YSZ-95kW", "APS\n95 kW"),
        ("YSZ", "P25", "YSZ-55kW", "APS\n55 kW"), ("YSZ", "P30", "8YSZ-APS", "APS*"), ("YSZ", "P30", "8YSZ-APS-PST", "APS,\nPST*"),
        ("CeO2", "P22", "CeO2", "As\nrec."), ("CeO2", "P22", "CeO2-1000", "1000\n°C"), ("CeO2", "P22", "CeO2-1300", "1300\n°C"),
        ("CeO2", "P22", "CeO2-1600", "1600\n°C"), ("CeO2", "P31", "CeO2", "As\nrec.*"), ("CeO2", "P31", "CeO2-H", "Ann.*")]
xs, ys, labs, cols = [], [], [], []
x = 0
for k, (grp, p, smp, lab) in enumerate(bars):
    if k and grp != bars[k - 1][0]:
        x += 0.8
    if k and p != bars[k - 1][1] and grp == bars[k - 1][0]:
        x += 0.3
    v = df[(df.PID == p) & (df.Sample == smp) & (df.BandLo == 3)]
    v = v[(v["T"] <= 30) | v["T"].isna()].Eps.iloc[0]
    xs.append(x); ys.append(v); labs.append(lab); cols.append("#BBBBBB" if grp == "YSZ" else "#FFFFFF"); x += 1
c.bar(xs, ys, width=0.8, color=cols, edgecolor="k", lw=0.6, hatch=None)
for xx, yy in zip(xs, ys):
    c.text(xx, yy + 0.012, f"{yy:g}", ha="center", fontsize=5.6)
c.set_xticks(xs); c.set_xticklabels(labs, fontsize=5.4); c.minorticks_off(); c.tick_params(axis="x", length=0)
c.set_ylabel("Emissivity (3–5 µm)"); c.set_ylim(0, 0.72); c.set_xlim(-0.7, xs[-1] + 0.7)
c.text(np.mean(xs[:6]), 0.68, "YSZ", ha="center", fontsize=7, fontweight="bold")
c.text(np.mean(xs[6:]), 0.68, "Undoped CeO$_2$", ha="center", fontsize=7, fontweight="bold")
d = ax[3]
s = df[(df.PID == "P07") & (df["T"] == 500) & (df.Form == "powder")].copy()
s["Ta"] = s.Notes.str.extract(r"(\d+) C").astype(float)
d.bar(s.Ta, s.Eps, width=120, color="#FFFFFF", edgecolor="k", hatch="////", lw=0.6)
for xx, yy in zip(s.Ta, s.Eps):
    d.text(xx, yy + 0.008, f"{yy:.3f}", ha="center", fontsize=6.5)
d.set_xlabel("Annealing temperature (°C)"); d.set_ylabel("Emissivity (3–5 µm, 500 °C)"); d.set_ylim(0, 0.4); d.set_xlim(380, 1420)
tag(d, "Zn$_{0.97}$Ce$_{0.03}$O")
label_panels(ax, loc="upper left")
move_label(ax[1], 0.04, 0.04, va="bottom"); move_label(ax[2], 0.02, 0.97); move_label(ax[0], 0.04, 0.96)
save_all(fig, f"{OUT}/Fig2_interstudy_offsets", formats=("png", "tiff", "pdf")); plt.close(fig)

# ---------------- Fig. 3 reference-normalised response and aim-dependent sign
fig, ax = new_figure("elsevier", "double", 1, 3, aspect=0.36)
a = ax[0]
sel = [("P01", 600, "CeO$_2$:Y (Bu 2018)"), ("P04", 600, "CeO$_2$:Y,Ca (Zhao 2018)"), ("P06", 600, "CeO$_2$:Gd,Na,Eu (Guo 2024)"),
       ("P20", 600, "CeO$_2$:Sm,Ca (Hao 2025)"), ("P03", 600, "CeO$_2$:Cu (Hu 2021)"), ("P10", 300, "LGT:Zn (Liu 2026), 300 °C"),
       ("P05", 600, "ZnO:Ce (Guo 2020), q > 0")]
for i, (p, T, lab) in enumerate(sel):
    s = df[(df.PID == p) & (df.BandLo == 3) & (df["T"] == T)].assign(aq=lambda d_: d_.q.abs()).sort_values("aq")
    y = s.Eps - s[s.Sample == s.Ref].Eps.values[0]
    a.plot(s.aq, y, marker=MARKERS[i], color=COLORS[i], mfc=COLORS[i], ms=3.5, lw=0.9, label=lab)
a.axhline(0, color="0.4", lw=0.6)
a.set_xlabel("|q| (nominal charge imbalance per cation)"); a.set_ylabel("Δε (3–5 µm)"); a.set_xlim(-0.02, 0.45); a.set_ylim(-0.24, 0.22)
a.legend(loc="upper right", fontsize=5.2, ncol=1, handlelength=1.3, labelspacing=0.25)
a.text(0.96, 0.03, "600 °C unless stated", transform=a.transAxes, ha="right", va="bottom", fontsize=6)
b = ax[1]
S = pd.read_csv("results/series_optimum_v2.csv")
order = ["P01", "P03", "P04", "P06", "P20", "P08", "P09", "P10", "P11", "P18", "P05"]
names = {"P01": "CeO$_2$:Y", "P03": "CeO$_2$:Cu", "P04": "CeO$_2$:Y,Ca", "P06": "CeO$_2$:Gd,Na,Eu", "P20": "CeO$_2$:Sm,Ca",
         "P08": "LaCoO$_3$:Ba (a)", "P09": "LaCoO$_3$:Ba (b)", "P10": "LGT:Zn", "P11": "LaBaCo$_2$O$_5$:Ca", "P18": "SnO$_2$:Er",
         "P05": "ZnO:Ce"}
for i, p in enumerate(order):
    s = S[S.PID == p]
    jit = np.linspace(-0.18, 0.18, len(s)) if len(s) > 1 else [0]
    fam = df[df.PID == p].Family.iloc[0]
    b.scatter(s.q_opt, i + np.array(jit), s=13, marker=FMK[fam], facecolor=FCOL[fam], edgecolor="k", lw=0.3, alpha=0.9)
    b.text(0.10, i, f"{int(s.interior.sum())}/{len(s)}", va="center", fontsize=6.2)
b.set_yticks(range(len(order))); b.set_yticklabels([names[p] for p in order], fontsize=6.2); b.invert_yaxis()
b.axvline(0, color="0.4", lw=0.6); b.set_xlim(-0.30, 0.16); b.minorticks_off(); b.tick_params(axis="y", length=0)
b.set_xlabel("q at minimum emissivity")
b.text(0.10, -0.9, "interior\nminima", fontsize=5.8, ha="left", va="bottom")
c = ax[2]
rng = np.random.default_rng(3)
dd = ALL.dropna(subset=["dEps"])
groups = [("low", "Low-ε aim\n(" + str(int((dd.Aim == "low").sum())) + " values,\n" + str(dd[dd.Aim == "low"].PID.nunique()) + " studies)"),
          ("high", "High-ε aim\n(" + str(int((dd.Aim == "high").sum())) + " values,\n" + str(dd[dd.Aim == "high"].PID.nunique()) + " studies)")]
for k, (aim, lab) in enumerate(groups):
    v = dd[dd.Aim == aim].dEps.values
    c.scatter(k + rng.uniform(-0.18, 0.18, len(v)), v, s=7, marker="o", facecolor=COLORS[2] if aim == "low" else "white",
              edgecolor="k", lw=0.3, alpha=0.8)
    c.boxplot([v], positions=[k], widths=0.5, showfliers=False, medianprops=dict(color=COLORS[1], lw=1.0),
              boxprops=dict(lw=0.6), whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
c.axhline(0, color="0.4", lw=0.6)
c.set_xticks([0, 1]); c.set_xticklabels([g[1] for g in groups], fontsize=6); c.minorticks_off(); c.tick_params(axis="x", length=0)
c.set_xlim(-0.6, 1.6); c.set_ylabel("Δε (all bands and temperatures)"); c.set_ylim(-0.7, 0.45)
label_panels(ax, loc="upper left")
move_label(ax[1], 0.04, 0.04, va="bottom"); move_label(ax[2], 0.04, 0.04, va="bottom")
save_all(fig, f"{OUT}/Fig3_reference_normalised", formats=("png", "tiff", "pdf")); plt.close(fig)

# ---------------- Fig. 4 transferability
A = pd.read_csv("results/abs_predictions_v2.csv"); D = pd.read_csv("results/delta_predictions_v2.csv")
bA, bD = M["abs_best"], M["delta_best"]
fig, axs = new_figure("elsevier", "double", 2, 2, aspect=0.74)
ax = axs.ravel()
a = ax[0]
a.scatter(A.Eps, A.pred_abs_LOPO, s=9, marker="o", facecolor="white", edgecolor=COLORS[0], lw=0.5, label="Leave-one-paper-out")
a.scatter(A.Eps, A.pred_abs_LOSO, s=9, marker="s", facecolor=COLORS[1], edgecolor="k", lw=0.2, label="Leave-one-sample-out")
a.plot([0, 1], [0, 1], color="0.4", lw=0.6); a.set_xlim(0, 1); a.set_ylim(0, 1)
a.set_xlabel("Reported emissivity"); a.set_ylabel("Predicted emissivity"); a.legend(loc="lower right", fontsize=6)
tag(a, f"Absolute ε, {MODEL[bA]}", x=0.04, y=0.86, ha="left")
b = ax[1]
b.scatter(D.dEps, D.pred_delta_LOPO, s=9, marker="o", facecolor="white", edgecolor=COLORS[0], lw=0.5, label="Leave-one-paper-out")
b.scatter(D.dEps, D.pred_delta_LOSO, s=9, marker="s", facecolor=COLORS[2], edgecolor="k", lw=0.2, label="Leave-one-sample-out")
b.plot([-0.7, 0.45], [-0.7, 0.45], color="0.4", lw=0.6); b.set_xlim(-0.7, 0.45); b.set_ylim(-0.7, 0.45)
b.set_xlabel("Reported Δε"); b.set_ylabel("Predicted Δε"); b.legend(loc="lower right", fontsize=6)
tag(b, f"Δε, {MODEL[bD]}", x=0.04, y=0.86, ha="left")
c = ax[2]
rng = np.random.default_rng(1)
idx = {(r.PID, r.Sample, r.BandLo, r["T"]): r.pred_abs_LOPO for _, r in A.iterrows()}
e_abs = np.abs(np.array([idx[(r.PID, r.Sample, r.BandLo, r["T"])] for _, r in D.iterrows()]) - D.Eps.values)
e_ref = np.abs(D.Eps_ref.values - D.Eps.values)
e_mean = np.abs(D.Eps_ref.values + np.array([D[D.PID != p].dEps.mean() for p in D.PID]) - D.Eps.values)
e_dlopo = np.abs(D.Eps_ref.values + D.pred_delta_LOPO.values - D.Eps.values)
e_dloso = np.abs(D.Eps_ref.values + D.pred_delta_LOSO.values - D.Eps.values)
labels = ["Absolute\nmodel", "Ref.\nonly", "Ref. +\nmean Δε", "Ref. +\nΔε model", "Ref. +\nΔε model\n(in-study)"]
errs = [e_abs, e_ref, e_mean, e_dlopo, e_dloso]
g = D.PID.values; ug = np.unique(g); cis, maes = [], []
for e in errs:
    bs = []
    for _ in range(2000):
        s = rng.choice(ug, len(ug), replace=True); ii = np.concatenate([np.where(g == k)[0] for k in s]); bs.append(e[ii].mean())
    cis.append(np.percentile(bs, [2.5, 97.5])); maes.append(e.mean())
cis = np.array(cis)
c.bar(range(5), maes, color=["#FFFFFF", "#BBBBBB", "#BBBBBB", "#666666", COLORS[2]], edgecolor="k", lw=0.6,
      yerr=[np.array(maes) - cis[:, 0], cis[:, 1] - np.array(maes)], capsize=2, error_kw=dict(lw=0.6))
for i, m in enumerate(maes):
    c.text(i, cis[i, 1] + 0.006, f"{m:.3f}", ha="center", fontsize=6.3)
c.set_xticks(range(5)); c.set_xticklabels(labels, fontsize=6); c.minorticks_off(); c.tick_params(axis="x", length=0)
c.set_ylabel("MAE of emissivity"); c.set_ylim(0, 0.24)
d = ax[3]
CV = json.load(open("results/cv_metrics_v2.json"))
sch = [("random10", "Random\n10-fold"), ("LOSO", "Leave-one-\nsample-out"), ("LOGO", "Leave-one-\ngroup-out"), ("LOPO", "Leave-one-\npaper-out"), ("temporal", "Temporal\n(→2025–26)")]
w = 0.36; xs = np.arange(len(sch))
rA = [CV[f"abs_{k}"][bA]["R2"] for k, _ in sch]; rD = [CV[f"delta_{k}"][bD]["R2"] for k, _ in sch]
mA = [CV[f"abs_{k}"]["Mean"]["R2"] for k, _ in sch]; mD = [CV[f"delta_{k}"]["Mean"]["R2"] for k, _ in sch]
d.bar(xs - w / 2, rA, width=w, color="white", edgecolor="k", hatch="////", lw=0.6, label=f"Absolute ε ({MODEL[bA]})")
d.bar(xs + w / 2, rD, width=w, color=COLORS[2], edgecolor="k", lw=0.6, label=f"Δε ({MODEL[bD]})")
d.scatter(xs - w / 2, mA, marker="D", s=14, facecolor="white", edgecolor="k", lw=0.6, zorder=3, label="Training mean")
d.scatter(xs + w / 2, mD, marker="D", s=14, facecolor="white", edgecolor="k", lw=0.6, zorder=3)
for xx, v in list(zip(xs - w / 2, rA)) + list(zip(xs + w / 2, rD)):
    d.text(xx, v + (0.03 if v >= 0 else -0.03), f"{v:.2f}".replace("-", "\u2212"), ha="center", va="bottom" if v >= 0 else "top", fontsize=5.4)
d.axhline(0, color="0.3", lw=0.6)
d.set_xticks(xs); d.set_xticklabels([l for _, l in sch], fontsize=5.8); d.minorticks_off(); d.tick_params(axis="x", length=0)
d.set_ylabel("R$^2$ (out-of-fold)"); d.set_ylim(-1.05, 1.05); d.legend(loc="lower left", fontsize=5.8, ncol=1)
label_panels(ax, loc="upper left")
move_label(ax[2], 0.96, 0.96, ha="right"); move_label(ax[3], 0.02, 0.97)
save_all(fig, f"{OUT}/Fig4_transferability", formats=("png", "tiff", "pdf")); plt.close(fig)
json.dump(dict(labels=[l.replace("\n", " ") for l in labels], MAE=[float(m) for m in maes], CI=cis.tolist(), n=int(len(D)),
               n_papers=int(D.PID.nunique())), open("results/fig4c_values_v2.json", "w"), indent=1)

# ---------------- Fig. 5 importance and partial dependence
fig, ax = new_figure("elsevier", "double", 1, 2, aspect=0.40)
a = ax[0]
impD = M["perm_imp_delta"]; impA = M["perm_imp_abs"]
keys = sorted(set(impD) | set(impA), key=lambda k: -impD.get(k, [0])[0])
nice = {"Form": "Sample form", "Instrument": "Instrument", "x_dop": "Dopant fraction", "Eps_ref": "ε$_{ref}$", "Family": "Host family",
        "q": "q", "abs_q": "|q|", "TM": "TM present", "T": "Temperature", "nRE": "No. of RE", "BandHi": "Band (upper)", "BandLo": "Band (lower)"}
y = np.arange(len(keys))
a.barh(y - 0.2, [impD.get(k, [0, 0])[0] for k in keys], height=0.38, xerr=[impD.get(k, [0, 0])[1] for k in keys], color=COLORS[2],
       edgecolor="k", lw=0.4, error_kw=dict(lw=0.5), label="Δε model")
a.barh(y + 0.2, [impA.get(k, [0, 0])[0] for k in keys], height=0.38, xerr=[impA.get(k, [0, 0])[1] for k in keys], color="white",
       edgecolor="k", hatch="////", lw=0.4, error_kw=dict(lw=0.5), label="Absolute model")
a.set_yticks(y); a.set_yticklabels([nice[k] for k in keys], fontsize=6.5); a.invert_yaxis(); a.minorticks_off(); a.tick_params(axis="y", length=0)
a.set_xlabel("Permutation importance (ΔMAE)"); a.legend(loc="lower right", fontsize=6.5)
b = ax[1]
for i, T in enumerate(["25", "400", "600"]):
    v = np.array(R["pdp_delta_q_fluorite"][T]); v = v[(-v[:, 0] >= 0.049) & (-v[:, 0] <= 0.401)]
    b.plot(-v[:, 0], v[:, 1], color=COLORS[i], marker=MARKERS[i], ms=3, lw=0.9, label=f"{T} °C")
b.axvspan(0.20, 0.25, color="0.85", lw=0)
b.set_xlabel("|q| (acceptor-type)"); b.set_ylabel("Partial dependence of Δε"); b.set_xlim(0.03, 0.42)
b.legend(loc="lower right", fontsize=6.5)
b.text(0.45, 0.96, "TM-free fluorite context, 3–5 µm", transform=b.transAxes, fontsize=6.5, ha="center", va="top")
label_panels(ax, loc="upper left")
move_label(ax[0], 0.96, 0.96, ha="right"); move_label(ax[1], 0.04, 0.04, va="bottom")
save_all(fig, f"{OUT}/Fig5_importance_pdp", formats=("png", "tiff", "pdf")); plt.close(fig)
print("done")

# -*- coding: utf-8 -*-
"""Collect the numbers shown in the SI tables (v2) into ms/si_data_v2.json."""
import json, re
import numpy as np, pandas as pd
R = json.load(open("results/analysis_v2.json")); M = R["ML"]
d = pd.read_csv("results/dataset_with_delta_v2.csv")
S = pd.read_csv("results/series_optimum_all_v2.csv")
def fm(c):
    c = str(c).replace("-d", "−δ").replace("+d", "+δ")
    c = re.sub(r"([A-Z][a-z]?)(\d+(?:\.\d+)?)", r"\1_{\2}", c)
    return re.sub(r"_\{([\d.]+)\}[-−+](δ|x/2|x)", lambda m: "_{" + m.group(1) + ("+" if "+" in m.group(0) else "−") + m.group(2) + "}", c)
comp = {(r.PID, r.Sample): r.Composition for _, r in d.iterrows()}
series = []
for _, r in S.sort_values(["aim", "PID", "band", "T"], ascending=[False, True, True, True]).iterrows():
    series.append([r.PID, "low ε" if r.aim == "low" else "high ε", r.band.replace("-", "–"), "n.s." if r["T"] < 0 else f"{r['T']:g}", str(int(r.n)),
                   fm(comp[(r.PID, r.sample_opt)]), f"{r.q_opt:+.3f}".replace("+0.000", "0").replace("-", "−"), "Yes" if r.interior else "No",
                   (f"{100 * r.rel_drop:.1f}" if (r.has_ref and not r.min_at_first) else ("0 (minimum at reference)" if r.min_at_first else "–"))])
pp = sorted(set(M["abs_LOPO_perpaper_MAE"]) | set(M["delta_LOPO_perpaper_MAE"]))
tR = M["delta_time"]["Ridge"]["perpaper"]; tZ = M["delta_time"]["ZeroChange"]["perpaper"]
f3 = lambda v: "–" if v is None else f"{v:.3f}"
perpaper = [[p, f3(M["abs_LOPO_perpaper_MAE"].get(p)), f3(M["delta_LOPO_perpaper_MAE"].get(p)), f3(M["delta_LOSO_perpaper_MAE"].get(p)),
             f3(tR.get(p)), f3(tZ.get(p))] for p in pp]
dec = pd.read_csv("scopus/fulltext_decisions_v2.csv")
decisions = [[r.Stratum, str(r.Year), r.FirstAuthor, r.Journal, r.DOI, r.Decision, (r.PID if isinstance(r.PID, str) and r.PID else r.Reason)]
             for _, r in dec.iterrows()]
out = dict(series=series, perpaper=perpaper, decisions=decisions, ML={k: M[k] for k in
           ["abs_LOPO", "abs_LOSO", "delta_LOPO", "delta_LOSO", "abs_LOGO", "delta_LOGO", "abs_LOPO_noInstr", "pooled_delta_LOPO",
            "pooled_delta_LOPO_by_aim", "contrast", "abs_time", "delta_time", "n_groups_abs", "n_groups_delta",
            "diff_refonly_minus_refdelta_CI", "diff_abs_minus_refonly_CI"]})
CV = json.load(open("results/cv_metrics_v2.json")); NE = json.load(open("results/nested_v2.json")); SU = json.load(open("results/subset_ceo2_v2.json"))
fr = lambda v: "0.00" if abs(v) < 0.005 else f"{v:.2f}".replace("-", "−")
ci_rows = []
for tgt, tl, models_ in (("abs", "Absolute ε", ("Mean", "RF")), ("delta", "Δε", ("Zero", "Mean", "Ridge"))):
    for sch, sl in (("random10", "Random 10-fold"), ("LOSO", "LOSO"), ("LOGO", "Group-out"), ("LOPO", "LOPO"), ("temporal", "Temporal")):
        for m in models_:
            v = CV[f"{tgt}_{sch}"][m]; c = v["CI"]
            name = {"Mean": "Training mean", "Zero": "Zero change", "RF": "Random forest", "Ridge": "Ridge"}[m]
            ci_rows.append([tl, sl, name, f"{v['MAE']:.3f} ({c['MAE'][0]:.3f}–{c['MAE'][1]:.3f})", f"{v['RMSE']:.3f} ({c['RMSE'][0]:.3f}–{c['RMSE'][1]:.3f})",
                            f"{fr(v['R2'])} ({fr(c['R2'][0])} to {fr(c['R2'][1])})"])
def nice(c):
    h = eval(c)
    if "a" in h: return f"α = {h['a']:g}"
    if "f" in h: return f"leaf {h['l']}, features {h['f']:g}"
    return f"depth {h['d']}, rate {h['lr']:g}, leaf {h['l']}"
nested_rows = [[{"abs": "Absolute ε", "delta": "Δε"}[k.split("_")[0]], {"Ridge": "Ridge", "RF": "Random forest", "HGB": "Gradient boosting"}[k.split("_")[1]],
                f"{v['MAE']:.3f}", f"{v['RMSE']:.3f}", fr(v["R2"]), nice(max(set(v["chosen"]), key=v["chosen"].count)) + f" ({v['chosen'].count(max(set(v['chosen']), key=v['chosen'].count))}/{len(v['chosen'])})"] for k, v in NE.items()]
subset_rows = []
for lab, key in (("All doped CeO2 (84 values, 5 studies)", "CeO2_IR2_all"), ("Transition-metal-free (64 values, 4 studies)", "CeO2_IR2_TMfree")):
    for m, nm in (("Zero", "Zero change"), ("Mean", "Training mean"), ("Ridge", "Ridge"), ("RF", "Random forest"), ("HGB", "Gradient boosting")):
        v = SU[key][m]; subset_rows.append([lab if m == "Zero" else "", nm, f"{v['MAE']:.3f}", f"{v['RMSE']:.3f}", fr(v["R2"])])
out.update(ci_rows=ci_rows, nested_rows=nested_rows, subset_rows=subset_rows,
           rank={k: v for k, v in CV.items() if k.startswith("rank_")})
import os; os.makedirs("ms", exist_ok=True)
json.dump(out, open("ms/si_data_v2.json", "w"), indent=1, default=float)
print(len(series), len(perpaper), len(decisions))

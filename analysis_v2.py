# -*- coding: utf-8 -*-
"""Analysis of the full-text dataset (v2, after the Scopus search of 2026-12-01).
Writes results/analysis_v2.json and tables.

Run: python3 data_fulltext.py && python3 analysis_v2.py
"""
import json, warnings
import numpy as np, pandas as pd
from scipy import stats
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import LeaveOneGroupOut, GroupKFold
from sklearn.inspection import permutation_importance
warnings.filterwarnings("ignore")
SEED = 20261201
rng = np.random.default_rng(SEED)

df = pd.read_csv("data/reo_emissivity_fulltext_v2.csv")
R = {}
# stated aim of each study, from its title (low = reduce emissivity / IR stealth; high = increase emissivity; other = mechanism/processing)
AIM = {p: "low" for p in df.PID.unique()}
AIM.update({"P19": "high", "P21": "high"})  # contrast set: studies aiming at high emissivity
df["Aim"] = df.PID.map(AIM)
# research groups for leave-one-group-out: papers sharing >= 2 co-authors (Scopus author lists) or the same laboratory
GROUP = {"P01": "NUAA", "P03": "NUAA", "P04": "NUAA", "P05": "NUAA", "P07": "NUAA", "P20": "NUAA",
         "P06": "BIT-A", "P08": "BIT-A", "P09": "BIT-B", "P13": "BIT-B", "P14": "BIT-B", "P22": "BIT-B",
         "P10": "XTU", "P11": "XTU", "P15": "Yin", "P16": "Yin", "P23": "Yin", "P24": "Yin", "P25": "Yin", "P30": "Yin",
         "P26": "NUAA", "P27": "NUAA"}
df["Group"] = df.PID.map(lambda p: GROUP.get(p, p))

# ---------- 1. dataset summary
R["n_rows"] = int(len(df)); R["n_papers"] = int(df.PID.nunique())
R["n_samples"] = int(df.groupby(["PID", "Sample"]).ngroups)
R["src_counts"] = df.Src.value_counts().to_dict()
R["form_counts"] = df.Form.value_counts().to_dict()
R["family_counts"] = df.Family.value_counts().to_dict()
R["instr_counts"] = df.Instrument.value_counts().to_dict()
R["band_counts"] = df.assign(b=df.BandLo.astype(str) + "-" + df.BandHi.astype(str)).b.value_counts().to_dict()
R["eps_range"] = [float(df.Eps.min()), float(df.Eps.max())]
R["T_range"] = [float(df["T"].min()), float(df["T"].max())]

# ---------- 2. reference matching -> delta-eps
def key(r):
    return (r.PID, r.BandLo if pd.notna(r.BandLo) else -1, r.BandHi if pd.notna(r.BandHi) else -1, r["T"] if pd.notna(r["T"]) else -1)
ref = {}
for _, r in df.iterrows():
    ref[(r.Sample,) + key(r)] = r.Eps
d_eps, e_ref = [], []
for _, r in df.iterrows():
    k = (r.Ref,) + key(r) if pd.notna(r.Ref) else None
    if k and k in ref and r.Sample != r.Ref:
        e_ref.append(ref[k]); d_eps.append(r.Eps - ref[k])
    else:
        e_ref.append(np.nan); d_eps.append(np.nan)
df["Eps_ref"] = e_ref; df["dEps"] = d_eps
ALL = df.copy(); ddALL = ALL.dropna(subset=["dEps"]).copy()
df = df[df.Aim == "low"].copy()          # main analysis: studies aiming at low emissivity
R["main_n_rows"] = int(len(df)); R["main_n_papers"] = int(df.PID.nunique()); R["main_n_samples"] = int(df.groupby(["PID", "Sample"]).ngroups)
R["main_src_counts"] = df.Src.value_counts().to_dict(); R["main_form_counts"] = df.Form.value_counts().to_dict()
R["main_family_counts"] = df.Family.value_counts().to_dict(); R["main_instr_counts"] = df.Instrument.value_counts().to_dict()
R["main_band_counts"] = df.assign(b=df.BandLo.astype(str) + "-" + df.BandHi.astype(str)).b.value_counts().to_dict()
R["main_eps_range"] = [float(df.Eps.min()), float(df.Eps.max())]; R["main_T_range"] = [float(df["T"].min()), float(df["T"].max())]
R["main_n_T_missing"] = int(df["T"].isna().sum()); R["main_years"] = [int(df.Year.min()), int(df.Year.max())]
dd = df.dropna(subset=["dEps"]).copy()
R["n_delta_rows"] = int(len(dd)); R["n_delta_papers"] = int(dd.PID.nunique())
R["delta_frac_negative"] = float((dd.dEps < 0).mean())
R["delta_median_abs"] = float(dd.dEps.abs().median())
R["delta_range"] = [float(dd.dEps.min()), float(dd.dEps.max())]
R["delta_by_aim"] = {a: dict(n=int(len(g)), papers=int(g.PID.nunique()), frac_negative=float((g.dEps < 0).mean()),
                            median=float(g.dEps.median()), range=[float(g.dEps.min()), float(g.dEps.max())]) for a, g in ddALL.groupby("Aim")}
R["delta_by_paper_sign"] = {p: [int(len(g)), float((g.dEps < 0).mean())] for p, g in ddALL.groupby("PID")}

# ---------- 3. inter-study spread of nominally identical materials
spread = {}
def lst(sub):
    return [dict(PID=p, Sample=sm, Form=f, Instrument=i, Eps=float(v), Notes=str(n)) for p, sm, f, i, v, n in
            zip(sub.PID, sub.Sample, sub.Form, sub.Instrument, sub.Eps, sub.Notes)]
ce = df[(df.Composition == "CeO2") & (df.BandLo == 3)]
spread["CeO2_3-5_RT"] = lst(ce[ce["T"] <= 30]); spread["CeO2_3-5_600C"] = lst(ce[ce["T"] == 600])
ysz = df[(df.Composition == "YSZ") & (df.BandLo == 3) & (df["T"] <= 30)]
spread["YSZ_3-5_RT"] = lst(ysz)
for k in ("CeO2_3-5_RT", "CeO2_3-5_600C", "YSZ_3-5_RT"):
    v = [r["Eps"] for r in spread[k]]; spread[k + "_range"] = [min(v), max(v), len(v), len({r["PID"] for r in spread[k]})]
pairs = []
for x in (0.6, 0.5, 0.4):
    for lo in (3, 8):
        a_ = df[(df.PID == "P08") & (df.q.round(3) == round(-x / 2, 3)) & (df.BandLo == lo) & (df["T"] == 25)].Eps
        b_ = df[(df.PID == "P09") & (df.q.round(3) == round(-x / 2, 3)) & (df.BandLo == lo)].Eps
        if len(a_) and len(b_):
            pairs.append(dict(x=x, band=f"{lo}", P08=float(a_.iloc[0]), P09=float(b_.iloc[0]), diff=float(a_.iloc[0] - b_.iloc[0])))
spread["LaBaCoO3_P08_vs_P09_RT"] = pairs
spread["LaBaCoO3_mean_abs_diff"] = float(np.mean([abs(p["diff"]) for p in pairs]))
z1 = df[(df.PID == "P05") & (df.Sample == "CZ-3") & (df["T"] == 25)].Eps.iloc[0]
z2 = df[(df.PID == "P07") & (df.Sample == "CZ-3-1100") & (df["T"] == 25)].Eps.iloc[0]
spread["Zn0.97Ce0.03O_RT_P05_vs_P07anneal1100"] = [float(z1), float(z2)]
ann = df[(df.PID == "P07") & (df["T"] == 500) & (df.Form == "powder")]
spread["Zn0.97Ce0.03O_500C_vs_anneal"] = {str(n): float(v) for n, v in zip(ann.Notes, ann.Eps)}
# processing-only series (no composition change)
p22 = df[(df.PID == "P22")]
spread["CeO2_heat_treatment_P22"] = {f"{sm}|{lo:g}-{hi:g}": float(v) for sm, lo, hi, v in zip(p22.Sample, p22.BandLo, p22.BandHi, p22.Eps)}
p25 = df[df.PID == "P25"]; spread["YSZ_APS_power_P25"] = {sm: float(v) for sm, v in zip(p25.Sample, p25.Eps)}
R["spread"] = spread

# ---------- 4. variance decomposition (eta^2 of paper factor)
def eta2(y, g):
    y = np.asarray(y, float); m = y.mean()
    ss_t = ((y - m) ** 2).sum(); ss_b = sum(len(v) * (v.mean() - m) ** 2 for _, v in pd.Series(y).groupby(np.asarray(g)))
    return float(ss_b / ss_t)
mod = df.dropna(subset=["BandLo", "T"]).copy()
modML = mod.dropna(subset=["x_dop"]).copy()
R["eta2_paper_abs"] = eta2(mod.Eps, mod.PID)
R["eta2_paper_delta"] = eta2(dd.dEps, dd.PID)
R["eta2_form_abs"] = eta2(mod.Eps, mod.Form)
R["eta2_family_abs"] = eta2(mod.Eps, mod.Family)

# ---------- 5. composition series: optimum position along |q| (dopant-level or substitution series)
series = []
for (pid, lo, hi, T), g in ALL[ALL.PID.isin(["P01","P03","P04","P05","P06","P08","P09","P10","P11","P18","P19","P20","P21"])].groupby(
        ["PID", ALL.BandLo.fillna(-1), ALL.BandHi.fillna(-1), ALL["T"].fillna(-1)]):
    g = g.assign(aq=g.q.abs()).sort_values("aq")
    if g.aq.round(4).nunique() < 3:
        continue
    imin = g.Eps.values.argmin()
    series.append(dict(PID=pid, band=f"{lo:g}-{hi:g}", T=T, n=len(g), sample_opt=g.Sample.values[imin], x_opt=float(g.x_dop.values[imin]),
                       q_opt=float(g.q.values[imin]), eps_first=float(g.Eps.values[0]), eps_min=float(g.Eps.values[imin]),
                       has_ref=bool(g.Sample.values[0] == g.Ref.values[0]) if pd.notna(g.Ref.values[0]) else False,
                       interior=bool(0 < imin < len(g) - 1),
                       rel_drop=float((g.Eps.values[0] - g.Eps.values[imin]) / g.Eps.values[0]), aim=AIM[pid],
                       min_at_first=bool(imin == 0)))
S = pd.DataFrame(series)
S.to_csv("results/series_optimum_v2.csv", index=False)
R["n_series"] = int(len(S)); R["series_interior_frac"] = float(S.interior.mean())
R["series_interior_n"] = int(S.interior.sum()); R["series_n_papers"] = int(S.PID.nunique())
R["series_by_paper"] = {p: dict(n=int(len(g)), interior=int(g.interior.sum()), q_opt=sorted(set(np.round(g.q_opt, 4))),
                               opt_samples=sorted(set(g.sample_opt))) for p, g in S.groupby("PID")}
pq = S[S.q_opt < 0].groupby("PID").q_opt.median()
R["series_q_opt_acceptor_per_paper"] = pq.round(4).to_dict()
S_all = S.copy(); S = S[S.aim == "low"].copy()
Sd = S[S.has_ref & ~S.min_at_first]
R["series_reldrop_median"] = float(Sd.rel_drop.median()); R["series_reldrop_n"] = int(len(Sd))
R["series_reldrop_range"] = [float(Sd.rel_drop.min()), float(Sd.rel_drop.max())]
R["series_min_at_ref_n"] = int((S.has_ref & S.min_at_first).sum())
R["series_by_aim"] = {a: dict(n=int(len(g)), papers=int(g.PID.nunique()), min_at_first=int(g.min_at_first.sum()), interior=int(g.interior.sum()),
                              max_at_last_or_interior=int((~g.min_at_first).sum())) for a, g in S_all.groupby("aim")}
S_all.to_csv("results/series_optimum_all_v2.csv", index=False)
# position of the maximum in the contrast (high-emissivity) series
hmax = []
for (pid, lo, hi, T), g in ALL[ALL.Aim == "high"].groupby(["PID", ALL.BandLo.fillna(-1), ALL.BandHi.fillna(-1), ALL["T"].fillna(-1)]):
    g = g.sort_values("x_dop")
    if g.x_dop.nunique() >= 3:
        i = g.Eps.values.argmax(); hmax.append(dict(PID=pid, band=f"{lo:g}-{hi:g}", T=T, interior_max=bool(0 < i < len(g) - 1), x_max=float(g.x_dop.values[i])))
R["contrast_series_max"] = {"n": len(hmax), "interior_max": int(sum(h["interior_max"] for h in hmax)),
                            "by_paper": {p: sorted({h["x_max"] for h in hmax if h["PID"] == p}) for p in {h["PID"] for h in hmax}}}

# ---------- 6. temperature dependence of delta-eps in acceptor-doped fluorites (3-5 um)
fl = dd[(dd.Family == "fluorite") & (dd.BandLo == 3) & (dd.q < 0) & dd["T"].notna()]
# within-sample slope d(dEps)/dT per (PID, Sample); then summarize
sl = []
for (p, s), g in fl.groupby(["PID", "Sample"]):
    if g["T"].nunique() >= 3:
        b = np.polyfit(g["T"], g.dEps, 1)[0] * 100
        sl.append(dict(PID=p, Sample=s, slope_per100C=float(b), TM=int(g.TM.iloc[0]), q=float(g.q.iloc[0])))
SL = pd.DataFrame(sl); SL.to_csv("results/fluorite_dEps_slopes_v2.csv", index=False)
R["fluorite_slope_n"] = int(len(SL))
R["fluorite_slope_frac_negative_noTM"] = float((SL[SL.TM == 0].slope_per100C < 0).mean())
R["fluorite_slope_median_noTM"] = float(SL[SL.TM == 0].slope_per100C.median())
R["fluorite_slope_median_TM"] = float(SL[SL.TM == 1].slope_per100C.median())
R["fluorite_slope_n_noTM"] = int((SL.TM == 0).sum()); R["fluorite_slope_n_TM"] = int((SL.TM == 1).sum())
# Wilcoxon signed-rank on TM-free slopes vs 0
w = stats.wilcoxon(SL[SL.TM == 0].slope_per100C)
R["fluorite_slope_wilcoxon_noTM_p"] = float(w.pvalue)
# within-paper association between |q| and dEps (paper-demeaned Spearman) for TM-free fluorite 3-5 um at T>=400
hi = fl[(fl.TM == 0) & (fl["T"] >= 400)].copy()
hi["dE_c"] = hi.dEps - hi.groupby(["PID", "T"]).dEps.transform("mean")
hi["aq_c"] = hi.q.abs() - hi.groupby(["PID", "T"]).q.transform(lambda s: s.abs().mean())
rho = stats.spearmanr(hi.q.abs(), hi.dEps)
R["fluorite_noTM_hiT_spearman_absq_dEps"] = [float(rho.statistic), float(rho.pvalue), int(len(hi)), int(hi.PID.nunique())]
lo_ = fl[(fl.TM == 0) & (fl["T"] <= 30)]
rho2 = stats.spearmanr(lo_.q.abs(), lo_.dEps)
R["fluorite_noTM_RT_spearman_absq_dEps"] = [float(rho2.statistic), float(rho2.pvalue), int(len(lo_)), int(lo_.PID.nunique())]

# ---------- 7. machine learning
CAT = ["Family", "Form", "Instrument"]
def feats(d, use_ref=False, conditions=True, instrument=True):
    X = pd.DataFrame(index=d.index)
    X["q"] = d.q; X["abs_q"] = d.q.abs(); X["x_dop"] = d.x_dop; X["TM"] = d.TM; X["nRE"] = d.nRE
    if conditions:
        X["BandLo"] = d.BandLo; X["BandHi"] = d.BandHi; X["T"] = d["T"]
    if use_ref:
        X["Eps_ref"] = d.Eps_ref
    cats = ["Family", "Form"] + (["Instrument"] if instrument else [])
    for c in cats:
        for v in sorted(df[c].dropna().unique()):
            X[f"{c}={v}"] = (d[c] == v).astype(int)
    return X

def models():
    return {"Ridge": make_pipeline(StandardScaler(), Ridge(alpha=3.0)),
            "RF": RandomForestRegressor(n_estimators=500, min_samples_leaf=2, random_state=SEED, n_jobs=-1),
            "HGB": HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=300, min_samples_leaf=5, random_state=SEED)}

def cv_eval(X, y, groups, splitter, baseline="mean"):
    out = {}; preds = {}
    for name, m in list(models().items()) + [("Baseline", None)]:
        p = np.full(len(y), np.nan)
        for tr, te in splitter.split(X, y, groups):
            if m is None:
                p[te] = y.iloc[tr].mean() if baseline == "mean" else 0.0
            else:
                m.fit(X.iloc[tr], y.iloc[tr]); p[te] = m.predict(X.iloc[te])
        err = p - y.values
        # per-group MAE so that large papers do not dominate
        gm = pd.Series(np.abs(err)).groupby(np.asarray(groups)).mean()
        out[name] = dict(MAE=float(np.mean(np.abs(err))), RMSE=float(np.sqrt(np.mean(err ** 2))),
                         R2=float(1 - np.sum(err ** 2) / np.sum((y.values - y.values.mean()) ** 2)),
                         MAE_groupavg=float(gm.mean()))
        preds[name] = p
    return out, preds

def bootstrap_ci(y, p, groups, n=2000):
    """Paper-level cluster bootstrap of MAE difference model - baseline handled by caller; here MAE CI."""
    g = np.asarray(groups); ug = np.unique(g); vals = []
    for _ in range(n):
        s = rng.choice(ug, len(ug), replace=True)
        idx = np.concatenate([np.where(g == k)[0] for k in s])
        vals.append(np.mean(np.abs(p[idx] - y[idx])))
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]

ML = {}
# (a) absolute emissivity, leave-one-paper-out
A = modML.copy(); XA = feats(A); yA = A.Eps.reset_index(drop=True); XA = XA.reset_index(drop=True); gA = A.PID.values
ML["abs_LOPO"], pA = cv_eval(XA, yA, gA, LeaveOneGroupOut())
ML["abs_LOPO_MAE_CI"] = {k: bootstrap_ci(yA.values, v, gA) for k, v in pA.items()}
# (a') absolute emissivity, leave-one-sample-out within known papers (interpolation)
gS = (A.PID + "|" + A.Sample).values
ML["abs_LOSO"], pAs = cv_eval(XA, yA, gS, GroupKFold(n_splits=10))
# (b) delta-eps
D = dd.dropna(subset=["BandLo", "T", "x_dop"]).copy().reset_index(drop=True)
XD = feats(D, use_ref=True); yD = D.dEps; gD = D.PID.values
ML["delta_LOPO"], pD = cv_eval(XD, yD, gD, LeaveOneGroupOut(), baseline="mean")
_, pD0 = cv_eval(XD, yD, gD, LeaveOneGroupOut(), baseline="zero")
ML["delta_LOPO"]["ZeroChange"] = {"MAE": float(np.mean(np.abs(yD.values))), "RMSE": float(np.sqrt(np.mean(yD.values ** 2)))}
ML["delta_LOPO_MAE_CI"] = {k: bootstrap_ci(yD.values, v, gD) for k, v in pD.items()}
gDs = (D.PID + "|" + D.Sample).values
ML["delta_LOSO"], pDs = cv_eval(XD, yD, gDs, GroupKFold(n_splits=10))
# predicted absolute eps from delta model = Eps_ref + dEps_hat, compare with absolute model on the same rows
best = min(["Ridge", "RF", "HGB"], key=lambda k: ML["delta_LOPO"][k]["MAE"])
ML["delta_best"] = best
# absolute-model predictions on the same rows (LOPO) for a like-for-like comparison
idx_map = {(r.PID, r.Sample, r.BandLo, r["T"]): i for i, r in A.reset_index(drop=True).iterrows()}
rows = [idx_map[(r.PID, r.Sample, r.BandLo, r["T"])] for _, r in D.iterrows()]
bestA = min(["Ridge", "RF", "HGB"], key=lambda k: ML["abs_LOPO"][k]["MAE"])
ML["abs_best"] = bestA
eA = np.abs(pA[bestA][rows] - D.Eps.values)
eD = np.abs((D.Eps_ref.values + pD[best]) - D.Eps.values)
ML["same_rows_abs_vs_refplusdelta_MAE"] = [float(eA.mean()), float(eD.mean())]
ML["same_rows_paired_wilcoxon_p"] = float(stats.wilcoxon(eA, eD).pvalue)
e0 = np.abs(D.Eps_ref.values - D.Eps.values); eM = np.abs((D.Eps_ref.values + pD["Baseline"]) - D.Eps.values)
ML["same_rows_refonly_refmean_MAE"] = [float(e0.mean()), float(eM.mean())]
ML["p_abs_vs_refonly"] = float(stats.wilcoxon(eA, e0).pvalue)
ML["p_refonly_vs_refdelta"] = float(stats.wilcoxon(e0, eD).pvalue)
ML["p_refmean_vs_refdelta"] = float(stats.wilcoxon(eM, eD).pvalue)
# (c) without instrument features (robustness)
XA2 = feats(A, instrument=False).reset_index(drop=True)
ML["abs_LOPO_noInstr"], _ = cv_eval(XA2, yA, gA, LeaveOneGroupOut())
# per-paper LOPO error of best delta model
ML["delta_LOPO_perpaper_MAE"] = pd.Series(np.abs(pD[best] - yD.values)).groupby(gD).mean().round(3).to_dict()
ML["delta_LOSO_perpaper_MAE"] = pd.Series(np.abs(pDs[best] - yD.values)).groupby(gD).mean().round(3).to_dict()
ML["abs_LOPO_perpaper_MAE"] = pd.Series(np.abs(pA[bestA] - yA.values)).groupby(gA).mean().round(3).to_dict()


# (d) leave-one-research-group-out
gAg = A.Group.values; gDg = D.Group.values
ML["abs_LOGO"], _ = cv_eval(XA, yA, gAg, LeaveOneGroupOut())
ML["delta_LOGO"], _ = cv_eval(XD, yD, gDg, LeaveOneGroupOut())
ML["delta_LOGO"]["ZeroChange"] = {"MAE": float(np.mean(np.abs(yD.values)))}
ML["n_groups_abs"] = int(len(set(gAg))); ML["n_groups_delta"] = int(len(set(gDg)))

# (e) temporal split: train on studies published up to 2024, test on studies published 2025-2026
def time_split(X, y, d, cut=2024, kind="delta"):
    tr = (d.Year <= cut).values; te = ~tr
    out = {"n_train": int(tr.sum()), "n_test": int(te.sum()), "papers_train": int(d.PID[tr].nunique()), "papers_test": sorted(d.PID[te].unique().tolist())}
    preds = {}
    for name, m in list(models().items()):
        m.fit(X[tr], y[tr]); preds[name] = m.predict(X[te])
    preds["Baseline"] = np.full(te.sum(), y[tr].mean())
    if kind == "delta":
        preds["ZeroChange"] = np.zeros(te.sum())
    yt = y[te].values; gt = d.PID[te].values
    for k, p in preds.items():
        err = p - yt
        out[k] = dict(MAE=float(np.mean(np.abs(err))), R2=float(1 - np.sum(err ** 2) / np.sum((yt - yt.mean()) ** 2)),
                      MAE_CI=bootstrap_ci(yt, p, gt), perpaper={p_: float(v) for p_, v in pd.Series(np.abs(err)).groupby(gt).mean().round(3).items()})
    return out
ML["abs_time"] = time_split(XA, yA, A.reset_index(drop=True), kind="abs")
ML["delta_time"] = time_split(XD, yD, D, kind="delta")

# (f) contrast set: Delta-eps of the high-emissivity studies predicted by models trained on all low-emissivity studies
Dc = ddALL[ddALL.Aim == "high"].dropna(subset=["BandLo", "T", "x_dop"]).copy().reset_index(drop=True)
XDc = feats(Dc, use_ref=True)[XD.columns]
ML["contrast"] = {"n": int(len(Dc)), "papers": sorted(Dc.PID.unique().tolist()), "ZeroChange": float(np.mean(np.abs(Dc.dEps))),
                  "Baseline_mean": float(np.mean(np.abs(Dc.dEps - yD.mean()))), "frac_pred_negative": {}}
for name, m in models().items():
    m.fit(XD, yD); p = m.predict(XDc)
    ML["contrast"][name] = float(np.mean(np.abs(p - Dc.dEps.values)))
    ML["contrast"]["frac_pred_negative"][name] = float((p < 0).mean())
Dc["pred_contrast_" + best] = models()[best].fit(XD, yD).predict(XDc)
Dc.to_csv("results/contrast_predictions_v2.csv", index=False)
# (g) sensitivity: pooled LOPO including the contrast set
DP = ddALL.dropna(subset=["BandLo", "T", "x_dop"]).copy().reset_index(drop=True)
XDP = feats(DP, use_ref=True)[XD.columns]
ML["pooled_delta_LOPO"], pP = cv_eval(XDP, DP.dEps, DP.PID.values, LeaveOneGroupOut())
ML["pooled_delta_LOPO"]["ZeroChange"] = {"MAE": float(np.mean(np.abs(DP.dEps)))}
ML["pooled_delta_LOPO_by_aim"] = {a: {k: float(np.mean(np.abs(v[DP.Aim.values == a] - DP.dEps.values[DP.Aim.values == a]))) for k, v in pP.items()}
                                  for a in ("low", "high")}
for a in ("low", "high"):
    ML["pooled_delta_LOPO_by_aim"][a]["ZeroChange"] = float(np.mean(np.abs(DP.dEps.values[DP.Aim.values == a])))
# paper-cluster bootstrap of the paired difference (reference only minus reference + Delta-eps model), same rows
def boot_diff(e1, e2, g, n=2000):
    g = np.asarray(g); ug = np.unique(g); out = []
    for _ in range(n):
        s_ = rng.choice(ug, len(ug), replace=True); ii = np.concatenate([np.where(g == k)[0] for k in s_]); out.append(e1[ii].mean() - e2[ii].mean())
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]
ML["diff_refonly_minus_refdelta_CI"] = boot_diff(e0, eD, D.PID.values)
ML["diff_abs_minus_refonly_CI"] = boot_diff(eA, e0, D.PID.values)
ML["delta_LOPO_ZeroChange_groupavg"] = float(pd.Series(np.abs(yD.values)).groupby(gD).mean().mean())

# permutation importance (RF on all data, grouped repeats), delta model and absolute model
def perm_imp(X, y, n_rep=30):
    m = RandomForestRegressor(n_estimators=500, min_samples_leaf=2, random_state=SEED, n_jobs=-1).fit(X, y)
    r = permutation_importance(m, X, y, n_repeats=n_rep, random_state=SEED, scoring="neg_mean_absolute_error")
    # aggregate one-hot groups
    imp = pd.DataFrame({"f": X.columns, "m": r.importances_mean, "s": r.importances_std})
    imp["grp"] = imp.f.str.split("=").str[0]
    agg = imp.groupby("grp").agg(m=("m", "sum"), s=("s", lambda v: float(np.sqrt((v ** 2).sum())))).sort_values("m", ascending=False)
    return {k: [float(a), float(b)] for k, (a, b) in agg.iterrows()}, m
ML["perm_imp_delta"], rfD = perm_imp(XD, yD)
ML["perm_imp_abs"], rfA = perm_imp(XA, yA)
R["ML"] = ML

# save predictions for figures
D["pred_delta_LOPO"] = pD[best]; D["pred_delta_LOSO"] = pDs[best]
A2 = A.reset_index(drop=True); A2["pred_abs_LOPO"] = pA[bestA]; A2["pred_abs_LOSO"] = pAs[bestA]
D.to_csv("results/delta_predictions_v2.csv", index=False); A2.to_csv("results/abs_predictions_v2.csv", index=False)
ALL.to_csv("results/dataset_with_delta_v2.csv", index=False)

# partial dependence of RF delta model on q at three temperatures, TM-free fluorite 3-5 um context
pdp = {}
base = XD[(D.Family == "fluorite") & (D.BandLo == 3) & (D.TM == 0)].copy()
for T in (25, 400, 600):
    vals = []
    for qv in np.linspace(-0.45, 0.0, 19):
        Xt = base.copy(); Xt["q"] = qv; Xt["abs_q"] = abs(qv); Xt["T"] = T
        vals.append([float(qv), float(rfD.predict(Xt).mean())])
    pdp[str(T)] = vals
R["pdp_delta_q_fluorite"] = pdp

json.dump(R, open("results/analysis_v2.json", "w"), indent=1, default=float)
print(json.dumps({k: R[k] for k in ["n_rows", "n_papers", "n_samples", "n_delta_rows", "n_delta_papers", "delta_frac_negative",
                                    "delta_median_abs", "eta2_paper_abs", "eta2_paper_delta", "eta2_form_abs", "eta2_family_abs",
                                    "n_series", "series_interior_n", "series_interior_frac", "series_n_papers", "series_by_paper",
                                    "series_q_opt_acceptor_per_paper", "series_reldrop_median", "series_reldrop_range"]}, indent=0))
print(json.dumps(R["spread"], indent=0))
print("fluorite slopes", {k: R[k] for k in R if k.startswith("fluorite")})
for k in ["abs_LOPO", "abs_LOSO", "delta_LOPO", "delta_LOSO", "abs_LOPO_noInstr"]:
    print(k, {m: {a: round(b, 3) for a, b in v.items()} for m, v in ML[k].items()})
print("CI abs", ML["abs_LOPO_MAE_CI"]); print("CI delta", ML["delta_LOPO_MAE_CI"])
print("best", bestA, best, "same rows", ML["same_rows_abs_vs_refplusdelta_MAE"], ML["same_rows_paired_wilcoxon_p"])
print("refonly/refmean", ML["same_rows_refonly_refmean_MAE"], ML["p_abs_vs_refonly"], ML["p_refonly_vs_refdelta"], ML["p_refmean_vs_refdelta"])
print("LOSO perpaper", ML["delta_LOSO_perpaper_MAE"]); print("pdp", {k:[(round(a,2),round(b,3)) for a,b in v[::3]] for k,v in R["pdp_delta_q_fluorite"].items()})
print("perm delta", {k: [round(a, 4), round(b, 4)] for k, (a, b) in ML["perm_imp_delta"].items()})
print("perm abs", {k: [round(a, 4), round(b, 4)] for k, (a, b) in ML["perm_imp_abs"].items()})
print("perpaper delta", ML["delta_LOPO_perpaper_MAE"]); print("perpaper abs", ML["abs_LOPO_perpaper_MAE"])
for k in ("abs_LOGO", "delta_LOGO"):
    print(k, {m: {a: round(b, 3) for a, b in v.items()} for m, v in ML[k].items()}, ML["n_groups_abs"], ML["n_groups_delta"])
for k in ("abs_time", "delta_time"):
    print(k, {m: (v if not isinstance(v, dict) else {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()}) for m, v in ML[k].items()})
print("delta by aim", R["delta_by_aim"]); print("series by aim", R["series_by_aim"], "reldrop n", R["series_reldrop_n"])
print("contrast", ML["contrast"]); print("pooled", {m: {a: round(b, 3) for a, b in v.items()} for m, v in ML["pooled_delta_LOPO"].items()})
print("pooled by aim", ML["pooled_delta_LOPO_by_aim"]); print("diff CIs", ML["diff_refonly_minus_refdelta_CI"], ML["diff_abs_minus_refonly_CI"], "zero groupavg", ML["delta_LOPO_ZeroChange_groupavg"])
print("main", {k: R[k] for k in R if k.startswith("main_")})
print("spread ranges", {k: v for k, v in R["spread"].items() if k.endswith("_range")})

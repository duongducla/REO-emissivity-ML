# -*- coding: utf-8 -*-
"""MAE, RMSE and R2 for every validation scheme (incl. naive random 10-fold CV), paper-level bootstrap CIs,
per-study rank agreement, and nested hyperparameter tuning. Writes results/cv_metrics_v2.json."""
import json, warnings
warnings.filterwarnings("ignore")
exec(open("_core_v2.py").read())
from sklearn.model_selection import KFold, GroupKFold, LeaveOneGroupOut
from scipy.stats import spearmanr
OUT = {}
A = modML.copy().reset_index(drop=True); XA = feats(A); yA = A.Eps; gA = A.PID.values
D = dd.dropna(subset=["BandLo", "T", "x_dop"]).copy().reset_index(drop=True)
XD = feats(D, use_ref=True); yD = D.dEps; gD = D.PID.values

def met(y, p):
    e = p - y
    return dict(MAE=float(np.mean(np.abs(e))), RMSE=float(np.sqrt(np.mean(e ** 2))), R2=float(1 - np.sum(e ** 2) / np.sum((y - y.mean()) ** 2)))

def boot(y, p, g, n=2000):
    g = np.asarray(g); ug = np.unique(g); r = {"MAE": [], "RMSE": [], "R2": []}
    for _ in range(n):
        s = rng.choice(ug, len(ug), replace=True); ii = np.concatenate([np.where(g == k)[0] for k in s])
        m = met(y[ii], p[ii]); [r[k].append(m[k]) for k in r]
    return {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in r.items()}

def run(X, y, g, splitter, groups_for_split, zero=False):
    res, preds = {}, {}
    for name, m in list(models().items()) + [("Mean", None)] + ([("Zero", "zero")] if zero else []):
        p = np.full(len(y), np.nan)
        for tr, te in splitter.split(X, y, groups_for_split):
            if m is None: p[te] = y.iloc[tr].mean()
            elif m == "zero": p[te] = 0.0
            else: m.fit(X.iloc[tr], y.iloc[tr]); p[te] = m.predict(X.iloc[te])
        res[name] = met(y.values, p); res[name]["CI"] = boot(y.values, p, g); preds[name] = p
    return res, preds

gS_A = (A.PID + "|" + A.Sample).values; gS_D = (D.PID + "|" + D.Sample).values
kf = KFold(n_splits=10, shuffle=True, random_state=SEED)
schemes = {"random10": (kf, None), "LOSO": (GroupKFold(n_splits=10), "sample"), "LOGO": (LeaveOneGroupOut(), "group"), "LOPO": (LeaveOneGroupOut(), "paper")}
P = {}
for tgt, (X, y, d_) in {"abs": (XA, yA, A), "delta": (XD, yD, D)}.items():
    for sch, (sp, gk) in schemes.items():
        gsplit = None if gk is None else {"sample": (d_.PID + "|" + d_.Sample).values, "group": d_.Group.values, "paper": d_.PID.values}[gk]
        OUT[f"{tgt}_{sch}"], P[f"{tgt}_{sch}"] = run(X, y, d_.PID.values, sp, gsplit, zero=(tgt == "delta"))
        print(tgt, sch, {k: (round(v["MAE"], 3), round(v["RMSE"], 3), round(v["R2"], 2)) for k, v in OUT[f"{tgt}_{sch}"].items()}, flush=True)
    # temporal
    tr = (d_.Year <= 2024).values; te = ~tr; r = {}
    for name, m in list(models().items()) + [("Mean", None)] + ([("Zero", "zero")] if tgt == "delta" else []):
        if m is None: p = np.full(te.sum(), y[tr].mean())
        elif m == "zero": p = np.zeros(te.sum())
        else: m.fit(X[tr], y[tr]); p = m.predict(X[te])
        r[name] = met(y[te].values, p); r[name]["CI"] = boot(y[te].values, p, d_.PID[te].values)
    OUT[f"{tgt}_temporal"] = r
    print(tgt, "temporal", {k: (round(v["MAE"], 3), round(v["RMSE"], 3), round(v["R2"], 2)) for k, v in r.items()}, flush=True)

# contrast set
Dc = ddALL[ddALL.Aim == "high"].dropna(subset=["BandLo", "T", "x_dop"]).copy().reset_index(drop=True)
XDc = feats(Dc, use_ref=True)[XD.columns]; r = {}
for name, m in list(models().items()) + [("Mean", None), ("Zero", "zero")]:
    if m is None: p = np.full(len(Dc), yD.mean())
    elif m == "zero": p = np.zeros(len(Dc))
    else: m.fit(XD, yD); p = m.predict(XDc)
    r[name] = met(Dc.dEps.values, p)
OUT["delta_contrast"] = r
print("contrast", {k: (round(v["MAE"], 3), round(v["RMSE"], 3), round(v["R2"], 2)) for k, v in r.items()}, flush=True)

# per-study rank agreement (Spearman) between predicted and reported values in held-out studies (LOPO), studies with >= 4 values
def rank_agree(y, p, g):
    rows = []
    for k in np.unique(g):
        i = g == k
        if i.sum() >= 4 and np.std(y[i]) > 0:
            rows.append((k, int(i.sum()), float(spearmanr(y[i], p[i]).correlation)))
    return rows
for key, y, g in (("delta_LOPO", yD.values, gD), ("abs_LOPO", yA.values, gA)):
    for name in ("Ridge", "RF", "HGB"):
        rr = rank_agree(y, P[key][name], g)
        OUT[f"rank_{key}_{name}"] = dict(median_rho=float(np.median([x[2] for x in rr])), n_studies=len(rr),
                                          n_positive=int(sum(x[2] > 0 for x in rr)), per_study=rr)
    print(key, {n: (round(OUT[f"rank_{key}_{n}"]["median_rho"], 2), OUT[f"rank_{key}_{n}"]["n_positive"], OUT[f"rank_{key}_{n}"]["n_studies"]) for n in ("Ridge", "RF", "HGB")}, flush=True)
json.dump(OUT, open("results/cv_metrics_v2.json", "w"), indent=1)

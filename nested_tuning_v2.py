# -*- coding: utf-8 -*-
"""Nested hyperparameter tuning: outer leave-one-paper-out, inner 5-fold grouped by paper. Writes results/nested_v2.json."""
import json, warnings, itertools
warnings.filterwarnings("ignore")
exec(open("_core_v2.py").read())
from sklearn.model_selection import GroupKFold, LeaveOneGroupOut
A = modML.copy().reset_index(drop=True); XA = feats(A); yA = A.Eps; gA = A.PID.values
D = dd.dropna(subset=["BandLo", "T", "x_dop"]).copy().reset_index(drop=True)
XD = feats(D, use_ref=True); yD = D.dEps; gD = D.PID.values
GRID = {
 "Ridge": [dict(a=a) for a in (0.1, 0.3, 1, 3, 10, 30, 100, 300)],
 "RF": [dict(l=l, f=f) for l in (1, 2, 5, 10) for f in (1.0, 0.5, 0.33)],
 "HGB": [dict(d=d, lr=lr, l=l) for d in (2, 3) for lr in (0.03, 0.1) for l in (5, 10, 20)],
}
def make(name, h):
    if name == "Ridge": return make_pipeline(StandardScaler(), Ridge(alpha=h["a"]))
    if name == "RF": return RandomForestRegressor(n_estimators=200, min_samples_leaf=h["l"], max_features=h["f"], random_state=SEED, n_jobs=-1)
    return HistGradientBoostingRegressor(max_depth=h["d"], learning_rate=h["lr"], max_iter=300, min_samples_leaf=h["l"], random_state=SEED)
def met(y, p):
    e = p - y
    return dict(MAE=float(np.mean(np.abs(e))), RMSE=float(np.sqrt(np.mean(e ** 2))), R2=float(1 - np.sum(e ** 2) / np.sum((y - y.mean()) ** 2)))
OUT = {}
for tgt, (X, y, g) in {"abs": (XA, yA, gA), "delta": (XD, yD, gD)}.items():
    for name in ("Ridge", "RF", "HGB"):
        p = np.full(len(y), np.nan); chosen = []
        for tr, te in LeaveOneGroupOut().split(X, y, g):
            Xtr, ytr, gtr = X.iloc[tr], y.iloc[tr], g[tr]
            inner = GroupKFold(n_splits=min(5, len(np.unique(gtr))))
            best, bh = 1e9, None
            for h in GRID[name]:
                e = []
                for itr, ite in inner.split(Xtr, ytr, gtr):
                    m = make(name, h).fit(Xtr.iloc[itr], ytr.iloc[itr]); e.append(np.abs(m.predict(Xtr.iloc[ite]) - ytr.iloc[ite].values))
                s = np.mean(np.concatenate(e))
                if s < best: best, bh = s, h
            chosen.append(bh); p[te] = make(name, bh).fit(Xtr, ytr).predict(X.iloc[te])
        OUT[f"{tgt}_{name}"] = dict(met(y.values, p), chosen=[str(c) for c in chosen])
        print(tgt, name, {k: round(v, 3) for k, v in OUT[f"{tgt}_{name}"].items() if k != "chosen"}, flush=True)
json.dump(OUT, open("results/nested_v2.json", "w"), indent=1)

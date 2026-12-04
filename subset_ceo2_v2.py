# Leave-one-paper-out within a homogeneous subset: acceptor/Cu-doped CeO2 measured with IR-2 at 3-5 um
import json, warnings
warnings.filterwarnings("ignore")
exec(open("_core_v2.py").read())
from sklearn.model_selection import LeaveOneGroupOut
def met(y, p):
    e = p - y
    return dict(MAE=round(float(np.mean(np.abs(e))), 3), RMSE=round(float(np.sqrt(np.mean(e ** 2))), 3), R2=round(float(1 - np.sum(e ** 2) / np.sum((y - y.mean()) ** 2)), 2))
D = dd.dropna(subset=["BandLo", "T", "x_dop"]).copy()
out = {}
for label, sub in {"CeO2_IR2_all": D[(D.Host == "CeO2") & (D.Instrument == "IR-2") & (D.BandLo == 3)],
                   "CeO2_IR2_TMfree": D[(D.Host == "CeO2") & (D.Instrument == "IR-2") & (D.BandLo == 3) & (D.TM == 0)]}.items():
    sub = sub.reset_index(drop=True)
    X = sub[["q", "x_dop", "T", "Eps_ref", "TM", "nRE"]].assign(abs_q=sub.q.abs(), q2=sub.q ** 2); y = sub.dEps; g = sub.PID.values
    res = {"n": int(len(sub)), "papers": sorted(set(g))}
    for name, m in list(models().items()) + [("Mean", None), ("Zero", "zero")]:
        p = np.full(len(y), np.nan)
        for tr, te in LeaveOneGroupOut().split(X, y, g):
            if m is None: p[te] = y.iloc[tr].mean()
            elif m == "zero": p[te] = 0
            else: m.fit(X.iloc[tr], y.iloc[tr]); p[te] = m.predict(X.iloc[te])
        res[name] = met(y.values, p)
    out[label] = res; print(label, res)
json.dump(out, open("results/subset_ceo2_v2.json", "w"), indent=1)

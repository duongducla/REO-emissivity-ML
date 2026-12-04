# -*- coding: utf-8 -*-
"""Supplementary Data S1 (xlsx) and Code S1 (zip) for manuscript v2."""
import re, zipfile, os
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment
import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "ms/out_v2"
TAG = sys.argv[2] if len(sys.argv) > 2 else "_v2.1"
os.makedirs(OUT, exist_ok=True)
d = pd.read_csv("results/dataset_with_delta_v2.csv")
src = open("data_fulltext.py").read()
P = {m.group(1): m.groups()[1:] for m in re.finditer(r'"(P\d\d)": dict\(author="([^"]+)", year=(\d+), journal="([^"]+)", vol="([^"]+)", doi="([^"]+)"\)', src)}
st = pd.DataFrame([dict(PID=k, Author=v[0], Year=int(v[1]), Journal=v[2], VolPages=v[3], DOI=v[4],
                        Aim=d[d.PID == k].Aim.iloc[0], Group=d[d.PID == k].Group.iloc[0], n_values=int((d.PID == k).sum()))
                   for k, v in sorted(P.items())])
cols = pd.DataFrame([["ID, PID", "Record identifier; study identifier (Table 1)"], ["Sample", "Sample label as used in the source study"],
    ["Composition, Host, Family", "Composition as given by the authors; host; host family"], ["Dopants, x_dop", "Dopant elements; total dopant cation fraction (empty for a two-phase composite)"],
    ["q", "Nominal charge imbalance per cation (Table S2)"], ["TM, nRE", "Transition metal present (1/0); number of RE elements"],
    ["Form, Instrument", "Sample form; instrument type (IR-2, FTIR, FTIR-sphere, NR)"], ["BandLo, BandHi, T", "Band limits (µm); measurement temperature (°C; empty if not stated)"],
    ["Eps, Src", "Emissivity; source of the value (text, table, fig)"], ["Ref, Eps_ref, dEps", "Label of the in-study undoped reference; its emissivity under the same conditions; reference-normalised emissivity"],
    ["Aim, Group", "Stated aim of the study (low = main dataset; high = contrast set); research group used for leave-one-group-out"],
    ["Notes", "Assumptions and remarks"], ["Author, Year, Journal, VolPages, DOI", "Bibliographic data of the source study"]], columns=["Column", "Meaning"])
readme = pd.DataFrame({"Supplementary Data S1": [
    "Dataset of infrared emissivity of rare-earth-containing oxides (v2, 2026-12-01) and screening records.",
    "Dataset: 354 values (main dataset: 265 values, 29 studies aiming at low emissivity; contrast set: 89 values, 2 studies aiming at high emissivity).",
    "Studies: bibliographic data, aim and research group of the 31 source studies. Columns: meaning of the dataset columns.",
    "Scopus_records: the 401 records of the Scopus search (query and date in Text S1), identified by DOI and source, with screening flags and priority.",
    "Fulltext_decisions: eligibility decision for each full text assessed after the Scopus search (Table S6).",
    "Series: composition series and position of the minimum (Table S3). CV_metrics: MAE, RMSE and R2 with paper-level 95% intervals for every validation scheme and nested tuning (Table 2, Table S4). Pred_absolute / Pred_delta / Pred_contrast: out-of-fold and contrast-set predictions.",
    "Values marked Src = fig were digitized from published figures (typical uncertainty ±0.005–0.01). Cite the original studies when reusing values."]})
sc = pd.read_csv("scopus/scopus_screened_public.csv")  # bibliographic fields beyond DOI/source removed (Scopus export terms)
dec = pd.read_csv("scopus/fulltext_decisions_v2.csv")
ser = pd.read_csv("results/series_optimum_all_v2.csv")
pa = pd.read_csv("results/abs_predictions_v2.csv")[["ID", "PID", "Sample", "BandLo", "BandHi", "T", "Eps", "pred_abs_LOPO", "pred_abs_LOSO"]]
pdl = pd.read_csv("results/delta_predictions_v2.csv")[["ID", "PID", "Sample", "BandLo", "BandHi", "T", "Eps", "Eps_ref", "dEps", "pred_delta_LOPO", "pred_delta_LOSO"]]
pc = pd.read_csv("results/contrast_predictions_v2.csv"); pc = pc[["ID", "PID", "Sample", "BandLo", "BandHi", "T", "Eps", "Eps_ref", "dEps"] + [c for c in pc.columns if c.startswith("pred_contrast")]]
import json as _j
CVj = _j.load(open("results/cv_metrics_v2.json"))
cvr = []
for k, v in CVj.items():
    if k.startswith("rank_") or k == "delta_contrast": continue
    tgt, sch = k.split("_", 1)
    for m, mm in v.items():
        row = dict(Target={"abs": "absolute eps", "delta": "dEps"}[tgt], Scheme=sch, Model=mm and m, MAE=mm["MAE"], RMSE=mm["RMSE"], R2=mm["R2"])
        if "CI" in mm:
            for q in ("MAE", "RMSE", "R2"): row[q + "_CI_low"], row[q + "_CI_high"] = mm["CI"][q]
        cvr.append(row)
NEj = _j.load(open("results/nested_v2.json"))
cvr += [dict(Target={"abs": "absolute eps", "delta": "dEps"}[k.split("_")[0]], Scheme="LOPO nested tuning", Model=k.split("_")[1], MAE=v["MAE"], RMSE=v["RMSE"], R2=v["R2"]) for k, v in NEj.items()]
cvm = pd.DataFrame(cvr)
fn = f"{OUT}/Supplementary_Data_S1_REO_emissivity_dataset{TAG}.xlsx"
with pd.ExcelWriter(fn, engine="openpyxl") as w:
    for name, t in [("README", readme), ("Dataset", d), ("Studies", st), ("Columns", cols), ("Scopus_records", sc), ("Fulltext_decisions", dec),
                    ("Series", ser), ("CV_metrics", cvm), ("Pred_absolute", pa), ("Pred_delta", pdl), ("Pred_contrast", pc)]:
        t.to_excel(w, sheet_name=name, index=False)
wb = load_workbook(fn)
for ws in wb:
    for c in ws[1]: c.font = Font(bold=True)
    ws.freeze_panes = "A2"
    for col in ws.columns:
        L = max(len(str(c.value)) if c.value is not None else 0 for c in col[:200])
        ws.column_dimensions[col[0].column_letter].width = min(max(8, L + 2), 60)
wb["README"].column_dimensions["A"].width = 140
wb.save(fn)
files = ["data_fulltext.py", "analysis_v2.py", "figures_v2.py", "make_si_data_v2.py", "build_package_v2.py", "sci_plot.py",
         "digitization/ruler.py", "digitization/ticks.py", "digitization/dig2.py", "digitization/figpage.py", "digitization/grep_em.py",
         "scopus/screen_scopus.py", "scopus/query.txt", "README.md", "run_all.py", "compare_results.py", "requirements.txt", "_core_v2.py", "cv_metrics_v2.py", "nested_tuning_v2.py", "subset_ceo2_v2.py", "results/cv_metrics_v2.json", "results/nested_v2.json", "results/subset_ceo2_v2.json", "data/reo_emissivity_fulltext_v2.csv", "results/analysis_v2.json", "results/fig4c_values_v2.json",
         "results/abs_predictions_v2.csv", "results/delta_predictions_v2.csv", "results/contrast_predictions_v2.csv",
         "results/dataset_with_delta_v2.csv", "results/series_optimum_v2.csv", "results/series_optimum_all_v2.csv",
         "results/fluorite_dEps_slopes_v2.csv", "scopus/scopus_screened_public.csv", "scopus/fulltext_decisions_v2.csv", "graphical_abstract.py"]
with zipfile.ZipFile(f"{OUT}/Code_S1_REO_emissivity{TAG}.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(f, f)
print("ok", fn)

"""Reproduce the dataset, all results, Figures 1-5, the graphical abstract and the SI numbers of the article.

Usage (from any folder):
    python run_all.py              # full pipeline
    python run_all.py --package    # also rebuild Supplementary Data S1 (xlsx) and the code archive in ms/out_v2/

Outputs: data/ (dataset CSV), results/ (tables, predictions, metrics), figs_out_v2/ (figures), ms/ (SI numbers).
"""
import os
import subprocess
import sys
import time

STEPS = [
    "data_fulltext.py",      # dataset CSV from the curated records (single source of truth)
    "analysis_v2.py",        # reference matching, spread, series extrema, ML under all validation schemes
    "cv_metrics_v2.py",      # MAE, RMSE, R2 with paper-level bootstrap intervals (Table 2, Table S4)
    "nested_tuning_v2.py",   # nested hyperparameter tuning (Table S4)
    "subset_ceo2_v2.py",     # exploratory CeO2/IR-2 subset (Table S4)
    "figures_v2.py",         # Figures 1-5
    "graphical_abstract.py", # graphical abstract
    "make_si_data_v2.py",    # numbers of the SI tables -> ms/si_data_v2.json
]


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)
    for d in ("data", "results", "figs_out_v2", "ms"):
        os.makedirs(d, exist_ok=True)
    steps = STEPS + (["build_package_v2.py"] if "--package" in sys.argv else [])
    t_all = time.time()
    for s in steps:
        t0 = time.time()
        print(f"[run_all] {s} ...", flush=True)
        r = subprocess.run([sys.executable, s])
        if r.returncode != 0:
            sys.exit(f"[run_all] {s} failed (exit code {r.returncode})")
        print(f"[run_all] {s} done in {time.time() - t0:.0f} s", flush=True)
    print(f"[run_all] all steps finished in {(time.time() - t_all) / 60:.1f} min")


if __name__ == "__main__":
    main()

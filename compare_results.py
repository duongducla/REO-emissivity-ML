"""Compare regenerated results with the reference results shipped in this repository.

Usage:
    python compare_results.py REFERENCE_DIR [NEW_DIR] [--tol 1e-9]

Example (before running run_all.py, keep a copy of the shipped results):
    cp -r results results_reference        (Windows: xcopy results results_reference /E /I)
    python run_all.py
    python compare_results.py results_reference results

CSV and JSON files are compared value by value; numbers may differ by floating-point rounding
(about 1e-16) between platforms or library builds, so differences below --tol are reported as equal.
"""
import json
import math
import os
import sys

import pandas as pd


def walk(a, b, path, tol, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: key present in only one file")
            else:
                walk(a[k], b[k], f"{path}/{k}", tol, out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: list length {len(a)} vs {len(b)}")
        for i, (u, v) in enumerate(zip(a, b)):
            walk(u, v, f"{path}[{i}]", tol, out)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if not (math.isnan(a) and math.isnan(b)) and abs(a - b) > tol:
            out.append(f"{path}: {a} vs {b}")
    elif a != b:
        out.append(f"{path}: {str(a)[:60]} vs {str(b)[:60]}")


def compare_csv(f1, f2, tol):
    a, b = pd.read_csv(f1), pd.read_csv(f2)
    if a.shape != b.shape or list(a.columns) != list(b.columns):
        return [f"shape/columns differ: {a.shape} vs {b.shape}"]
    out = []
    for c in a.columns:
        if a[c].dtype.kind in "fi" and b[c].dtype.kind in "fi":
            d = (a[c] - b[c]).abs().max()
            if pd.notna(d) and d > tol:
                out.append(f"column {c}: max |diff| = {d:.3g}")
            if (a[c].isna() != b[c].isna()).any():
                out.append(f"column {c}: missing values differ")
        elif not a[c].fillna("").astype(str).equals(b[c].fillna("").astype(str)):
            out.append(f"column {c}: text differs")
    return out


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    tol = float(sys.argv[sys.argv.index("--tol") + 1]) if "--tol" in sys.argv else 1e-9
    if "--tol" in sys.argv:
        args.remove(sys.argv[sys.argv.index("--tol") + 1])
    ref = args[0]
    new = args[1] if len(args) > 1 else "results"
    n_bad = 0
    for f in sorted(os.listdir(ref)):
        p1, p2 = os.path.join(ref, f), os.path.join(new, f)
        if not os.path.exists(p2):
            print(f"MISSING   {f}")
            n_bad += 1
            continue
        if f.endswith(".csv"):
            diff = compare_csv(p1, p2, tol)
        elif f.endswith(".json"):
            diff = []
            walk(json.load(open(p1, encoding="utf-8")), json.load(open(p2, encoding="utf-8")), "", tol, diff)
        else:
            continue
        print(("SAME      " if not diff else "DIFFERENT ") + f)
        for line in diff[:10]:
            print("          ", line)
        n_bad += bool(diff)
    print(f"\n{n_bad} file(s) differ beyond tol = {tol:g}")
    sys.exit(1 if n_bad else 0)


if __name__ == "__main__":
    main()

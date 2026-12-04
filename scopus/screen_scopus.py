# Keyword screening of the Scopus export (query: query.txt; search date 2026-12-01).
# Inputs (NOT redistributed, Scopus terms of use):
#   argv[1]  Scopus CSV export of the 401 records (default: scopus_401.csv)
#   argv[2]  optional JSON of the earlier exploratory search, used only for the in_consensus flag (default: corpus.json)
# Output: scopus_screened.csv. The public table scopus_screened_public.csv keeps DOI, year, source, document type,
# language and the screening flags (in_fulltext18 -> in_exploratory_dataset); `priority` records the manual
# title/abstract reading (P1 = low-emissivity design study, P2 = high-emissivity doping series).
import pandas as pd, re, json, os, sys
SCOPUS = sys.argv[1] if len(sys.argv) > 1 else "scopus_401.csv"
CORPUS = sys.argv[2] if len(sys.argv) > 2 else "corpus.json"
d = pd.read_csv(SCOPUS)
d["doi"] = d.DOI.fillna("").str.lower().str.strip()
txt = (d.Title.fillna("") + " " + d.Abstract.fillna("") + " " + d["Author Keywords"].fillna("")).str.lower()
have = {x.lower() for x in ["10.1051/matecconf/201823803002","10.2109/jcersj2.20076","10.1016/j.ceramint.2020.12.003","10.1016/j.infrared.2018.06.012",
 "10.1016/j.ceramint.2019.09.125","10.1016/j.ceramint.2024.08.137","10.1016/j.ceramint.2024.08.285","10.1016/j.ceramint.2025.11.058",
 "10.1016/j.apsusc.2026.167267","10.1016/j.dt.2026.03.015","10.1016/j.dt.2026.03.032","10.1016/j.jcis.2026.139848",
 "10.1016/j.ceramint.2026.07.359","10.1016/j.vacuum.2026.115519","10.1016/j.infrared.2024.105235","10.1016/j.optmat.2024.116107",
 "10.1016/j.matlet.2024.136339","10.32604/jrm.2022.022840"]}
norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())[:80]
cons_titles = {norm(v.get("title", "")) for v in json.load(open(CORPUS)).values()} if os.path.exists(CORPUS) else None
d["in_fulltext18"] = d.doi.isin(have)
d["in_consensus"] = d.Title.map(norm).isin(cons_titles) if cons_titles is not None else pd.NA
f = lambda pat: txt.str.contains(pat, regex=True)
d["lang_en"] = d["Language of Original Document"].fillna("").str.contains("English")
d["ir"] = f(r"infrared|\bir\b|mid-ir|3[-–~ ]?5 ?[µμu]m|8[-–~ ]?14 ?[µμu]m|thermal emissivity|emissivity")
d["lowE"] = f(r"low[- ](infrared )?emissivity|low[- ]ir[- ]emissivity|infrared stealth|stealth|camouflage|reduc\w* (the )?(infrared )?emissivity|decreas\w* (the )?(infrared )?emissivity|emissivity (was|is) (reduced|decreased)|low[- ]emissive")
d["highE"] = f(r"high[- ](infrared )?emissivity|radiative (heat )?(cooling|dissipation)|heat dissipation|infrared radiation coating|high[- ]emissive|energy[- ]saving coating|radiation coating")
d["numeric"] = f(r"emissiv\w*[^.]{0,120}?\b0\.\d{2,3}|\b0\.\d{2,3}[^.]{0,80}emissiv")
d["out_lum"] = f(r"thermometr|upconversion|up-conversion|luminescen|phosphor|scintillat|photolumin")
d["out_tpv"] = f(r"thermophotovoltaic|\btpv\b|selective emitter|selective emission")
d["out_nonoxide"] = f(r"\bborid|\bhexaborid|\bcarbide\b|\bnitride\b|mosi2|\bsic\b|tib2|zrb2|hfb2|lab6")
d["out_misc"] = f(r"lunar|mars|asteroid|regolith|nuclear fuel|\buo2\b|plasma display|lamp|incandescent|flame|combustion|soot")
d["scope_lowE"] = d.lang_en & d.ir & d.lowE & ~d.out_lum & ~d.out_tpv & ~d.out_misc
d["scope_highE"] = d.lang_en & d.ir & d.highE & ~d.lowE & ~d.out_lum & ~d.out_tpv & ~d.out_misc
d.to_csv("scopus_screened.csv", index=False)
print("english", d.lang_en.sum(), "| in 18:", d.in_fulltext18.sum(), "| in consensus:", d.in_consensus.sum())
print("lowE scope", d.scope_lowE.sum(), "new:", (d.scope_lowE & ~d.in_fulltext18).sum(), "numeric:", (d.scope_lowE & ~d.in_fulltext18 & d.numeric).sum())
print("highE scope", d.scope_highE.sum())
print("excluded lum", d.out_lum.sum(), "tpv", d.out_tpv.sum(), "misc", d.out_misc.sum(), "nonoxide-flag", d.out_nonoxide.sum())

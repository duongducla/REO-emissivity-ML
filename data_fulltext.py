# -*- coding: utf-8 -*-
"""Full-text-verified dataset (v2; v1 + 13 studies added from the Scopus search of 2026-12-01): infrared emissivity of rare-earth-containing oxides.

Single source of truth for the manuscript. Every value was read from the full text of the
cited paper (text, table) or digitized from a figure (src = 'fig'; colour-centroid or bar-top
digitization on 200-300 dpi renderings, axis calibrated on two tick marks; typical
uncertainty +/-0.005-0.01, checked against values quoted in the text where available).
No value is interpolated or inferred. Missing = None.

q = nominal charge imbalance per cation relative to the host formula, from the valences the
authors state (sum_i n_i (v_i - v_site) / n_cations). Negative = acceptor-type (charge
compensated by oxygen vacancies and/or holes); positive = donor-type.
"""
import csv, os

PAPERS = {
 "P01": dict(author="Bu H.", year=2018, journal="MATEC Web Conf.", vol="238, 03002", doi="10.1051/matecconf/201823803002"),
 "P02": dict(author="Feng S.", year=2020, journal="J. Ceram. Soc. Jpn.", vol="128(8), 565-568", doi="10.2109/jcersj2.20076"),
 "P03": dict(author="Hu Y.", year=2021, journal="Ceram. Int.", vol="47, 8826-8833", doi="10.1016/j.ceramint.2020.12.003"),
 "P04": dict(author="Zhao X.", year=2018, journal="Infrared Phys. Technol.", vol="92, 454-458", doi="10.1016/j.infrared.2018.06.012"),
 "P05": dict(author="Guo T.", year=2020, journal="Ceram. Int.", vol="46, 1569-1576", doi="10.1016/j.ceramint.2019.09.125"),
 "P06": dict(author="Guo J.", year=2024, journal="Ceram. Int.", vol="50, 42913-42921", doi="10.1016/j.ceramint.2024.08.137"),
 "P07": dict(author="Zhang H.", year=2024, journal="Ceram. Int.", vol="50, 44372-44382", doi="10.1016/j.ceramint.2024.08.285"),
 "P08": dict(author="Guo J.", year=2025, journal="Ceram. Int.", vol="51, 64985-64994", doi="10.1016/j.ceramint.2025.11.058"),
 "P09": dict(author="Wang P.", year=2026, journal="Appl. Surf. Sci.", vol="742, 167267", doi="10.1016/j.apsusc.2026.167267"),
 "P10": dict(author="Liu X.", year=2026, journal="Def. Technol.", vol="63, 148-158", doi="10.1016/j.dt.2026.03.015"),
 "P11": dict(author="Xiong L.", year=2026, journal="Def. Technol.", vol="65, 66-76", doi="10.1016/j.dt.2026.03.032"),
 "P12": dict(author="Yu S.", year=2026, journal="J. Colloid Interface Sci.", vol="708, 139848", doi="10.1016/j.jcis.2026.139848"),
 "P13": dict(author="Wang X.", year=2026, journal="Ceram. Int.", vol="52, 44814-44823", doi="10.1016/j.ceramint.2026.07.359"),
 "P14": dict(author="Wang X.", year=2026, journal="Vacuum", vol="252, 115519", doi="10.1016/j.vacuum.2026.115519"),
 "P15": dict(author="Yin J.", year=2024, journal="Infrared Phys. Technol.", vol="138, 105235", doi="10.1016/j.infrared.2024.105235"),
 "P16": dict(author="Yin J.", year=2024, journal="Opt. Mater.", vol="157, 116107", doi="10.1016/j.optmat.2024.116107"),
 "P17": dict(author="Huang X.", year=2024, journal="Mater. Lett.", vol="364, 136339", doi="10.1016/j.matlet.2024.136339"),
 "P18": dict(author="Xia Y.", year=2023, journal="J. Renew. Mater.", vol="11(2), 921-936", doi="10.32604/jrm.2022.022840"),
 # ---- added from the Scopus search (2026-12-01)
 "P19": dict(author="Wang J.", year=2024, journal="Ceram. Int.", vol="50, 9630-9639", doi="10.1016/j.ceramint.2023.12.281"),
 "P20": dict(author="Hao X.", year=2025, journal="Mater. Today Nano", vol="30, 100614", doi="10.1016/j.mtnano.2025.100614"),
 "P21": dict(author="Wang X.", year=2023, journal="Ceram. Int.", vol="49, 36308-36316", doi="10.1016/j.ceramint.2023.08.314"),
 "P22": dict(author="Zhou Q.", year=2022, journal="Ceram. Int.", vol="48, 11313-11319", doi="10.1016/j.ceramint.2021.12.354"),
 "P23": dict(author="Yin J.", year=2025, journal="Infrared Phys. Technol.", vol="150, 105940", doi="10.1016/j.infrared.2025.105940"),
 "P24": dict(author="Zhou T.", year=2024, journal="Mater. Lett.", vol="364, 136349", doi="10.1016/j.matlet.2024.136349"),
 "P25": dict(author="Yin J.", year=2021, journal="Surf. Coat. Technol.", vol="426, 127768", doi="10.1016/j.surfcoat.2021.127768"),
 "P26": dict(author="Wang L.", year=2019, journal="Surf. Coat. Technol.", vol="357, 559-566", doi="10.1016/j.surfcoat.2018.10.058"),
 "P27": dict(author="Hao X.", year=2026, journal="Ceram. Int.", vol="52, 11046-11055", doi="10.1016/j.ceramint.2026.01.270"),
 "P28": dict(author="Tong L.", year=2026, journal="J. Alloys Compd.", vol="1079, 190196", doi="10.1016/j.jallcom.2026.190196"),
 "P29": dict(author="Zhang C.", year=2026, journal="J. Eur. Ceram. Soc.", vol="46, 117948", doi="10.1016/j.jeurceramsoc.2025.117948"),
 "P30": dict(author="Yin J.", year=2023, journal="Infrared Phys. Technol.", vol="130, 104587", doi="10.1016/j.infrared.2023.104587"),
 "P31": dict(author="Gui H.", year=2026, journal="J. Eur. Ceram. Soc.", vol="46, 118435", doi="10.1016/j.jeurceramsoc.2026.118435"),
}

COLS = ["ID","PID","Sample","Composition","Host","Family","Dopants","x_dop","q","TM","nRE","Form","Instrument",
        "BandLo","BandHi","T","Eps","Src","Ref","Notes"]
ROWS = []

def add(pid, sample, comp, host, family, dopants, x_dop, q, tm, nre, form, instr, band, temps, eps, src, ref, notes=""):
    """Add one row per temperature. band = (lo, hi) or None; temps/eps lists of equal length."""
    lo, hi = band if band else (None, None)
    for T, e in zip(temps, eps):
        ROWS.append(dict(PID=pid, Sample=sample, Composition=comp, Host=host, Family=family, Dopants=dopants,
                         x_dop=x_dop, q=q, TM=tm, nRE=nre, Form=form, Instrument=instr, BandLo=lo, BandHi=hi,
                         T=T, Eps=e, Src=src, Ref=ref, Notes=notes))

MW, LW = (3, 5), (8, 14)

# P01 Bu 2018: Ce1-xYxO2-x/2, solid-state 1500 C 4 h, powder, IR-2, 3-5 um; Fig. 3 digitized
T = [30, 200, 400, 600]
for x, e in [(0, [0.372, 0.350, 0.325, 0.309]), (0.05, [0.364, 0.345, 0.318, 0.302]), (0.10, [0.351, 0.325, 0.284, 0.237]),
             (0.20, [0.344, 0.312, 0.264, 0.212]), (0.30, [0.358, 0.331, 0.304, 0.263])]:
    add("P01", f"x={x}", f"Ce{1-x:g}Y{x:g}O2-x/2" if x else "CeO2", "CeO2", "fluorite", "Y" if x else "", x, -x, 0, 2 if x else 1,
        "powder", "IR-2", MW, T, e, "fig", "x=0")

# P02 Feng 2020: La2(Zr0.7Ce0.3)2O7 and Ca/TM co-doped; 1550 C 10 h bulk ~5 mm; IR-2; Table 1, 300 C
for s, comp, dop, q, tm, e5, e14 in [
    ("LZ7C3", "La2(Zr0.7Ce0.3)2O7", "", 0.0, 0, 0.463, 0.962),
    ("LZ7C3Fe", "La1.9Ca0.1(Zr0.7Ce0.3)1.9Fe0.1O6.9", "Ca, Fe", -0.05, 1, 0.660, 0.950),
    ("LZ7C3Cr", "La1.9Ca0.1(Zr0.7Ce0.3)1.9Cr0.1O6.9", "Ca, Cr", -0.05, 1, 0.877, 0.971)]:
    add("P02", s, comp, "La2(Zr0.7Ce0.3)2O7", "pyrochlore", dop, 0.05 if dop else 0, q, tm, 2, "bulk", "IR-2", MW, [300], [e5], "table", "LZ7C3")
    add("P02", s, comp, "La2(Zr0.7Ce0.3)2O7", "pyrochlore", dop, 0.05 if dop else 0, q, tm, 2, "bulk", "IR-2", LW, [300], [e14], "table", "LZ7C3")

# P03 Hu 2021: Ce1-xCuxO2-x, hydrothermal powder, IR-2 3-5 um; Fig. 9 digitized (0.200 at 800 C for x=0.01 quoted in text)
T = [25, 200, 400, 600, 800]
for x, e in [(0, [0.430, 0.342, 0.250, 0.235, 0.230]), (0.01, [0.421, 0.329, 0.241, 0.220, 0.200]), (0.03, [0.397, 0.322, 0.229, 0.217, 0.247]),
             (0.05, [0.382, 0.309, 0.226, 0.228, 0.270]), (0.07, [0.368, 0.296, 0.215, 0.228, 0.283])]:
    add("P03", f"x={x}", f"Ce{1-x:g}Cu{x:g}O2-x" if x else "CeO2", "CeO2", "fluorite", "Cu" if x else "", x, -2*x, 1 if x else 0, 1,
        "powder", "IR-2", MW, T, e, "fig", "x=0")

# P04 Zhao 2018: Ce0.8Y0.2-xCaxO2-d, oxalate co-precipitation, 600 C 4 h powder, IR-2 3-5 um; Fig. 5 digitized (0.241 quoted)
T = [25, 200, 400, 600]
for s, y, ca, e in [("CeO2", 0, 0, [0.468, 0.405, 0.367, 0.360]), ("Y0.2", 0.2, 0, [0.366, 0.325, 0.302, 0.273]),
                    ("Y0.15Ca0.05", 0.15, 0.05, [0.351, 0.316, 0.273, 0.241]), ("Y0.1Ca0.1", 0.1, 0.1, [0.401, 0.327, 0.306, 0.290]),
                    ("Y0.05Ca0.15", 0.05, 0.15, [0.399, 0.366, 0.335, 0.325]), ("Ca0.2", 0, 0.2, [0.466, 0.403, 0.352, 0.341])]:
    comp = "CeO2" if s == "CeO2" else f"Ce0.8{('Y%g' % y) if y else ''}{('Ca%g' % ca) if ca else ''}O2-d"
    dop = ", ".join([d for d, v in (("Y", y), ("Ca", ca)) if v])
    add("P04", s, comp, "CeO2", "fluorite", dop, y + ca, -(y + 2*ca), 0, 2 if y else 1, "powder", "IR-2", MW, T, e, "fig", "CeO2")

# P05 Guo T 2020: Zn1-xCexO (CZ-x, x in mol%), calcined 500 C 2 h powder, IR-2 3-5 um; Fig. 5 digitized (0.329 at 500 C quoted)
# q: authors discuss Ce3+/Ce4+ on Zn2+ (donor); nominal q = +x (Ce3+) used as lower bound.
T = [25, 200, 400, 600, 800]
for x, e in [(0, [0.550, 0.505, 0.471, 0.430, 0.511]), (0.01, [0.526, 0.434, 0.387, 0.377, 0.451]), (0.03, [0.456, 0.400, 0.345, 0.337, 0.385]),
             (0.05, [0.542, 0.442, 0.424, 0.415, 0.491]), (0.07, [0.579, 0.470, 0.432, 0.429, 0.502])]:
    add("P05", f"CZ-{int(x*100)}", f"Zn{1-x:g}Ce{x:g}O" if x else "ZnO", "ZnO", "wurtzite", "Ce" if x else "", x, x, 0, 1 if x else 0,
        "powder", "IR-2", MW, T, e, "fig", "CZ-0", "RT plotted at 0 C on the axis; CeO2 secondary phase for x>=0.05")

# P06 Guo J 2024: CeO2, GDC, GNDC, EGNDC; co-precipitation, sintered 1550 C 3 h bulk; IR-2 3-5 um; Fig. 3 digitized (0.202 quoted)
T = [25, 200, 400, 600]
for s, comp, dop, nre, q, e in [
    ("CeO2", "CeO2", "", 1, 0.0, [0.519, 0.451, 0.420, 0.388]),
    ("GDC", "Gd0.2Ce0.8O2-d", "Gd", 2, -0.2, [0.340, 0.288, 0.265, 0.202]),
    ("GNDC", "(Gd0.5Na0.5)0.2Ce0.8O2-d", "Gd, Na", 2, -0.4, [0.378, 0.331, 0.267, 0.219]),
    ("EGNDC", "(Eu1/3Gd1/3Na1/3)0.2Ce0.8O2-d", "Eu, Gd, Na", 3, -1/3, [0.407, 0.355, 0.319, 0.302])]:
    add("P06", s, comp, "CeO2", "fluorite", dop, 0.2 if dop else 0, q, 0, nre, "bulk", "IR-2", MW, T, e, "fig", "CeO2")

# P07 Zhang H 2024: Zn0.97Ce0.03O annealed 500-1300 C; powder; IR-2 3-5 um. Fig. 7c (tested at 500 C, digitized; 1100 C value quoted)
for ta, e in [(500, 0.328), (700, 0.307), (900, 0.201), (1100, 0.092), (1300, 0.100)]:
    add("P07", f"CZ-3-{ta}", "Zn0.97Ce0.03O", "ZnO", "wurtzite", "Ce", 0.03, 0.03, 0, 1, "powder", "IR-2", MW, [500], [e],
        "text" if ta == 1100 else "fig", None, f"annealing temperature {ta} C")
add("P07", "CZ-3-1100", "Zn0.97Ce0.03O", "ZnO", "wurtzite", "Ce", 0.03, 0.03, 0, 1, "powder", "IR-2", MW, [25, 800], [0.161, 0.235],
    "text", None, "annealing temperature 1100 C; U-shaped e-T curve (Fig. 7d)")
add("P07", "CZ-3-1100 coating", "Zn0.97Ce0.03O / inorganic silicate binder", "ZnO", "wurtzite", "Ce", 0.03, 0.03, 0, 1, "composite",
    "IR-2", MW, [500], [0.213], "text", None, "coating with CZ-3-1100 filler")

# P08 Guo J 2025: La1-xBaxCoO3 (x=0.3-0.7), solid-state, sintered 1150-1250 C 6 h bulk; IR-2; Fig. 4a,b digitized (0.279/0.265 quoted)
for x, e5, e14 in [(0.7, [0.841, 0.815, 0.783, 0.765], [0.854, 0.804, 0.726, 0.710]),
                   (0.6, [0.518, 0.492, 0.467, 0.457], [0.418, 0.395, 0.365, 0.319]),
                   (0.5, [0.481, 0.408, 0.322, 0.279], [0.410, 0.370, 0.319, 0.265]),
                   (0.4, [0.561, 0.554, 0.541, 0.532], [0.427, 0.425, 0.409, 0.375]),
                   (0.3, [0.573, 0.559, 0.546, 0.540], [0.467, 0.464, 0.457, 0.432])]:
    s = f"L{int(round(10*(1-x)))}B{int(round(10*x))}C"
    note = "secondary phase (not single phase)" if x == 0.7 else ""
    add("P08", s, f"La{1-x:g}Ba{x:g}CoO3", "LaCoO3", "perovskite", "Ba", x / 2, -x/2, 1, 1, "bulk", "IR-2", MW, [25, 200, 400, 610], e5, "fig", None, note)
    add("P08", s, f"La{1-x:g}Ba{x:g}CoO3", "LaCoO3", "perovskite", "Ba", x / 2, -x/2, 1, 1, "bulk", "IR-2", LW, [25, 200, 400, 600], e14, "fig", None, note)

# P09 Wang P 2026: LaCoO3 and La1-xBaxCoO3 bulk (solid-state); FTIR + gold integrating sphere; RT; Fig. 3b bar tops (LCO, LBCO-2 quoted)
for s, x, e5, e14, src in [("LCO", 0, 0.89, 0.91, "text"), ("LBCO-1", 0.6, 0.498, 0.332, "fig"),
                           ("LBCO-2", 0.5, 0.39, 0.27, "text"), ("LBCO-3", 0.4, 0.468, 0.369, "fig")]:
    comp = "LaCoO3" if not x else f"La{1-x:g}Ba{x:g}CoO3"
    for band, e in ((MW, e5), (LW, e14)):
        add("P09", s, comp, "LaCoO3", "perovskite", "Ba" if x else "", x / 2, -x/2, 1, 1, "bulk", "FTIR-sphere", band, [25], [e], src, "LCO")

# P10 Liu X 2026: La3Ga5.5(1-x)Zn5.5xTa0.5O14, sintered 1300 C 10 h bulk; IR-2 3-5 um; Fig. 2a digitized
# (text: ~0.11 at RT and ~0.08 at 300 C for x=0.03; digitized 300 C value 0.091)
T = [30, 100, 200, 300]
for x, e in [(0, [0.265, 0.267, 0.269, 0.272]), (0.01, [0.209, 0.193, 0.180, 0.170]), (0.02, [0.150, 0.137, 0.133, 0.120]),
             (0.03, [0.111, 0.102, 0.090, 0.091]), (0.04, [0.153, 0.135, 0.131, 0.128])]:
    add("P10", f"x={x}", "La3Ga5.5Ta0.5O14" if not x else f"La3Ga5.5(1-{x:g})Zn{5.5*x:g}Ta0.5O14", "La3Ga5.5Ta0.5O14", "langasite",
        "Zn" if x else "", 5.5*x/9, -5.5*x/9, 0, 1, "bulk", "IR-2", MW, T, e, "fig", "x=0")

# P11 Xiong 2026: La1-xCaxBaCo2O5+d bulk, 1100 C 30 h; IR-2; RT (20 C); values quoted in text
for x, e5, e14 in [(0, 0.25, 0.254), (0.1, 0.057, 0.142), (0.2, 0.224, 0.242), (0.3, 0.274, 0.303)]:
    comp = "LaBaCo2O5+d" if not x else f"La{1-x:g}Ca{x:g}BaCo2O5+d"
    for band, e in ((MW, e5), (LW, e14)):
        add("P11", f"x={x}", comp, "LaBaCo2O5+d", "perovskite", "Ca" if x else "", x/4, -x/4, 1, 1, "bulk", "IR-2", band, [20], [e], "text", "x=0")

# P12 Yu 2026: lychee-like LaFeO3 (undoped), hydrothermal + 1000 C 2 h powder; 3-5 um; 600 C; quoted
add("P12", "L-LFO", "LaFeO3", "LaFeO3", "perovskite", "", 0, 0.0, 1, 1, "powder", "NR", MW, [600], [0.075], "text", None,
    "morphology-engineered; instrument for the 600 C value not identified in the text")

# P13 Wang X 2026 (Ceram. Int.): (Lu1/6Yb1/6Sc1/6Er1/6Y1/6Ho1/6)2Si2O7 bulk, 1600 C 10 h; FTIR (Invenio R); RT; quoted
add("P13", "(6RE1/6)2Si2O7", "(Lu1/6Yb1/6Sc1/6Er1/6Y1/6Ho1/6)2Si2O7", "RE2Si2O7", "disilicate", "", 0, 0.0, 0, 6, "bulk", "FTIR",
    MW, [25], [0.415], "text", None, "high-entropy; mixed Yb2+/Yb3+ reported")
# P14 Wang X 2026 (Vacuum): same composition, APS coating; FTIR (RT) and FTIR emission adapter (400 C); quoted
add("P14", "(6RE1/6)2Si2O7 APS", "(Lu1/6Yb1/6Sc1/6Er1/6Y1/6Ho1/6)2Si2O7", "RE2Si2O7", "disilicate", "", 0, 0.0, 0, 6, "coating-APS",
    "FTIR", MW, [25, 400], [0.497, 0.479], "text", None, "RT: Invenio R; 400 C: Vertex 80v with emission adapter")

# P15 Yin J 2024 (IPT): YSZ + MgO, solid-state bulk; FTIR; RT; quoted (0 and 5 mol%; 7 mol% sentence ambiguous -> excluded)
for s, m, e5, e214 in [("YSZ", 0, 0.175, 0.336), ("YSZ+5MgO", 0.05, 0.150, 0.296)]:
    add("P15", s, "YSZ" if not m else "YSZ + 5 mol% MgO", "YSZ", "fluorite", "Mg" if m else "", m, -2*m, 0, 1, "bulk", "FTIR", MW, [25], [e5], "text", "YSZ",
        "q approximated as -2 x (MgO mol fraction ~ cation fraction)")
    add("P15", s, "YSZ" if not m else "YSZ + 5 mol% MgO", "YSZ", "fluorite", "Mg" if m else "", m, -2*m, 0, 1, "bulk", "FTIR", (2, 14), [25], [e214], "text", "YSZ",
        "q approximated as -2 x")
# P16 Yin J 2024 (Opt. Mater.): YSZ + Yb2O3, 1150 C 3 h bulk; FTIR; measurement temperature not stated (v2: None, v1 assumed RT); quoted (0 and 3 mol%)
for s, m, e in [("YSZ", 0, 0.41), ("YSZ+3Yb2O3", 0.03, 0.38)]:
    add("P16", s, "YSZ" if not m else "YSZ + 3 mol% Yb2O3", "YSZ", "fluorite", "Yb" if m else "", 2*m, -2*m, 0, 1 if not m else 2, "bulk", "FTIR", MW, [None], [e],
        "text", "YSZ", "q approximated as -2 x (two Yb3+ per Yb2O3 on Zr4+ sites)")

# P17 Huang X 2024: Sn0.84Sm0.08Sb0.08O2 hollow fibres in polyurethane; IR-2; T not stated
for band, e in ((MW, 0.568), (LW, 0.687)):
    add("P17", "SSSO/PU", "Sn0.84Sm0.08Sb0.08O2 / PU", "SnO2", "rutile", "Sm, Sb", 0.16, 0.0, 0, 1, "composite", "IR-2", band, [None], [e], "text", None,
        "Sm3+ (-1) and Sb5+ (+1) nominally compensate; measurement temperature not stated")

# P18 Xia 2023: Sn1-xErxO2 fibres (600 C) in epoxy 1:1 coating; IR-2; band and T not stated; Fig. 6a (0.71 quoted)
for x, e, src in [(0, 0.91, "fig"), (0.08, 0.82, "fig"), (0.16, 0.71, "text"), (0.24, 0.77, "fig")]:
    add("P18", f"x={x}", "SnO2" if not x else f"Sn{1-x:g}Er{x:g}O2", "SnO2", "rutile", "Er" if x else "", x, -x, 0, 1 if x else 0, "composite", "IR-2",
        None, [None], [e], src, "x=0", "band and measurement temperature not stated")

# ======================= added from the Scopus search (2026-12-01) =======================
# P19 Wang J 2024: Gd1-xCaxCoO3 (x = 0-0.1), sol-gel powders, IR-2; Tables 5 (8-14 um) and 6 (3-5 um), 25-500 C
T = [25, 100, 200, 300, 400, 500]
T5 = {0: [0.782, 0.807, 0.821, 0.852, 0.887, 0.914], 0.01: [0.803, 0.851, 0.883, 0.908, 0.926, 0.946], 0.03: [0.810, 0.873, 0.899, 0.918, 0.935, 0.952],
      0.05: [0.842, 0.916, 0.934, 0.946, 0.964, 0.977], 0.07: [0.835, 0.905, 0.918, 0.934, 0.948, 0.964], 0.09: [0.832, 0.892, 0.913, 0.928, 0.944, 0.962],
      0.1: [0.822, 0.876, 0.900, 0.920, 0.935, 0.950]}
T6 = {0: [0.766, 0.855, 0.865, 0.882, 0.895, 0.913], 0.01: [0.782, 0.925, 0.935, 0.944, 0.956, 0.965], 0.03: [0.805, 0.931, 0.944, 0.954, 0.965, 0.974],
      0.05: [0.832, 0.951, 0.961, 0.967, 0.977, 0.985], 0.07: [0.830, 0.944, 0.955, 0.964, 0.974, 0.983], 0.09: [0.827, 0.943, 0.954, 0.962, 0.973, 0.981],
      0.1: [0.820, 0.942, 0.948, 0.956, 0.966, 0.975]}
for x in T5:
    comp = "GdCoO3" if not x else f"Gd{1-x:g}Ca{x:g}CoO3"
    add("P19", f"x={x}", comp, "GdCoO3", "perovskite", "Ca" if x else "", x / 2, -x / 2, 1, 1, "powder", "IR-2", MW, T, T6[x], "table", "x=0")
    add("P19", f"x={x}", comp, "GdCoO3", "perovskite", "Ca" if x else "", x / 2, -x / 2, 1, 1, "powder", "IR-2", LW, T, T5[x], "table", "x=0")

# P20 Hao X 2025: Ce0.8Sm0.2-xCaxO2-d (C-1..C-4: x = 0.04-0.16) and CeO2 (C-5); solid-state, compact ceramic blocks; IR-2 3-5 um;
# Fig. 8a digitized (0.208 for C-1 at 600 C quoted); RT plotted at 0 C
T = [25, 200, 400, 600]
for s, ca, e in [("C-5", None, [0.500, 0.460, 0.450, 0.400]), ("C-1", 0.04, [0.330, 0.280, 0.250, 0.208]), ("C-2", 0.08, [0.360, 0.300, 0.280, 0.240]),
                 ("C-3", 0.12, [0.371, 0.351, 0.300, 0.270]), ("C-4", 0.16, [0.419, 0.399, 0.390, 0.350])]:
    if ca is None:
        add("P20", s, "CeO2", "CeO2", "fluorite", "", 0, 0.0, 0, 1, "bulk", "IR-2", MW, T, e, "fig", "C-5")
    else:
        sm = round(0.2 - ca, 2)
        add("P20", s, f"Ce0.8Sm{sm:g}Ca{ca:g}O2-d", "CeO2", "fluorite", "Sm, Ca", 0.2, -(sm + 2 * ca), 0, 2, "bulk", "IR-2", MW, T, e,
            "text" if s == "C-1" else "fig", "C-5", "600 C value of C-1 quoted in text" if s == "C-1" else "")

# P21 Wang X 2023: LaAl1-xCoxO3-d (x = 0-0.4), solid-state bulk; emissivity tester (Bruker Invenio S); average 2.5-14 um quoted in text; T not stated
for s, x, e in [("LA", 0, 0.67), ("C1", 0.1, 0.69), ("C2", 0.2, 0.76), ("C3", 0.3, 0.84), ("C4", 0.4, 0.86)]:
    add("P21", s, "LaAlO3" if not x else f"LaAl{1-x:g}Co{x:g}O3-d", "LaAlO3", "perovskite", "Co" if x else "", x / 2, -x / 2, 1 if x else 0, 1,
        "bulk", "FTIR", (2.5, 14), [None], [e], "text", "LA", "Co2+ on Al3+ as stated by the authors; measurement temperature not stated")

# P22 Zhou Q 2022: CeO2 powder untreated and heat-treated at 1000/1300/1600 C; reflection method, VERTEX 70v FTIR, RT; Table 1 (processing series)
for s, ta, e5, e14 in [("CeO2", None, 0.333, 0.740), ("CeO2-1000", 1000, 0.275, 0.738), ("CeO2-1300", 1300, 0.152, 0.705), ("CeO2-1600", 1600, 0.180, 0.676)]:
    for band, e in ((MW, e5), (LW, e14)):
        add("P22", s, "CeO2", "CeO2", "fluorite", "", 0, 0.0, 0, 1, "powder", "FTIR", band, [25], [e], "table", None,
            f"heat treatment {ta} C" if ta else "untreated")

# P23 Yin J 2025: YSZ and YSZ + 5 mol% MgO APS coatings; IS-50 FTIR (+ ISDC blackbody chamber for high T); 3-5 um; text values.
# Temperature of the doping-series measurement (Fig. 8) is not stated -> None; 1200 C value from the high-temperature measurement.
add("P23", "YSZ", "YSZ", "YSZ", "fluorite", "", 0, 0.0, 0, 1, "coating-APS", "FTIR", MW, [None], [0.64], "text", "YSZ", "measurement temperature not stated")
add("P23", "5MYSZ", "YSZ + 5 mol% MgO", "YSZ", "fluorite", "Mg", 0.05, -0.10, 0, 1, "coating-APS", "FTIR", MW, [None], [0.55], "text", "YSZ",
    "measurement temperature not stated")
add("P23", "5MYSZ", "YSZ + 5 mol% MgO", "YSZ", "fluorite", "Mg", 0.05, -0.10, 0, 1, "coating-APS", "FTIR", MW, [1200], [0.44], "text", "YSZ",
    "high-temperature measurement (ISDC blackbody chamber)")

# P24 Zhou T 2024: YSZ and YSZ-80 wt% TiO2 composite ceramics; FTIR (Frontier) RT; 8-14 um text values (composite; q = 0)
add("P24", "YSZ", "YSZ", "YSZ", "fluorite", "", 0, 0.0, 0, 1, "bulk", "FTIR", LW, [25], [0.55], "text", "YSZ")
add("P24", "YSZ-80TiO2", "YSZ + 80 wt% TiO2 (composite)", "YSZ", "fluorite", "Ti (composite)", None, 0.0, 0, 1, "bulk", "FTIR", LW, [25], [0.48], "text", "YSZ",
    "two-phase composite (80 wt% TiO2); cation fraction not defined -> x_dop missing")

# P25 Yin J 2021: YSZ APS coatings, spraying power 95 vs 55 kW (porosity 9% vs 19%); PerkinElmer Spotlight 200i, RT stated; 3-5 um text values
add("P25", "YSZ-95kW", "YSZ", "YSZ", "fluorite", "", 0, 0.0, 0, 1, "coating-APS", "FTIR", MW, [25], [0.56], "text", None, "porosity 9%")
add("P25", "YSZ-55kW", "YSZ", "YSZ", "fluorite", "", 0, 0.0, 0, 1, "coating-APS", "FTIR", MW, [25], [0.46], "text", None, "porosity 19%")

# ---- processing-oriented low-emissivity studies: values stated numerically in text or tables only (figures not digitized)
# P26 Wang L 2019: CeO2 filler (PEG400-modified, 5 wt%) in inorganic silicate binder coating; IR-2; 3-5 um; minimum value quoted in text
add("P26", "CeO2-PEG5", "CeO2 / silicate binder coating", "CeO2", "fluorite", "", 0, 0.0, 0, 1, "composite", "IR-2", MW, [600], [0.348], "text", None,
    "CeO2 modified with 5 wt% PEG400; inorganic silicate binder; lowest value of the series (others only in figure)")
# P27 Hao X 2026: Ce0.7Sm0.23Ca0.07O2-d powder and APS coating; IR-2 (3-5 um); 600 C values quoted in text
add("P27", "CSC-powder", "Ce0.7Sm0.23Ca0.07O2-d", "CeO2", "fluorite", "Sm, Ca", 0.30, -0.37, 0, 2, "powder", "IR-2", MW, [600], [0.21], "text", None)
add("P27", "CSC-APS", "Ce0.7Sm0.23Ca0.07O2-d", "CeO2", "fluorite", "Sm, Ca", 0.30, -0.37, 0, 2, "coating-APS", "IR-2", MW, [600], [0.296], "text", None,
    "optimized spray power")
# P28 Tong L 2026: YCrO3 disc (Table 3, values given to one decimal) and loose powder (text); FTIR (Nicolet iS50), 600 C
add("P28", "YCrO3-disc", "YCrO3", "YCrO3", "perovskite", "", 0, 0.0, 1, 1, "bulk", "FTIR", MW, [600], [0.2], "table", None, "rounded to one decimal in the source")
add("P28", "YCrO3-disc", "YCrO3", "YCrO3", "perovskite", "", 0, 0.0, 1, 1, "bulk", "FTIR", LW, [600], [0.7], "table", None, "rounded to one decimal in the source")
add("P28", "YCrO3-powder", "YCrO3", "YCrO3", "perovskite", "", 0, 0.0, 1, 1, "powder", "FTIR", MW, [600], [0.751], "text", None, "loose powder")
# P29 Zhang C 2026: Y2Ti2O7 APS coatings sprayed at 45 and 75 kW; FTIR (Spotlight 200i) with integrating sphere; 3-5 um; T not stated
for s_, kw, e in (("Y2Ti2O7-45kW", 45, 0.47), ("Y2Ti2O7-75kW", 75, 0.55)):
    add("P29", s_, "Y2Ti2O7", "Y2Ti2O7", "pyrochlore", "", 0, 0.0, 0, 1, "coating-APS", "FTIR-sphere", MW, [None], [e], "text", None,
        f"as-sprayed, {kw} kW; measurement temperature not stated")
# P30 Yin J 2023: 8YSZ APS coating as sprayed and after plasma surface treatment; FTIR (Frontier) with integrating sphere; 3-5 um; T not stated
add("P30", "8YSZ-APS", "YSZ", "YSZ", "fluorite", "", 0, 0.0, 0, 1, "coating-APS", "FTIR-sphere", MW, [None], [0.54], "text", None,
    "as sprayed; measurement temperature not stated")
add("P30", "8YSZ-APS-PST", "YSZ", "YSZ", "fluorite", "", 0, 0.0, 0, 1, "coating-APS", "FTIR-sphere", MW, [None], [0.43], "text", None,
    "after plasma surface treatment; measurement temperature not stated")
# P31 Gui H 2026: CeO2 powder as received and annealed (CeO2-H); CeO2/aluminium polyphosphate composite coating (CAPC);
# reflectance-based FTIR emissivity (Kirchhoff); 3-5 um; T not stated
add("P31", "CeO2", "CeO2", "CeO2", "fluorite", "", 0, 0.0, 0, 1, "powder", "FTIR", MW, [None], [0.43], "text", None, "as received; T not stated")
add("P31", "CeO2-H", "CeO2", "CeO2", "fluorite", "", 0, 0.0, 0, 1, "powder", "FTIR", MW, [None], [0.15], "text", None, "annealed; T not stated")
add("P31", "CAPC", "CeO2 / aluminium polyphosphate coating", "CeO2", "fluorite", "", 0, 0.0, 0, 1, "composite", "FTIR", MW, [None], [0.21], "text", None,
    "as prepared; T not stated")
add("P31", "CAPC-TS", "CeO2 / aluminium polyphosphate coating", "CeO2", "fluorite", "", 0, 0.0, 0, 1, "composite", "FTIR", MW, [None], [0.28], "text", None,
    "after thermal-shock cycling; T not stated")

for i, r in enumerate(ROWS, 1):
    r["ID"] = f"F{i:03d}"
    r["Notes"] = r["Notes"] or ""

def write(path="data/reo_emissivity_fulltext_v2.csv"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS + ["Author","Year","Journal","VolPages","DOI"])
        w.writeheader()
        for r in ROWS:
            p = PAPERS[r["PID"]]
            w.writerow({**{c: r.get(c) for c in COLS}, "Author": p["author"], "Year": p["year"], "Journal": p["journal"],
                        "VolPages": p["vol"], "DOI": p["doi"]})
    return path

if __name__ == "__main__":
    print(write(), len(ROWS), "rows,", len({r['PID'] for r in ROWS}), "papers")

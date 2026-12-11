"""Build the occupation file of Table 1 of del Rio-Chanona et al. (2025), arXiv 2509.15265 v1.

Seven published AI exposure measures are brought to the occupation codes of the BLS OEWS
national file of May 2021 (2018 SOC, with the OEWS's own aggregated codes), merged with
median wages, normalised to 0..1 and averaged into the "Mean Normalised Measure".

Every choice the paper leaves open is a key of the `cfg` dictionary (see DEFAULTS).
Written by the coordinating project's implementer agent, 2026-12-10. Python 3, pandas, numpy.
"""
import os
import re

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(HERE, "..", "inputs")

MEASURES = ["frey_osborne", "sml", "webb", "felten", "eloundou", "septiandri", "gmyrek"]

DEFAULTS = {
    "merge": "mean",          # how values of several source units reaching one OEWS code combine: mean or max
    "hybrid": True,           # map 2018 SOC codes into the 12 OEWS aggregated codes of May 2021
    "sml_file": "occ_sml",    # occ_sml (copy in census row 38) or alt (copy in census row 431)
    "eloundou": "human_beta_all",  # see eloundou_variants()
    "fo_broad": "expand",     # Frey-Osborne broad SOC 2010 codes (e.g. 29-1060): expand to their detailed codes, or drop
    "fo_map": "map",          # Frey-Osborne codes that are not 2010 SOC codes (FO_CODEMAP): map by title, or drop
    "gmyrek_score": "score_2023",  # task column of the Gmyrek file
    "sample": "complete",     # complete: occupations with a wage and all seven measures; per_measure: each with a wage
    "norm_sample": "same",    # normalise over the analysis sample ("same") or over each measure's own codes ("own")
    "mean_rule": "complete",  # mean over all seven (complete) or over the measures available (available)
    "wage": "a_median",       # a_median, or a_median_hourly_fill (H_MEDIAN*2080 where A_MEDIAN is '#')
}

# OEWS May 2021 aggregated codes and the 2018 SOC detailed codes they hold (OEWS titles read in
# national_May2021_dl.csv; members are the 2018 SOC codes of the O*NET 2019 taxonomy absent from OEWS).
HYBRID = {
    "13-1020": ["13-1021", "13-1022", "13-1023"],
    "13-2020": ["13-2022", "13-2023"],
    "21-1018": ["21-1011", "21-1014"],
    "25-2052": ["25-2055", "25-2056"],
    "25-9045": ["25-9042", "25-9043", "25-9049"],
    "29-2010": ["29-2011", "29-2012"],
    "31-1120": ["31-1121", "31-1122"],
    "39-7010": ["39-7011", "39-7012"],
    "47-4090": ["47-4091", "47-4099"],
    "51-2028": ["51-2022", "51-2023"],
    "51-2090": ["51-2092", "51-2099"],
    "53-1047": ["53-1042", "53-1043", "53-1044", "53-1049"],
}


def p(*parts):
    return os.path.join(INP, *parts)


# ---------------------------------------------------------------- crosswalks
def onet10_to_onet19():
    x = pd.read_csv(p("crosswalks", "2010_to_2019_Crosswalk.csv"), dtype=str)
    x = x.rename(columns={"O*NET-SOC 2010 Code": "o10", "O*NET-SOC 2019 Code": "o19"})
    return x[["o10", "o19"]].dropna().drop_duplicates()


def soc10_to_soc18():
    """2010 SOC detailed -> 2018 SOC detailed, from the O*NET taxonomy crosswalk truncated to 7 characters."""
    x = onet10_to_onet19()
    y = pd.DataFrame({"s10": x.o10.str[:7], "s18": x.o19.str[:7]})
    return y.drop_duplicates()


def to_oews_code(s18, cfg):
    """2018 SOC detailed code -> OEWS May 2021 code (identity, or its aggregated code)."""
    if cfg["hybrid"]:
        rev = {m: k for k, v in HYBRID.items() for m in v}
        return s18.map(lambda c: rev.get(c, c))
    return s18


# ---------------------------------------------------------------- measures at their own code level
def frey_osborne_raw():
    """Parse Appendix A of Frey and Osborne (2017): rank, probability, optional label, SOC 2010 code, title."""
    lines = open(p("frey_osborne", "frey_osborne_2017_text.txt"), encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.strip() == "Appendix A")
    rows, i = [], start
    rank_re, prob_re, soc_re = re.compile(r"^(\d{1,3})\.$"), re.compile(r"^(0?\.\d+|1\.0+|0|1)$"), re.compile(r"^\d\d-\d{4}$")
    while i < len(lines):
        m = rank_re.match(lines[i].strip())
        if m and i + 2 < len(lines) and prob_re.match(lines[i + 1].strip()):
            rank, prob = int(m.group(1)), float(lines[i + 1].strip())
            j = i + 2
            label = None
            if lines[j].strip() in ("0", "1"):
                label = int(lines[j].strip())
                j += 1
            if soc_re.match(lines[j].strip()):
                code = lines[j].strip()
                title = lines[j + 1].strip() if j + 1 < len(lines) else ""
                rows.append((rank, prob, label, code, title))
                i = j + 1
                continue
        i += 1
    df = pd.DataFrame(rows, columns=["rank", "prob", "label", "soc10", "title"])
    df = df.drop_duplicates("rank")
    return df


# Frey and Osborne print some codes that are not 2010 SOC detailed codes (BLS projections or
# OES aggregates, a 2000 SOC code). Each is mapped to the 2010 SOC detailed codes its title names.
FO_CODEMAP = {
    "29-1111": ["29-1141"],                       # Registered nurses (2000 SOC code)
    "25-3999": ["25-3099"],                       # Teachers and instructors, all other
    "29-9799": ["29-9099"],                       # Healthcare practitioners and technical workers, all other
    "39-4831": ["39-4031", "11-9061"],            # Funeral service managers, directors, morticians, and undertakers
    "15-1179": ["15-1122", "15-1134", "15-1143"], # Information security analysts, web developers, network architects
    "15-1799": ["15-1199"],                       # Computer occupations, all other
    "29-2037": ["29-2034"],                       # Radiologic technologists and technicians
    "13-1078": ["13-1071", "13-1075", "13-1151"], # Human resources, training, and labor relations specialists
    "29-2799": ["29-2099"],                       # Health technologists and technicians, all other
    "49-9799": ["49-9099"],                       # Installation, maintenance, and repair workers, all other
    "31-9799": ["31-9099"],                       # Healthcare support workers, all other
    "47-4799": ["47-4099"],                       # Construction and related workers, all other
    "51-9399": ["51-9199"],                       # Production workers, all other
}


def frey_osborne(cfg):
    fo = frey_osborne_raw()
    xw = soc10_to_soc18()
    detailed10 = set(xw.s10)
    out = []
    for r in fo.itertuples():
        if r.soc10 in detailed10:
            out.append((r.soc10, r.soc10, r.prob))
        elif r.soc10 in FO_CODEMAP and cfg["fo_map"] == "map":
            for c in FO_CODEMAP[r.soc10]:
                out.append((r.soc10, c, r.prob))
        elif r.soc10 == "25-1000" and cfg["fo_broad"] == "expand":  # Postsecondary teachers
            for c in sorted(c for c in detailed10 if c.startswith("25-1")):
                out.append((r.soc10, c, r.prob))
        elif cfg["fo_broad"] == "expand":
            stem = r.soc10[:6]
            for c in sorted(c for c in detailed10 if c[:6] == stem):
                out.append((r.soc10, c, r.prob))
    src = pd.DataFrame(out, columns=["unit", "s10", "value"])
    # a detailed code listed itself and also inside a broad code keeps its own value
    own = src[src.unit == src.s10]
    src = pd.concat([own, src[(src.unit != src.s10) & ~src.s10.isin(own.s10)]])
    src = src.merge(xw, on="s10")
    return src[["unit", "s18", "value"]]


def sml(cfg):
    if cfg["sml_file"] == "occ_sml":
        d = pd.read_csv(p("sml", "occ_sml.csv"), dtype={"O*NET-SOC Code": str})
        d = d.rename(columns={"O*NET-SOC Code": "o10"})
    else:
        d = pd.read_csv(p("sml", "SML_score_alt.csv"), dtype={"occ_code": str}).rename(columns={"occ_code": "o10"})
    d = d[["o10", "mSML"]].dropna().drop_duplicates("o10")
    return onet10_units(d.rename(columns={"mSML": "value"}))


def onet10_units(d):
    """Measure keyed by O*NET-SOC 2010 code -> units with 2018 SOC codes. Codes absent from the
    taxonomy crosswalk are kept by truncation to 7 characters (counted in the report)."""
    xw = onet10_to_onet19()
    m = d.merge(xw, on="o10", how="left")
    m["s18"] = m.o19.str[:7]
    miss = m.s18.isna()
    m.loc[miss, "s18"] = m.loc[miss, "o10"].str[:7]
    return pd.DataFrame({"unit": m.o10, "s18": m.s18, "value": m.value}).drop_duplicates()


def webb(cfg):
    e = pd.read_csv(p("webb", "exposure_by_occ1990dd_lswt2010.csv"))
    w = pd.read_stata(p("webb", "onet_to_occ1990dd.dta"))
    w = w[["onetsoccode", "occ1990dd"]].dropna()
    w["occ1990dd"] = w.occ1990dd.astype(int)
    d = w.merge(e[["occ1990dd", "pct_ai"]], on="occ1990dd", how="inner")
    d = d.rename(columns={"onetsoccode": "o10", "pct_ai": "value"})[["o10", "value"]].drop_duplicates("o10")
    return onet10_units(d)


def felten(cfg):
    d = pd.read_excel(p("felten", "AIOE_DataAppendix.xlsx"), sheet_name="Appendix A", dtype={"SOC Code": str})
    d = d.rename(columns={"SOC Code": "s10", "AIOE": "value"})[["s10", "value"]].dropna()
    xw = soc10_to_soc18()
    m = d.merge(xw, on="s10")
    return pd.DataFrame({"unit": m.s10, "s18": m.s18, "value": m.value}).drop_duplicates()


def eloundou_variants():
    """Occupation-level variants of Eloundou et al. keyed by O*NET-SOC 2019 code."""
    f = pd.read_csv(p("eloundou", "full_labelset.tsv"), sep="\t", index_col=0)
    g = f.groupby("O*NET-SOC Code")
    out = {}
    for lab, name in [("human_labels", "human"), ("gpt4_exposure", "gpt4")]:
        e1 = g[lab].apply(lambda s: (s == "E1").mean())
        e2 = g[lab].apply(lambda s: (s == "E2").mean())
        out[name + "_alpha_all"] = e1
        out[name + "_beta_all"] = e1 + 0.5 * e2
        out[name + "_zeta_all"] = e1 + e2
    o = pd.read_csv(p("eloundou", "occ_level.csv")).set_index("O*NET-SOC Code")
    for c in o.columns:
        if c != "Title":
            out["occlevel_" + c] = o[c]
    return out


def eloundou(cfg):
    v = eloundou_variants()[cfg["eloundou"]]
    d = pd.DataFrame({"unit": v.index, "s18": v.index.str[:7], "value": v.values})
    return d.dropna()


def septiandri(cfg):
    d = pd.read_csv(p("septiandri", "aii.csv"), dtype={"SOC Code": str})
    return pd.DataFrame({"unit": d["SOC Code"], "s18": d["SOC Code"], "value": d["aii"]}).dropna()


def gmyrek(cfg):
    t = pd.read_excel(p("gmyrek", "Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx"))
    occ = t.groupby("ISCO_08")[cfg["gmyrek_score"]].mean()
    occ.index = occ.index.astype(int).map(lambda c: "%04d" % c)
    x = pd.read_excel(p("crosswalks", "isco_soc_crosswalk.xlsx"), dtype=str)
    x = x.rename(columns={x.columns[0]: "isco", x.columns[2]: "s10"})[["isco", "s10"]].dropna()
    x["isco"] = x.isco.str.strip().str.zfill(4)
    x["s10"] = x.s10.str.strip()
    m = x.merge(occ.rename("value"), left_on="isco", right_index=True)
    m = m.merge(soc10_to_soc18(), on="s10")
    return pd.DataFrame({"unit": m.isco, "s18": m.s18, "value": m.value}).drop_duplicates()


BUILDERS = {"frey_osborne": frey_osborne, "sml": sml, "webb": webb, "felten": felten,
            "eloundou": eloundou, "septiandri": septiandri, "gmyrek": gmyrek}


# ---------------------------------------------------------------- wages
def wages(cfg):
    o = pd.read_csv(p("wages", "national_May2021_dl.csv"), encoding="utf-8-sig", dtype=str)
    d = o[o.O_GROUP == "detailed"].copy()

    def num(s):
        return pd.to_numeric(s.str.replace(",", "", regex=False), errors="coerce")

    d["a_median"] = num(d.A_MEDIAN)
    d["a_mean"] = num(d.A_MEAN)
    d["h_median"] = num(d.H_MEDIAN)
    d["tot_emp"] = num(d.TOT_EMP)
    if cfg["wage"] == "a_median_hourly_fill":
        fill = d.a_median.isna() & d.h_median.notna()
        d.loc[fill, "a_median"] = d.loc[fill, "h_median"] * 2080
    return d.rename(columns={"OCC_CODE": "occ", "OCC_TITLE": "title"})[
        ["occ", "title", "a_median", "a_mean", "tot_emp"]].set_index("occ")


# ---------------------------------------------------------------- merge
def combine(units, cfg):
    """units: unit, s18, value -> one value per OEWS code. A source unit counts once per OEWS code."""
    u = units.copy()
    u["occ"] = to_oews_code(u.s18, cfg)
    u = u.drop_duplicates(["unit", "occ"])
    agg = "mean" if cfg["merge"] == "mean" else "max"
    return u.groupby("occ")["value"].agg(agg)


_CACHE = {}
BASE_KEYS = ["merge", "hybrid", "sml_file", "eloundou", "fo_broad", "fo_map", "gmyrek_score", "wage"]


def build(cfg=None):
    c = dict(DEFAULTS)
    c.update(cfg or {})
    key = tuple(c[k] for k in BASE_KEYS)
    if key not in _CACHE:
        w = wages(c)
        df = w.copy()
        for m in MEASURES:
            df[m] = combine(BUILDERS[m](c), c)
        df["ln_wage"] = np.log(df.a_median)
        _CACHE[key] = df
    return finish(_CACHE[key], c)


def minmax(s, ref):
    lo, hi = ref.min(), ref.max()
    return (s - lo) / (hi - lo)


def finish(df, c):
    """Apply the sample rule, normalise and average. df has columns MEASURES and ln_wage."""
    df = df.copy()
    has_wage = df.ln_wage.notna()
    complete = has_wage & df[MEASURES].notna().all(axis=1)
    df["in_sample"] = complete if c["sample"] == "complete" else has_wage
    for m in MEASURES:
        ref = df.loc[df.in_sample, m] if c["norm_sample"] == "same" else df[m]
        df["n_" + m] = minmax(df[m], ref.dropna())
    ncols = ["n_" + m for m in MEASURES]
    if c["mean_rule"] == "complete":
        df["mean_norm"] = df[ncols].mean(axis=1, skipna=False)
    else:
        df["mean_norm"] = df[ncols].mean(axis=1, skipna=True)
    return df

"""Table 1 of del Rio-Chanona et al. (2025): correlation between log median wage and each AI exposure
measure across 2018 SOC occupations (OEWS May 2021 codes), with the choices frozen on Table 2
(out/frozen_choices.json). Writes out/table1_ours.csv and out/checks.txt.

Run: python3 code/table1.py            (frozen choices)
     python3 code/table1.py --diag     (also out/diagnostics.csv; never used for the match)
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as b  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")

PRINTED = {  # Table 1, TXT lines 1157 to 1173 (PDF page 21)
    "frey_osborne": -0.5576, "sml": -0.0741, "webb": 0.2704, "felten": 0.5375, "eloundou": 0.4243,
    "septiandri": 0.1787, "gmyrek": 0.2811, "mean_norm": 0.3043,
}
LABEL = {"frey_osborne": "Frey and Osborne (2017)", "sml": "Brynjolfsson et al. (2018)", "webb": "Webb (2020)",
         "felten": "Felten et al. (2018)", "eloundou": "Eloundou et al. (2024)", "septiandri": "Septiandri et al. (2024)",
         "gmyrek": "Gmyrek et al. (2023)", "mean_norm": "Mean normalised measures"}
COLS = list(PRINTED)


def pearson(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    xm, ym = x - x.mean(), y - y.mean()
    return float((xm * ym).sum() / math.sqrt((xm ** 2).sum() * (ym ** 2).sum()))


def p_two_sided(r, n):
    """t test of a Pearson correlation; scipy if present, else a normal approximation."""
    t = r * math.sqrt((n - 2) / (1 - r * r))
    try:
        from scipy import stats
        return float(2 * stats.t.sf(abs(t), n - 2))
    except Exception:
        return float(math.erfc(abs(t) / math.sqrt(2)))


def spearman(x, y):
    return pearson(pd.Series(x).rank().values, pd.Series(y).rank().values)


def table1(df, ycol="ln_wage", method="pearson", weights=None):
    rows = []
    for c in COLS:
        d = df.loc[df.in_sample, [c, ycol] + ([weights] if weights else [])].dropna()
        if method == "spearman":
            r = spearman(d[c], d[ycol])
        elif weights:
            w = d[weights] / d[weights].sum()
            mx, my = (w * d[c]).sum(), (w * d[ycol]).sum()
            r = float((w * (d[c] - mx) * (d[ycol] - my)).sum() /
                      math.sqrt((w * (d[c] - mx) ** 2).sum() * (w * (d[ycol] - my) ** 2).sum()))
        else:
            r = pearson(d[c], d[ycol])
        rows.append({"measure": c, "label": LABEL[c], "n": len(d), "r": r, "p": p_two_sided(r, len(d))})
    return pd.DataFrame(rows)


def main():
    cfg = json.load(open(os.path.join(OUT, "frozen_choices.json")))
    df = b.build(cfg)
    t = table1(df)
    t.to_csv(os.path.join(OUT, "table1_ours.csv"), index=False)
    lines = ["Table 1 against the paper (frozen choices: %s)" % json.dumps(cfg), ""]
    lines.append("%-28s %6s %9s %9s %8s %s" % ("measure", "N", "ours", "printed", "ratio", "within 4 percent"))
    for r in t.itertuples():
        pr = PRINTED[r.measure]
        ratio = r.r / pr
        lines.append("%-28s %6d %9.4f %9.4f %8.3f %s" % (r.label, r.n, r.r, pr, ratio,
                                                         "yes" if 0.96 <= ratio <= 1.04 else "no"))
    m = t.set_index("measure").loc["mean_norm"]
    ok = 0.96 * PRINTED["mean_norm"] <= m.r <= 1.04 * PRINTED["mean_norm"]
    lines.append("")
    lines.append("Match rule (plan, to confirm): Mean normalised measure within 4 percent of 0.3043 "
                 "(0.2921 to 0.3165), same sign. Ours %.4f: %s." % (m.r, "MATCH" if ok else "MISS"))
    n_ok = sum(0.96 <= r.r / PRINTED[r.measure] <= 1.04 for r in t.itertuples())
    lines.append("Pairs within 4 percent: %d of 8." % n_ok)
    lines.append("Signs as printed: %d of 8." % sum(np.sign(r.r) == np.sign(PRINTED[r.measure]) for r in t.itertuples()))
    open(os.path.join(OUT, "checks.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    if "--diag" in sys.argv:
        diag(cfg)


def diag(cfg):
    out = []

    def add(name, t):
        for r in t.itertuples():
            out.append({"diagnostic": name, "measure": r.measure, "n": r.n, "r": round(r.r, 4),
                        "printed": PRINTED[r.measure], "p": r.p})

    base = b.build(cfg)
    add("frozen (the match)", table1(base))
    add("Spearman", table1(base, method="spearman"))
    base2 = base.copy()
    base2["ln_mean_wage"] = np.log(base2.a_mean)
    add("log mean wage", table1(base2, ycol="ln_mean_wage"))
    add("employment weights", table1(base, weights="tot_emp"))
    for k, v in [("sample", "complete"), ("merge", "max"), ("sml_file", "alt"), ("gmyrek_score", "score_2023"),
                 ("norm_sample", "same"), ("hybrid", False), ("fo_map", "drop"), ("mean_rule", "available"),
                 ("wage", "a_median_hourly_fill"), ("eloundou", "occlevel_human_rating_beta")]:
        c = dict(cfg)
        c[k] = v
        add("%s=%s" % (k, v), table1(b.build(c)))
    pd.DataFrame(out).to_csv(os.path.join(OUT, "diagnostics.csv"), index=False)
    d = pd.DataFrame(out).pivot(index="diagnostic", columns="measure", values="r")[COLS]
    print(d.to_string())


if __name__ == "__main__":
    main()

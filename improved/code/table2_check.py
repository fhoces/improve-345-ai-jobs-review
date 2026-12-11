"""Block check on Table 2 of the paper (TXT lines 1205 to 1338, PDF page 22): the five most exposed
occupations per measure with their printed values. Run over a grid of the unstated switches, before
Table 1 is computed, and write out/table2_check.txt and out/table2_grid.csv.

Check per column (cannot fail by chance on a correct program, ties allowed):
  (a) each printed occupation is in the sample with a value that rounds to the printed value;
  (b) no other occupation in the sample has a rounded value above the fifth printed value.
"""
import itertools
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as b  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")

# column -> list of (OEWS code, printed title, printed value); codes checked against OEWS titles below
TABLE2 = {
    "frey_osborne": [("43-9021", "Data Entry Keyers", 0.99), ("13-2053", "Insurance Underwriters", 0.99),
                     ("25-4031", "Library Technicians", 0.99), ("13-2082", "Tax Preparers", 0.99),
                     ("41-9041", "Telemarketers", 0.99)],
    "sml": [("39-6012", "Concierges", 3.90), ("17-3013", "Mechanical Drafters", 3.90),
            ("43-4011", "Brokerage Clerks", 3.78), ("43-3041", "Gambling Cage Workers", 3.77),
            ("43-9071", "Office Machine Operators, Except Computer", 3.74)],
    "webb": [("17-2121", "Marine Engineers and Naval Architects", 100.00),
             ("51-8031", "Water and Wastewater Treatment Plant and System Operators", 100.00),
             ("19-2011", "Astronomers", 100.00), ("19-2012", "Physicists", 100.00),
             ("19-2021", "Atmospheric and Space Scientists", 100.00)],
    "felten": [("29-9092", "Genetic Counselors", 1.53), ("13-2061", "Financial Examiners", 1.53),
               ("15-2011", "Actuaries", 1.52), ("13-2031", "Budget Analysts", 1.50),
               ("43-3061", "Procurement Clerks", 1.49)],
    "eloundou": [("19-3022", "Survey Researchers", 0.84), ("27-3091", "Interpreters and Translators", 0.82),
                 ("27-3031", "Public Relations Specialists", 0.81), ("27-3043", "Writers and Authors", 0.79),
                 ("19-1011", "Animal Scientists", 0.78)],
    "septiandri": [("29-2031", "Cardiovascular Technologists and Technicians", 0.64),
                   ("27-4014", "Sound Engineering Technicians", 0.57),
                   ("29-2033", "Nuclear Medicine Technologists", 0.53), ("53-2021", "Air Traffic Controllers", 0.52),
                   ("29-2035", "Magnetic Resonance Imaging Technologists", 0.52)],
    "gmyrek": [("43-9021", "Data Entry Keyers", 0.70), ("43-9022", "Word Processors and Typists", 0.65),
               ("43-3021", "Billing and Posting Clerks", 0.64), ("43-4141", "New Accounts Clerks", 0.64),
               ("43-4131", "Loan Interviewers and Clerks", 0.64)],
    "mean_norm": [("43-9021", "Data Entry Keyers", 0.76), ("19-2021", "Atmospheric and Space Scientists", 0.75),
                  ("13-2041", "Credit Analysts", 0.75), ("15-1251", "Computer Programmers", 0.73),
                  ("43-5032", "Dispatchers, Except Police, Fire, and Ambulance", 0.73)],
}
DIGITS = 2


def check_column(df, col, printed):
    s = df.loc[df.in_sample, col].dropna().round(DIGITS)
    found = []
    for code, _, val in printed:
        v = s.get(code)
        found.append((code, None if v is None else float(v), val, v is not None and abs(v - val) < 1e-9))
    fifth = min(v for _, _, v in printed)
    codes = {c for c, _, _ in printed}
    above = s[(s > fifth + 1e-9) & ~s.index.isin(codes)]
    ok = all(f[3] for f in found) and len(above) == 0
    return ok, found, above


def score(df):
    res = {}
    for col, printed in TABLE2.items():
        ok, found, above = check_column(df, col, printed)
        res[col] = (ok, sum(f[3] for f in found), len(above), sum(f[1] is None for f in found))
    return res


GRID = {
    "sample": ["complete", "per_measure"],
    "merge": ["mean", "max"],
    "hybrid": [True, False],
    "sml_file": ["occ_sml", "alt"],
    "norm_sample": ["same", "own"],
    "mean_rule": ["complete", "available"],
    "fo_map": ["map", "drop"],
    "gmyrek_score": ["score_2023", "score_2025"],
}


def main():
    # titles of the printed codes against the OEWS file
    w = b.wages(b.DEFAULTS)
    lines = ["Table 2 codes against OEWS May 2021 titles:"]
    for col, printed in TABLE2.items():
        for code, title, _ in printed:
            t = w.title.get(code, "MISSING")
            lines.append("  %s %s | printed: %s | OEWS: %s" % (col, code, title, t))
    # Eloundou column variants, each scored on its own Table 2 column (default other switches)
    lines.append("")
    lines.append("Eloundou et al. variants (default switches otherwise): column pass, printed matched, others above")
    for v in b.eloundou_variants():
        df = b.build({"eloundou": v})
        ok, found, above = check_column(df, "eloundou", TABLE2["eloundou"])
        lines.append("  %-28s pass=%s matched=%d above=%d  %s" % (v, ok, sum(f[3] for f in found), len(above),
                                                                ["%s:%s" % (f[0], f[1]) for f in found]))
    # Gmyrek et al. score columns of the first author's 2025 file, scored on their own Table 2 column
    lines.append("")
    lines.append("Gmyrek et al. score columns (per_measure sample): column pass, printed matched, others above")
    for v in ["score_2023", "score_2025", "predicted_score_2025_gpt4o", "predicted_score_2025_gemini"]:
        df = b.build({"gmyrek_score": v, "sample": "per_measure"})
        ok, found, above = check_column(df, "gmyrek", TABLE2["gmyrek"])
        lines.append("  %-28s pass=%s matched=%d above=%d  %s" % (v, ok, sum(f[3] for f in found), len(above),
                                                                ["%s:%s" % (f[0], f[1]) for f in found]))
    # grid of the other switches
    rows = []
    keys = list(GRID)
    for combo in itertools.product(*[GRID[k] for k in keys]):
        cfg = dict(zip(keys, combo))
        df = b.build(cfg)
        sc = score(df)
        row = dict(cfg)
        row["n_sample"] = int(df.in_sample.sum())
        for col, (ok, m, a, lost) in sc.items():
            row[col + "_pass"] = ok
            row[col + "_matched"] = m
            row[col + "_above"] = a
        # refinement recorded in choices.tsv before Table 1 was computed: a combination that drops any
        # occupation Table 2 prints from the sample contradicts Table 2 and is not eligible
        row["entries_lost"] = sum(v[3] for v in sc.values())
        row["eligible"] = row["entries_lost"] == 0
        row["columns_passed"] = sum(v[0] for v in sc.values())
        row["entries_matched"] = sum(v[1] for v in sc.values())
        # ties that Table 2 cannot break go to the defaults declared in the plan
        row["n_defaults"] = sum(cfg[k] == b.DEFAULTS[k] for k in cfg)
        rows.append(row)
    g = pd.DataFrame(rows).sort_values(["eligible", "columns_passed", "entries_matched", "n_defaults"],
                                       ascending=False)
    g.to_csv(os.path.join(OUT, "table2_grid.csv"), index=False)
    best = g.iloc[0]
    lines.append("")
    lines.append("Grid of %d switch combinations; best: %s" % (len(g), {k: best[k] for k in keys}))
    lines.append("  columns passed %d of 8, entries matched %d of 40" % (best.columns_passed, best.entries_matched))
    lines.append("  eligible combinations (no printed occupation lost): %d of %d" % (g.eligible.sum(), len(g)))
    lines.append("  eligible combinations reaching that score: %d (tie broken by the plan's defaults)" % (
        (g.eligible & (g.columns_passed == best.columns_passed) & (g.entries_matched == best.entries_matched)).sum()))
    # detail of the best combination
    df = b.build({k: (bool(best[k]) if k == "hybrid" else best[k]) for k in keys})
    lines.append("")
    lines.append("Detail for the best combination (code: ours vs printed; others above the fifth value):")
    for col, printed in TABLE2.items():
        ok, found, above = check_column(df, col, printed)
        lines.append("  %s pass=%s" % (col, ok))
        for code, ours, val, hit in found:
            lines.append("    %s ours=%s printed=%.2f %s" % (code, ours, val, "ok" if hit else "MISS"))
        for code, v in above.sort_values(ascending=False).head(8).items():
            lines.append("    above: %s %s = %.2f" % (code, w.title.get(code, ""), v))
    open(os.path.join(OUT, "table2_check.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

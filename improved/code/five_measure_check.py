"""One pre-named reading of "Five distinct exposure measures are analysed" (TXT line 1140), tested after
Table 1 was seen: the Mean Normalised Measure without Frey and Osborne and without Brynjolfsson et al.
Scored only on Table 2's mean column. Never used for the match. Appends to out/diagnostics.csv only if
it passes Table 2."""
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as b  # noqa: E402
import table1 as t1  # noqa: E402
import table2_check as t2  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
cfg = json.load(open(os.path.join(OUT, "frozen_choices.json")))
df = b.build(cfg).copy()
five = ["webb", "felten", "eloundou", "septiandri", "gmyrek"]
df["mean_norm"] = df[["n_" + m for m in five]].mean(axis=1, skipna=False)
ok, found, above = t2.check_column(df, "mean_norm", t2.TABLE2["mean_norm"])
lines = ["Five-measure mean (no Frey and Osborne, no SML), tested after Table 1 was seen, Table 2 mean column:",
         "  pass=%s matched=%d of 5, others above the fifth value=%d" % (ok, sum(f[3] for f in found), len(above))]
for code, ours, val, hit in found:
    lines.append("  %s ours=%s printed=%.2f %s" % (code, ours, val, "ok" if hit else "MISS"))
if ok:
    r = t1.table1(df).set_index("measure").loc["mean_norm"]
    lines.append("  passes Table 2; its Table 1 value %.4f (diagnostic only, tested after Table 1 was seen)" % r.r)
    d = pd.read_csv(os.path.join(OUT, "diagnostics.csv"))
    d = pd.concat([d, pd.DataFrame([{"diagnostic": "five-measure mean, tested after Table 1 was seen",
                                     "measure": "mean_norm", "n": int(r.n), "r": round(r.r, 4),
                                     "printed": 0.3043, "p": r.p}])])
    d.to_csv(os.path.join(OUT, "diagnostics.csv"), index=False)
else:
    lines.append("  fails Table 2: not carried to Table 1")
open(os.path.join(OUT, "five_measure_check.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

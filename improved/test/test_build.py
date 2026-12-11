"""Tests on made-up inputs with answers known in closed form. Results are written as passed or failed
only (test/RESULT.txt). No number from these files is a result of the analysis."""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
import build as b  # noqa: E402
import table1 as t1  # noqa: E402
import table2_check as t2  # noqa: E402

results = []


def check(name, cond):
    results.append((name, bool(cond)))


# 1. merge of two source units into one code: mean of 0.2 and 0.6 is 0.4; a repeated unit counts once
u = pd.read_csv(os.path.join(HERE, "made_up_units.csv"), skiprows=1, dtype={"s18": str})
cfg = dict(b.DEFAULTS, hybrid=False)
m = b.combine(u, cfg)
check("merge mean of two units", abs(m["11-0001"] - 0.4) < 1e-12)
check("repeated unit counted once", abs(m["11-0002"] - 0.9) < 1e-12)
check("merge max", abs(b.combine(u, dict(cfg, merge="max"))["11-0001"] - 0.6) < 1e-12)

# 2. hybrid OEWS code: 13-1021 and 13-1022 go to 13-1020
h = b.to_oews_code(pd.Series(["13-1021", "13-1022", "15-2011"]), dict(b.DEFAULTS, hybrid=True))
check("hybrid mapping", list(h) == ["13-1020", "13-1020", "15-2011"])

# 3. min-max scaling of known values
s = pd.Series([2.0, 4.0, 6.0])
check("minmax", np.allclose(b.minmax(s, s).values, [0.0, 0.5, 1.0]))

# 4. Pearson: exactly linear data gives 1, the reversed series gives -1
x = np.arange(10, dtype=float)
check("pearson linear = 1", abs(t1.pearson(x, 3 * x + 2) - 1) < 1e-12)
check("pearson reversed = -1", abs(t1.pearson(x, -x) + 1) < 1e-12)

# 5. Table 2 check: a tie at the fifth value passes, an outsider above the fifth value fails
printed = [("A", "a", 0.9), ("B", "b", 0.8), ("C", "c", 0.7), ("D", "d", 0.6), ("E", "e", 0.5)]
base = pd.DataFrame({"col": [0.9, 0.8, 0.7, 0.6, 0.5, 0.5, 0.1], "in_sample": True},
                    index=list("ABCDEFG"))
ok_tie, _, _ = t2.check_column(base, "col", printed)
check("tie at the fifth value passes", ok_tie)
out = base.copy()
out.loc["G", "col"] = 0.55
ok_out, _, above = t2.check_column(out, "col", printed)
check("outsider above the fifth value fails", (not ok_out) and list(above.index) == ["G"])
miss = base.drop(index="C")
ok_miss, found, _ = t2.check_column(miss, "col", printed)
check("missing printed occupation fails", (not ok_miss) and found[2][1] is None)

# 6. Frey and Osborne parser on a made-up appendix: ranks, label line, page break
b.INP = HERE
fo = b.frey_osborne_raw()
check("parser rows", list(fo["rank"]) == [1, 2, 3])
check("parser codes", list(fo.soc10) == ["11-1111", "22-2222", "33-3333"])
check("parser labels", fo.label.isna().tolist() == [True, False, False])

lines = ["%s: %s" % (n, "passed" if ok else "failed") for n, ok in results]
lines.append("ALL: %s" % ("passed" if all(ok for _, ok in results) else "failed"))
open(os.path.join(HERE, "RESULT.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

# Improvement report: AI and jobs. A review of theory, estimates, and evidence

| | |
|---|---|
| Study | AI and jobs. A review of theory, estimates, and evidence |
| Authors | R. Maria del Rio-Chanona, Ekkehard Ernst, Rossana Merola, Daniel Samaan and Ole Teutloff, 2025 |
| Version used | arXiv 2509.15265, version 1 (22 September 2025) |
| Census score before | 3 of 7: method described in detail, no code or data published (scored on Table 1) |
| Census score after | 5 of 7: the whole chain runs from public files and does not match; marks "our code", "public files of the measures' authors and BLS, prepared by us", "Frey and Osborne parsed from their printed appendix", "the SML file from a copy in another package", "the Gmyrek 2025 index in place of the cited 2023 scores" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 9.71 dollars at list prices (search, plan, code and checks) |

## 1. Summary
Table 1 of this review correlates the log median wage of US occupations with seven AI exposure measures and their mean.
The authors published no code or data, but every input is public. This repository rebuilds the table. All eight signs
agree; two of the eight correlations fall within 4 percent of the printed ones; the mean measure, the table's summary,
comes out at 0.254 against the printed 0.304. The study moves from 3 to 5 of 7.

## 2. What the authors published
The paper only. See `original/README.md`.

## 3. What was improved
Code that brings each measure to the occupation codes of the BLS wage file, merges median wages, normalises each
measure and averages them (`build.py`); a check against Table 2, the five most exposed occupations per measure with
printed values (`table2_check.py`); Table 1 with the choices fixed on Table 2 (`table1.py`).

## 4. How it was checked
Table 2 was checked first, and the open choices were fixed on it before Table 1 was computed: 38 of its 40 printed
values matched. It also settled which editions the paper used (the 2021 AIOE, and the 2025 Gmyrek index, not the 2023
scores the paper cites). Then Table 1, computed once:

| Measure | Ours | Printed |
|---|---|---|
| Frey and Osborne | -0.577 | -0.558 |
| Brynjolfsson and others | -0.052 | -0.074 |
| Webb | 0.301 | 0.270 |
| Felten and others | 0.548 | 0.538 |
| Eloundou and others | 0.455 | 0.424 |
| Septiandri and others | 0.135 | 0.179 |
| Gmyrek and others | 0.327 | 0.281 |
| **Mean normalised measure** | **0.254** | **0.304** |

No choice was changed after Table 1 was seen. Other readings, kept as diagnostics only, put the mean between 0.215 and
0.272. The printed significance stars do not fit our data (one correlation printed as significant has p = 0.15 here),
which suggests the authors' sample or one of their files differs from ours. Tests on made-up files with answers known in
closed form all pass. The census project ran the chain again from a separate copy, with the same outputs.

## 5. What it does not do
It does not match Table 1, and does not find the cause. Two occupations that appear in our Table 2 ranking but not in
the printed one are unexplained.

## 6. Choices the paper does not state
All in `improved/out/choices.tsv`, each with a switch: the sample (every occupation with a wage, 807), how several
source units reaching one code are merged (mean), how the OEWS aggregated codes are mapped, normalisation over each
measure's own codes, Pearson correlation.

## 7. How to get the data
All public; see the README and `improved/inputs/SOURCES.tsv`.

## 8. How to run it
See `improved/README.md`.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/out/`: our outputs, checks
and choices. `improved/test/`: the tests. `improved/inputs/SOURCES.tsv`: every input with its source and hash.

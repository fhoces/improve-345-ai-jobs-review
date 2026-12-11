# Code for Table 1 of "AI and jobs. A review of theory, estimates, and evidence"

del Rio-Chanona, Ernst, Merola, Samaan and Teutloff, arXiv 2509.15265 v1 (September 2025), section 3.6.1.
Table 1 correlates the log median wage of US occupations (2018 SOC) with seven published AI exposure
measures and their "Mean Normalised Measure". The authors published no code and no data. This folder
holds code written from the paper (2026-12-10) that rebuilds the table from public files.
The plan is improve/plans/345.md in the census project.

## Layout

- inputs/: one folder per source, copied from the project's external disk. inputs/SOURCES.tsv gives each
  file's origin, public source and sha256. Nothing was downloaded from the web.
- code/build.py: brings each measure to the occupation codes of the BLS OEWS national file of May 2021
  (2018 SOC, with the OEWS's 12 aggregated codes), merges median wages, normalises each measure to 0..1 and
  averages them. Every choice the paper leaves open is a switch (DEFAULTS at the top of the file).
- code/table2_check.py: the block check on Table 2 (five most exposed occupations per measure, printed
  values), over a grid of switches, run before Table 1. Writes out/table2_check.txt and out/table2_grid.csv.
- code/table1.py: Table 1 with the choices frozen on Table 2 (out/frozen_choices.json). Writes
  out/table1_ours.csv and out/checks.txt; with --diag also out/diagnostics.csv (never used for the match).
- code/five_measure_check.py: one reading of "Five distinct exposure measures" (paper line 1140), tested
  on Table 2 only, after Table 1 was seen. Writes out/five_measure_check.txt.
- test/test_build.py: tests on made-up files with answers known in closed form; test/RESULT.txt.
- out/choices.tsv: every choice, the options, what was chosen, why, and the paper line.
- out/input_checks.txt: counts per source and the check of the Frey and Osborne parse.

## How to run

Python 3 with pandas, numpy, openpyxl (Excel files) and scipy (p values; a normal approximation is used if
scipy is missing). From this folder:

    python3 code/table2_check.py
    python3 code/table1.py --diag
    python3 code/five_measure_check.py
    python3 test/test_build.py

## Switches (build.py DEFAULTS; frozen values in out/frozen_choices.json)

merge (mean or max of source units reaching one code), hybrid (map into OEWS aggregated codes), sml_file
(two copies of the SML occupation file), eloundou (variant of Eloundou et al.), fo_broad and fo_map (Frey
and Osborne codes that are not 2010 SOC detailed codes), gmyrek_score (column of the Gmyrek file), sample
(complete cases or each measure with a wage), norm_sample, mean_rule, wage.

## Where the inputs come from (all public)

- Frey and Osborne (2017): the appendix of their article (Technological Forecasting and Social Change 114),
  parsed from its text.
- Brynjolfsson, Mitchell and Rock (2018): occupation SML scores, a copy in the replication package of
  Acemoglu, Autor, Hazell and Restrepo; the raw crowd files are on openICPSR (project 114436).
- Webb (2020): exposure by occ1990dd and the O*NET to occ1990dd crosswalk, from the author's data page.
- Felten, Raj and Seamans (2021): AIOE_DataAppendix.xlsx, github.com/AIOE-Data/AIOE.
- Eloundou et al. (2024): full_labelset.tsv and occ_level.csv, github.com/openai/GPTs-are-GPTs.
- Septiandri, Constantinides and Quercia (2024): datasets/2022/aii.csv, github.com/aliakbars/occupational-ai-impact.
- Gmyrek et al.: github.com/pgmyrek/2025_GenAI_scores_ISCO08 (score_2025 is the column Table 2 identifies;
  score_2023 holds the 2023 scores).
- Crosswalks: BLS ISCO-08 to 2010 SOC; O*NET-SOC 2010 to 2019 taxonomy crosswalk (O*NET Resource Center).
- Wages: BLS OEWS national file, May 2021, as shipped in Eloundou et al.'s repository.

## Result (2026-12-10)

The chain runs. Table 2 identified the variants of three measures. The main output, the correlation of the
Mean Normalised Measure with log median wages, is not within 4 percent of the printed value: see
out/checks.txt.

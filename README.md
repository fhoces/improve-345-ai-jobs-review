# Improvement of "AI and jobs. A review of theory, estimates, and evidence" (del Rio-Chanona, Ernst, Merola, Samaan and Teutloff)

arXiv 2509.15265, version 1 (22 September 2025).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and our outputs, and no input data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code or data | (nothing of the authors' to copy) |
| `improved/` | Python code that rebuilds Table 1 (and checks Table 2 first) from the public files of the seven exposure measures and the BLS wage file; our outputs; the list of choices; tests | the census project |

## How to get the data

Every input is a public file of the measures' own authors or of BLS. Each is listed with its public source and sha256
in `improved/inputs/SOURCES.tsv`: Frey and Osborne (2017, printed appendix), Brynjolfsson, Mitchell and Rock (SML),
Webb, Felten, Raj and Seamans (AIOE), Eloundou and others, Septiandri and others, Gmyrek and others (2025 index), the
ISCO to SOC and SOC 2010 to 2018 crosswalks, and the BLS OEWS national file of May 2021.

## Running

Python 3 with pandas, numpy, openpyxl and scipy. Put the inputs in `improved/inputs/` as listed, then follow
`improved/README.md`. The census project ran the chain again from a separate copy: Table 1, Table 2's check and the
diagnostics came out byte-identical.

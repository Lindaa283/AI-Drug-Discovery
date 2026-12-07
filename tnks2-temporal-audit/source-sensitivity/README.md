# How much does the TNKS2 audit depend on one publication?

Xiaofan Wang · 7 December 2026

The original audit traced earlier quantitative TNKS2 measurements for 100 of the 305 later-group compounds. To test how much that result depends on any one source, this follow-up removes each of the 39 cited DOIs in turn and recounts the distinct compounds with surviving evidence. Multiple assays, activities or repeated values from the same DOI count as a single source per compound.

| Evidence in the later group | All sources | After removing the most influential DOI |
|---|---:|---:|
| At least one earlier quantitative measurement | 100 of 305 | 79 of 305 |
| At least one earlier measurement with an identical reported concentration | 91 of 305 | 70 of 305 |

Eighty of the 100 matched compounds have evidence linked to one DOI in this collection. The other 20 have two or more. One paper is the sole source for 21 compounds, each with a matching concentration. Removing any other individual DOI leaves at least 88 compounds with an earlier measurement. [Most influential source](https://doi.org/10.1021/acs.jmedchem.1c00800)

This sensitivity check measures dependence on cited documents. A review can repeat a measurement from an earlier paper, so multiple DOIs can refer to the same experiment. The counts also depend on ChEMBL coverage and the original matching criteria. The model's training membership remains unknown.

## Reproduce the table

Run the following command from this directory with Python 3. It reads the published evidence, groups by full InChIKey and normalized DOI, and writes one row per omitted DOI. The two remaining-count columns always use the full 305-compound cohort.

```sh
python check_sources.py > reproduced.csv
diff by_doi.csv reproduced.csv
```

[All 39 omissions](by_doi.csv) · [Input evidence](../results/historical_evidence.csv) · [Original analysis and data attribution](../README.md) · [Archived original study](https://archive.softwareheritage.org/swh:1:dir:9bbd0ae28ddba5d1ba4ba8200476a73ebdc530cd)

OpenAI Codex performed the computation and assisted with drafting. The script uses the project's [MIT licence](../LICENSE). The table derived from ChEMBL retains [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

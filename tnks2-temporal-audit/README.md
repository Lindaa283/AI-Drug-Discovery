# Prior public evidence in a time-split TNKS2 benchmark

An exploratory, single-target reanalysis prepared with OpenAI Codex on 7 December 2026. A bilingual PDF accompanies the archive. Computation, record matching and drafting were performed by AI. Human scientific review is pending.

## What the audit found

Of 305 TNKS2 compounds placed in the later date group of the published benchmark, 100 matched a same-target quantitative IC₅₀ linked by ChEMBL to a publication dated 2022 or earlier. For 91 compounds at least one reported concentration also matched exactly. In the 268-compound ranking panel, the top two Boltz-2 picks, TA-92 and TA-91, already had publicly released human TNKS2 crystal structures in 2016. After excluding 95 panel entries with historical matches, the rank correlation on the remaining 173 was 0.884 for Boltz-2 versus 0.586 for five-neighbour retrieval. These are retrospective comparisons. Training membership and prospective accuracy remain unresolved.

- [Read the bilingual research note (PDF)](TNKS2_Temporal_Audit.pdf)
- [Inspect the complete 305-row audit](results/all_B2_audit.csv) · [trace matches to source DOIs and assay identifiers](results/historical_evidence.csv)
- [Check the two leading compounds](data/leading_pair_sources.csv) · [compare models after exclusions](results/dated_exclusions.csv)
- [Reuse the analysis code under MIT](LICENSE) · [data and report licences](#reuse)

## Reproduce the analysis

Use Python 3.12. Install the packages in requirements.txt, then run the following in the extracted directory. The two analyses work offline.

    python -m pip install -r requirements.txt
    python analysis.py
    python check_dates.py

Read results/all_B2_audit.csv for all 305 later-group records, including unmatched cases. In results/historical_evidence.csv, filter source_row to a benchmark row, follow the DOI, then check the ChEMBL activity and assay identifiers. Row numbers begin at 1 for the first data row after the CSV header. A row is a deposited ligand string. All 305 B2 rows have distinct full standard InChIKeys. Sources and versions are listed below.

## Chronology

The time split is the benchmark authors' B1/B2 division at June 2023. The audit uses ChEMBL 37 retrieved in December 2026. It filters by the publication year of the linked DOI-bearing document, allowing 2022 and earlier. Publications include reviews as well as original research. The public date of the cited evidence and the date of curation in ChEMBL are different. The result concerns prior reports of the same ligand–target pair. An assay may use a different construct, substrate or protocol. A shared numerical value does not establish common provenance. Unknown publication dates, patents, January–May 2023, other resources and assay types are outside the systematic search.

The historical target is CHEMBL6154, human TNKS2. Eligible activities have a numeric, positive, exact-relation IC50 in nM and no ChEMBL data-validity warning. The full standard InChIKey retains the stereochemical layer represented in the source and can normalize some tautomer differences. An independent canonical isomeric SMILES check appears in the evidence table. Exact concentration matching compares decimal nM values against every listed measurement in a benchmark row, before averaging. A historical identity is counted once across all papers. Overlapping matches to the same DOI are not independent confirmations.

For the two leading identities, the separately curated source table in data/leading_pair_sources.csv gives the PDB and BindingDB pages and the source publication. These two examples were investigated after ranking. They illustrate the full-cohort audit. Public records do not reveal which training examples a particular checkpoint saw.

## Model comparison

The source CSV contains 832 B1 and 305 B2 records. Of 274 quantifiable B2 rows, 273 also have a finite model score. Five share a full standard InChIKey with a B1 row, including reference entries without a usable label. This leaves 268 distinct later candidates for the paired comparisons. The historical comparator uses 776 B1 records with finite experimental pIC50. B1 assignments come from the deposit; per-measurement dates are not available in that table. The deposited model score is used as supplied (negated so a greater score indicates greater predicted potency). No Boltz-2 model was fitted or rerun.

The main retrieval method uses an achiral radius-2, 2,048-bit Morgan fingerprint, Tanimoto similarity, and the equally weighted mean experimental pIC50 of five nearest B1 ligands. At the fifth-neighbour boundary, tied neighbours split the remaining weight. Rank comparisons use average ranks. Shortlist overlap uses fractional membership at a tied selection boundary. For the primary top-ten comparison, both predicted lists have a clear boundary and neither includes the two molecules tied for tenth place experimentally.

results/dated_exclusions.csv shows a reranking for each subset. Removing the 95 date-matched members of the 268-candidate panel leaves 173, whose histories remain unresolved by this specific screen. The dated-only comparator uses the 534 identities in the eligible ChEMBL literature pool. For each identity it takes the median pIC50 over distinct recorded concentrations. The scaffold interval resamples 131 exact Bemis–Murcko scaffolds with replacement, preserving paired scores within scaffold. It is descriptive, conditional on this dataset, and does not model all correlations between analog series or sources.

## Files and attribution

- data/TNKS2_bindingDB.csv is the unmodified Wan, Zhang, Xue and Coveney Zenodo version 2 file, MD5 77a7e6894646291dda626c846b773ea1. https://doi.org/10.5281/zenodo.21041917 (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Benchmark article https://doi.org/10.1021/acs.jctc.6c01334, notably Fig. 8 and the discussion of shared chemical space.
- data/chembl_activities.json, data/chembl_documents.json and data/chembl_status.json are saved API responses (paginated results combined for the first two files). The request parameters are in data/chembl_queries.txt. ChEMBL, EMBL-EBI, https://www.ebi.ac.uk/chembl/ and https://www.ebi.ac.uk/chembl/api/data/status.json. ChEMBL source data and the derived historical evidence tables are distributed under CC BY-SA 3.0, https://creativecommons.org/licenses/by-sa/3.0/. Changes include filtering records, computing identifiers, joining sources, and comparing measurements.
- data/leading_pair_sources.csv supplies structure IDs and literature links for the two inspected examples. Their original article is https://doi.org/10.1021/acs.jmedchem.6b01574.
- results/later_predictions.csv contains full scores and shortlist weights. results/method_comparison.csv, results/scaffold_subsets.csv and results/summary.json contain the primary comparison and sensitivity checks. results/dated_exclusions.csv, results/date_summary.json and results/dated_baseline_predictions.csv contain the chronological exclusions and the alternative historical reference. Original data are retained separately.

## Reuse

The MIT licence in this directory applies to the two Python analysis scripts. The research note and original explanatory text are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribute the TNKS2 Temporal Audit project at this repository, with its AI-assistance disclosure. Data originating from ChEMBL and the tables derived from those data retain [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The original Zenodo benchmark retains [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and attribution to Wan, Zhang, Xue and Coveney. Linked external papers retain their own terms.

To cite this project, use the title *Prior public evidence in a time-split TNKS2 benchmark*, the project URL, and the full Git commit identifier for the version used. The Zenodo DOI in the data attribution belongs to the source benchmark.

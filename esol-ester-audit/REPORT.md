# A seven-compound identity cycle in the ESOL solubility benchmark

Public technical report · 7 December 2026 · AI-assisted computational audit

## Abstract

A solubility benchmark can contain the expected molecules while pairing a measurement with the wrong structural record. A comparison of names and supplied SMILES strings identified 27 simple straight-chain esters in the 1,128-row DeepChem ESOL table. Eight names disagreed with the encoded structures. Seven formed a closed permutation, preserving the inventory of those seven molecules. The same assignments appeared in a separate public copy of the Delaney data. For six compounds with selected literature values in mol/L or g/L, the historical measurements were closer to the ESOL values matched by name in every case. Differences in measurement conditions and possible shared sources limit this comparison. The audit identifies specific rows for provenance review and provides a reproducible way to find them.

## The seven rows can pass an inventory check

Each row below links its reported name to the identity obtained by reading its SMILES. Reading down the first seven rows follows the cycle. The final structure in that block returns to methyl butyrate. The eighth mismatch ends at butyl formate, which has no named row in the selected set.

| CSV line | Reported name | Identity encoded by SMILES | C atoms¹ |
|---|---|---|---|
| 63 | Methyl butyrate | Propyl propanoate | 5 → 6 |
| 632 | Propyl propanoate | Methyl pentanoate | 6 → 6 |
| 611 | Methyl pentanoate | Ethyl butyrate | 6 → 6 |
| 637 | Ethyl butyrate | Pentyl propanoate | 6 → 8 |
| 76 | Pentyl propanoate | Ethyl pentanoate | 8 → 7 |
| 330 | Ethyl pentanoate | Propyl butyrate | 7 → 7 |
| 379 | Propyl butyrate | Methyl butyrate | 7 → 5 |
| 577 | Butyl acetate | Butyl formate | 6 → 5 |

¹ Total carbon atoms implied by name → SMILES. CSV lines count the header as line 1. Five disagreements change the molecular formula. Three conserve the formula while changing how the ester carbon atoms are distributed. A formula or mass check alone would miss those three.

# Which identity fits the measurement?

## A named compound appears twice in different roles

DeepChem line 379 gives propyl butyrate a measured logS of −1.92 and the string CCCC(=O)OC. The string contains a four-carbon acid residue and a one-carbon alcohol residue, making it methyl butyrate. The row actually named methyl butyrate carries −0.82. The difference is 1.10 log units, equivalent to a factor of 12.6 in molar solubility. NIST lists different formulas for the two compounds [4].

Historical measurements compiled by IUPAC put methyl butyrate at 0.1528 mol/L at 21 °C (logS −0.816), and propyl butyrate at 0.0124 mol/L at 17 °C (logS −1.907) [5]. Each value is consistent with the ESOL row bearing its chemical name. The benchmark gives no row-level temperature or measurement citation, so exact experimental provenance remains open.

## Cross-checks in the seven-member cycle

| Chemical identity | T (°C) | Literature logS | ESOL, name match | ESOL, structure match |
|---|---|---|---|---|
| Methyl butyrate | 21 | −0.816 | −0.82 | −1.92 |
| Propyl butyrate | 17 | −1.907 | −1.92 | −1.75 |
| Ethyl butyrate | 22 | −1.275 | −1.28 | −1.36 |
| Pentyl propanoate | 25 | −2.201 | −2.25 | −1.28 |
| Ethyl pentanoate | 25 | −1.741 | −1.75 | −2.25 |
| Propyl propanoate | 25 | −1.315 | −1.34 | −0.82 |

Entries are illustrative individual literature determinations [5]. All six are within 0.050 log units of the name-matched value. For the seventh compound, methyl pentanoate, two studies in the same compilation give 0.06 and 0.53 g per 100 g solution at 20 and 19.5 °C, respectively [5]. This comparison retains those conflicting measurements in their reported units. It does not choose between the two nearby ESOL assignments (−1.36 and −1.34).

## Consequence for one simple predictor

A least-squares fit to the 19 agreeing rows gave predicted logS = 1.8083 − 0.52035 × total carbon atoms. The eight disputed rows were excluded from fitting. On those eight, the same equation gave mean absolute errors of 0.480 log units using the supplied structures and 0.058 using the named identities. The five formula-changing rows account for the difference. This calculation tests the effect of one input assignment on an intentionally simple model within this chemical series.

# Methods, provenance and limits

## A family that can be audited by inspection

The primary input was the DeepChem CSV [1,2]. Names were lowercased and matched to a two-word vocabulary for unbranched alkyl alkanoates, including common synonyms such as butyrate and laurate. A separate SMILES rule counted carbons on each side of the ester oxygen in the three linear spellings present. The acid-side count includes the carbonyl carbon. Both scans selected the same 27 rows. Branched esters, cyclic esters, and molecules with additional functional groups are outside the grammar. The analysis is exploratory: the family was selected after a discrepancy was spotted.

Each ordered pair (alcohol carbons, acid carbons) identifies one structure within this restricted family. A directed edge joins the name-derived pair to the SMILES-derived pair for each disagreement. Walking these edges gives the cycle in the first table. The check applies to individual row assignments even when a group preserves its composition.

## Reproduction and scope of inference

A second scan used the 1,144-row RDKit meeting archive [3]. All 27 selected names had the same supplied SMILES and numerical measured logS as their DeepChem counterparts after whitespace cleanup. Agreement between copies shows propagation of the assignments. It does not locate the first transcription or independently validate any measurement.

For the six literature comparisons, values in g/L were divided by the molar mass of the named compound before taking log₁₀. Records were selected from accessible near-room-temperature determinations with directly convertible units. The sources and unrounded inputs are supplied. These retrospective comparisons may share underlying historical measurements with ESOL. No blind evaluation or estimate of the full benchmark error rate was performed.

## Fixed-split sensitivity check

A second analysis kept the training set, model coefficients, test set and measured solubilities fixed. Ordinary least squares used the six numeric structural descriptors in the DeepChem CSV, with an intercept. The precomputed ESOL prediction was excluded from training. All eight disputed records were held out. The 1,120 remaining records were assigned to training or test controls by a deterministic SHA-256 hash of the stripped SMILES (first eight bytes modulo five, with zero held out). This yielded 884 training records and 236 test controls. Seven cycle rows completed the test set. Line 577 was excluded from this paired test because its name-derived structure had no counterpart in the selected rows.

For the seven cycle rows, the alternative scenario substitutes the descriptor vector from the row encoding the structure implied by the compound name. The measured label stays in its original row. Both assignments are hypotheses about a historical data table. With mean absolute error in log₁₀(mol/L), the results were:

| Evaluation subset | Rows | Supplied descriptors | Name-aligned descriptors |
|---|---:|---:|---:|
| Seven-member cycle | 7 | 0.5090 | 0.2509 |
| Other test records | 236 | 0.9511 | 0.9511 |
| Combined test set | 243 | 0.9384 | 0.9309 |

Separately, reassigning only the seven entries in the CSV's published ESOL prediction column changed its MAE on all 1,128 rows from 0.69786 to 0.69598. The small overall shift shows how a recurring identity problem can be obscured in a single aggregate metric. The holdout deliberately includes every cycle member and is enriched for the phenomenon identified during exploration. These comparisons do not establish which original laboratory record belongs to each structure or provide a general-purpose performance estimate. No altered benchmark labels are released. See [the complete paired predictions](results/paired_holdout.csv) and [the analysis script](sensitivity.py).

## Sources and availability

[1] Delaney JS. ESOL: Estimating aqueous solubility directly from molecular structure. Journal of Chemical Information and Computer Sciences 44 (2004), 1000–1005. DOI 10.1021/ci034243x.

[2] Wu Z et al. MoleculeNet: A benchmark for molecular machine learning. Chemical Science 9 (2018), 513–530. DOI 10.1039/C7SC02664A. Data file: deepchem/deepchem, datasets/delaney-processed.csv.

[3] RDKit UGM 2013 archive. Notebooks/ESOL/Delaney_SupplData.smi. Both Git blob identifiers and SHA-256 checksums are recorded in the accompanying code.

[4] NIST Chemistry WebBook, SRD 69. Methyl butyrate (CAS 623-42-7) and propyl butyrate (CAS 105-66-8).

[5] IUPAC Solubility Data Series. Esters with Water, vols. 48 and 49. Individual records and page links accompany the tabulated inputs. Volume 48, printed pp. 205, 313, 332–333, 341. Volume 49, pp. 55, 61, 122.

OpenAI ChatGPT/Codex proposed the audit, retrieved public records, implemented and ran the analyses, checked the cited examples, and drafted the report. Released at the account holder’s request as a public technical report for inspection. Human validation, peer review, the origin of the mapping, and priority of discovery have not been established. The two archived copies may share the same source. Measurement conditions and the provenance of the ESOL values remain incomplete.

# ESOL ester identity audit

A row-level data-quality report for the DeepChem ESOL solubility benchmark. Eight of the 27 straight-chain esters recognised by the audit have incompatible names and supplied SMILES. Seven form a cycle, so an inventory comparison alone can miss the mismatch. Independent source lineage has not been established.

- [Read the technical report](REPORT.md) or [download the four-page PDF](ESOL_Ester_Audit.pdf)
- [Inspect all 27 audited records](results/ester_audit.csv)
- [Check the six selected experimental references](results/reference_checks.csv)
- [Inspect the fixed-split model comparison](results/sensitivity.json)

## Verify the structures in a browser

[Read the executed RDKit notebook](ESOL_Graph_Check.ipynb) · [Run the verified notebook version in Google Colab](https://colab.research.google.com/github/Lindaa283/AI-Drug-Discovery/blob/fca3f30c4a2c797a2fdd8a96412ed66dc823c472/esol-ester-audit/ESOL_Graph_Check.ipynb) · [Inspect the successful GitHub Actions run](https://github.com/Lindaa283/AI-Drug-Discovery/actions/runs/47747803136)

The notebook downloads the original DeepChem CSV by Git blob and checks its SHA-256 digest. It parses all 1,128 SMILES as molecular graphs and compares them with 144 straight-chain ester templates. Twenty-seven records match the scope by both name and structure. Eight names disagree with the encoded molecules, including three pairs with the same molecular formula. The graph-based check recovers the seven-member cycle and the separate mismatch on line 577. It uses the same source table as the first audit. Assigning the original laboratory measurements would require additional provenance.

To inspect one record, change `example_line` in the last code cell. Line 63 changes molecular formula, whereas line 632 preserves the formula and changes the identity. The public workflow re-executes the notebook when the notebook or workflow changes on the main branch.

## Reproduce

From this directory, the first command uses Python 3.9+ and its standard library. The second additionally requires NumPy. Both commands were rerun against the pinned source files before release.

```sh
python audit.py --fetch --source-dir data --out results
python sensitivity.py --source-dir data --out results
```

The audit fetches two public source files by immutable Git blob ID and verifies their SHA-256 hashes. It enumerates records with a deliberately narrow grammar for unbranched esters. The second script fits one fixed six-descriptor least-squares model and compares assignments on the same held-out records. It also recomputes an aggregate error using the original CSV's prediction column. No retraining occurs between assignments.

## Sources

- [DeepChem ESOL CSV](https://github.com/deepchem/deepchem/blob/master/datasets/delaney-processed.csv) · blob 970b0d32771f1d67175d4f4a630e13f446ba97a8.
- [RDKit meeting archive](https://github.com/rdkit/UGM_2013/blob/master/Notebooks/ESOL/Delaney_SupplData.smi) · blob 2328a1c7689a5058848d330773133882667b3260.
- [Delaney 2004](https://doi.org/10.1021/ci034243x) and [MoleculeNet](https://doi.org/10.1039/C7SC02664A).
- [Source pages, concentrations, units and temperatures](reference_inputs.csv). Two near-room-temperature determinations of methyl pentanoate differ in the [same compilation, p. 332](https://srdata.nist.gov/solubility/IUPAC/SDS-48/SDS-48.pdf#page=345) and [p. 333](https://srdata.nist.gov/solubility/IUPAC/SDS-48/SDS-48.pdf#page=346). Their units are g per 100 g solution; neither is used in the six molar comparisons.

## Publication status

Public technical report released at the account holder’s request. OpenAI ChatGPT/Codex proposed the audit, implemented and ran the code, analysed the public data and drafted the text. The publication record does not claim independent human verification, peer review, or endorsement by DeepChem or RDKit.

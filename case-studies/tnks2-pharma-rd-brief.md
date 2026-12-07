# Would this TNKS2 benchmark support a prospective discovery claim?

**AssayTrace · Pharmaceutical R&D case study · Xiaofan Wang · 7 December 2026**

This self-initiated study uses public records to answer a question a discovery team can ask before relying on a model evaluation. If a candidate appears in the later test set, what evidence about that compound and target was already public?

## What a research team can use

| Decision | Evidence from this case | Implication |
| --- | --- | --- |
| Can we describe the entire later group as previously unmeasured? | 100 of 305 distinct compounds had a quantitative TNKS2 IC₅₀ linked to a paper dated 2022 or earlier. For 91, a reported concentration matched exactly. | Identify the compounds with documented prior evidence before making a claim about prospective discovery. |
| Does the historical overlap come from a single paper? | After removing the most influential of 39 DOIs, 79 compounds still had prior measurements. | Report source sensitivity alongside the headline count. |
| Does the model retain ranking value on the remaining panel? | Of 268 ranked compounds, 95 had earlier matches. On the other 173, the deposited Boltz-2 scores achieved Spearman 0.884, compared with 0.586 for five-neighbour retrieval. | Report this as a retrospective ranking result. Historical coverage for the 173 remains unresolved. |

## Inspect one record

Benchmark row 903 is TA-92, InChIKey `VADYPHREEXKWAX-UHFFFAOYSA-N`. It includes a concentration of 0.1 nM. ChEMBL activity 18007443 links the same identity and value to assay CHEMBL4003522 and its source publication. The human TNKS2 structure 5FPG was released on 14 December 2016. Someone reviewing the shortlist can follow the chemistry, assay and chronology for this record before deciding how to describe it. [Measurement trail](https://github.com/Lindaa283/AI-Drug-Discovery/blob/5a3353cfaa5b46f34b2800eb1fc0e586d8f384ac/tnks2-temporal-audit/results/historical_evidence.csv) · [Source article](https://doi.org/10.1021/acs.jmedchem.6b01574) · [Structure 5FPG](https://www.rcsb.org/structure/5FPG)

## Files for review

- [Read the evidence for all 305 later-group records](https://github.com/Lindaa283/AI-Drug-Discovery/blob/5a3353cfaa5b46f34b2800eb1fc0e586d8f384ac/tnks2-temporal-audit/results/all_B2_audit.csv).
- [Inspect the ranking panel and exclusions](https://github.com/Lindaa283/AI-Drug-Discovery/blob/5a3353cfaa5b46f34b2800eb1fc0e586d8f384ac/tnks2-temporal-audit/results/dated_exclusions.csv).
- [Compare all 39 source omissions](https://github.com/Lindaa283/AI-Drug-Discovery/blob/5a3353cfaa5b46f34b2800eb1fc0e586d8f384ac/tnks2-temporal-audit/source-sensitivity/by_doi.csv).
- [Check the public run that recomputed the tables](https://github.com/Lindaa283/AI-Drug-Discovery/actions/runs/47748628016).
- [Consult methods, source attribution and reuse terms](https://github.com/Lindaa283/AI-Drug-Discovery/blob/5a3353cfaa5b46f34b2800eb1fc0e586d8f384ac/tnks2-temporal-audit/README.md).

Public evidence can establish that a measurement existed before the cut-off. The benchmark and these records do not reveal which examples the model saw during training. Assay protocols can also differ for the same ligand and target. OpenAI Codex performed computation and record matching and assisted with drafting. Scientific review is pending.

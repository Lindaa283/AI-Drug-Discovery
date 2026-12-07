"""Audit all B2 identities, then rerank under the dated-exclusion scenarios."""
import json
from decimal import Decimal
import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator
from analysis import DATA, OUT, ROOT, evaluate, neighbour_prediction

def add_scenario(frames, name, rows, models=("boltz_score", "knn5_score")):
    for score in models:
        frames.append({"scenario":name, **evaluate(rows, score, [10])})

def mol_key(smiles):
    return Chem.MolToInchiKey(Chem.MolFromSmiles(smiles))

def read_snapshot(filename):
    return pd.DataFrame(json.loads((ROOT / "data" / filename).read_text()))

def run():
    pairs = pd.read_csv(ROOT / "data" / "leading_pair_sources.csv")
    df = pd.read_csv(OUT / "later_predictions.csv")
    df["inchikey"] = df.Ligand.map(mol_key)
    top = df.nlargest(2, "boltz_score").merge(pairs, on=["source_row","inchikey"], validate="one_to_one")
    assert len(top) == 2 and list(top.source_row) == list(df.nsmallest(2, "IC50_mean_nM").source_row)
    raw = pd.read_csv(DATA)
    raw["source_row"] = np.arange(1, len(raw)+1)
    later = raw[raw.date_group == "B2"].copy()
    later["inchikey"] = later.Ligand.map(mol_key)
    later["benchmark_canonical"] = later.Ligand.map(lambda s: Chem.MolToSmiles(Chem.MolFromSmiles(s)))
    assert later.inchikey.is_unique
    acts = read_snapshot("chembl_activities.json")
    docs = read_snapshot("chembl_documents.json")
    records = acts.merge(docs, on="document_chembl_id", validate="many_to_one")
    assert len(records) == len(acts) and acts.activity_id.is_unique
    eligible = records.loc[
        records.target_chembl_id.eq("CHEMBL6154") & records.standard_type.eq("IC50") &
        records.standard_relation.eq("=") & records.standard_units.eq("nM") &
        pd.to_numeric(records.standard_value,errors="coerce").gt(0) & records.data_validity_comment.isna() &
        records.doc_type.eq("PUBLICATION") & records.doi.notna() & records.year.le(2022)
    ].copy()
    eligible["inchikey"] = eligible.canonical_smiles.map(mol_key)
    eligible["chembl_canonical"] = eligible.canonical_smiles.map(lambda s: Chem.MolToSmiles(Chem.MolFromSmiles(s)))
    hits = later.merge(eligible,on="inchikey")
    hits["identical_canonical_smiles"] = hits.benchmark_canonical == hits.chembl_canonical
    hits["exact_value_in_benchmark"] = [
        Decimal(str(value)) in {Decimal(s) for s in str(measures).split(";")} if pd.notna(measures) else False
        for value, measures in zip(hits.standard_value,hits.IC50_values_nM)
    ]
    cols = ["source_row","inchikey","Ligand","canonical_smiles","molecule_chembl_id","assay_chembl_id",
            "activity_id","target_chembl_id","document_chembl_id","year","doi","standard_value","standard_units",
            "IC50_values_nM","identical_canonical_smiles","exact_value_in_benchmark"]
    hits.sort_values(["source_row","year","activity_id"])[cols].to_csv(OUT/"historical_evidence.csv", index=False)
    dated = later[["source_row","inchikey","Ligand","IC50_mean_nM"]].copy()
    dated["prior_quantitative_record"] = dated.inchikey.isin(eligible.inchikey)
    dated["has_exact_numeric_match"] = dated.inchikey.isin(hits.loc[hits.exact_value_in_benchmark,"inchikey"])
    dated["has_canonical_smiles_match"] = dated.inchikey.isin(hits.loc[hits.identical_canonical_smiles,"inchikey"])
    dated["in_performance_panel"] = dated.source_row.isin(df.source_row)
    dated.to_csv(OUT/"all_B2_audit.csv",index=False)
    scenarios = []
    add_scenario(scenarios, "primary", df)
    add_scenario(scenarios, "exclude_two_traced_leaders", df[~df.source_row.isin(top.source_row)])
    unmatched = df[~df.inchikey.isin(eligible.inchikey)].copy()
    # Independent reference composed exclusively of dated literature. Give each
    # distinct numeric value one vote within a molecular identity, on a log scale.
    old = eligible.copy()
    old["pIC50"] = 9-np.log10(pd.to_numeric(old.standard_value))
    dated_library = old.drop_duplicates(["inchikey","pIC50"]).groupby("inchikey").agg(
        canon=("chembl_canonical","min"), y=("pIC50","median"))
    gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048, includeChirality=False)
    ref = [gen.GetFingerprint(Chem.MolFromSmiles(s)) for s in dated_library.canon]
    y = dated_library.y.to_numpy()
    unmatched["dated_knn5_score"] = [neighbour_prediction(
        np.array(DataStructs.BulkTanimotoSimilarity(gen.GetFingerprint(Chem.MolFromSmiles(s)),ref)),y,5)
        for s in unmatched.Ligand]
    add_scenario(scenarios,"no_match_in_dated_screen",unmatched,("boltz_score","knn5_score","dated_knn5_score"))
    unmatched[["source_row","inchikey","dated_knn5_score"]].to_csv(OUT/"dated_baseline_predictions.csv",index=False)
    pd.DataFrame(scenarios).to_csv(OUT/"dated_exclusions.csv", index=False)
    stats = {"eligible_activities":len(eligible),"eligible_historical_identities":len(dated_library),
             "B2_count":len(dated),"B2_prior":int(dated.prior_quantitative_record.sum()),
             "B2_canonical":int(dated.has_canonical_smiles_match.sum()),"B2_exact_value":int(dated.has_exact_numeric_match.sum()),
             "B2_prior_references":hits.doi.nunique(),"B2_matched_records":len(hits),"test_count":len(df),
             "test_prior":int(df.inchikey.isin(eligible.inchikey).sum()),"test_residual":len(unmatched)}
    (OUT/"date_summary.json").write_text(json.dumps(stats,indent=2)+"\n")
    print(json.dumps(stats,indent=2))
    print(pd.DataFrame(scenarios).round(4).to_string(index=False))
if __name__ == "__main__":
    run()

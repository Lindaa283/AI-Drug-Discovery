"""Recompute the TNKS2 reference-library comparison from the unmodified deposit."""
import hashlib
import json
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from rdkit import Chem, DataStructs, rdBase
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
from scipy.stats import spearmanr, rankdata

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "TNKS2_bindingDB.csv"
OUT = ROOT / "results"
SEED = 20261207
BOOTSTRAPS = 4000

def fractional_top(score, k):
    """Inclusion probabilities for a top-k list, splitting any boundary tie."""
    cutoff = np.sort(score)[-k]
    above = score > cutoff
    tied = score == cutoff
    return above.astype(float) + tied * ((k - above.sum()) / tied.sum())

def neighbour_prediction(similarity, historical_y, k):
    return float(fractional_top(similarity, k) @ historical_y / k)

def rho(x, y):
    return float(spearmanr(x, y).statistic)

def thousand_pair(values):
    observed = {Decimal(s.strip()) for s in values.split(';')}
    return any(x * 1000 in observed for x in observed if x > 0)

def bootstrap_difference(df):
    rng = np.random.default_rng(SEED)
    groups = list(df.groupby("scaffold", sort=True).indices.values())
    values = df[["boltz_score", "knn5_score", "pIC50_exp"]].to_numpy()
    deltas = []
    for _ in range(BOOTSTRAPS):
        selected = rng.integers(len(groups), size=len(groups))
        sample = values[np.concatenate([groups[j] for j in selected])]
        ranks = rankdata(sample, axis=0)
        correlations = np.corrcoef(ranks, rowvar=False)
        deltas.append(correlations[0, 2] - correlations[1, 2])
    return np.quantile(deltas, [0.025, 0.975]).tolist()

def evaluate(df, column, budgets):
    experimental = df["pIC50_exp"].to_numpy()
    predicted = df[column].to_numpy()
    row = {"score": column, "n": len(df), "spearman": rho(predicted, experimental)}
    for k in budgets:
        shortlist = fractional_top(predicted, k)
        best = fractional_top(experimental, k)
        row[f"overlap_at_{k}"] = float(shortlist @ best)
        row[f"at_most_10nM_at_{k}"] = float(shortlist @ (df.IC50_mean_nM.to_numpy() <= 10))
    return row

def run():
    OUT.mkdir(exist_ok=True)
    assert hashlib.md5(DATA.read_bytes()).hexdigest() == "77a7e6894646291dda626c846b773ea1"
    all_rows = pd.read_csv(DATA)
    all_rows["source_row"] = np.arange(1, len(all_rows) + 1)
    mols = all_rows.Ligand.map(Chem.MolFromSmiles)
    assert mols.notna().all()
    all_rows["canonical"] = mols.map(Chem.MolToSmiles)
    all_rows["inchikey"] = mols.map(Chem.MolToInchiKey)
    all_rows["scaffold"] = mols.map(lambda m: MurckoScaffold.MurckoScaffoldSmiles(mol=m))
    generator = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048, includeChirality=False)
    all_rows["fp"] = mols.map(generator.GetFingerprint)
    history_ids = all_rows.loc[all_rows.date_group == "B1", ["source_row", "inchikey", "IC50_mean_nM"]]
    df = all_rows[all_rows.IC50_mean_nM.gt(0) & np.isfinite(all_rows.pIC50_exp)].copy()
    assert np.allclose(df.pIC50_exp, 9 - np.log10(df.IC50_mean_nM))
    df["flag1000"] = df.IC50_values_nM.map(thousand_pair)
    train = df[df.date_group == "B1"].copy()
    later = df[df.date_group == "B2"].copy()
    assert history_ids.inchikey.is_unique and later.inchikey.is_unique
    scored_later = later[np.isfinite(later.affinity_pred_value)]
    overlaps = scored_later.merge(history_ids, on="inchikey", suffixes=("_B2", "_B1"))
    overlaps[["source_row_B1","source_row_B2","inchikey","IC50_mean_nM_B1","IC50_mean_nM_B2"]].to_csv(OUT/"repeated_structures.csv",index=False)
    test = scored_later[~scored_later.inchikey.isin(history_ids.inchikey)].copy()
    library = list(train.fp)
    experimental = train.pIC50_exp.to_numpy()
    clean = ~train.flag1000.to_numpy()
    test["boltz_score"] = -test.affinity_pred_value
    similarities = np.array([DataStructs.BulkTanimotoSimilarity(f, library) for f in test.fp])
    test["nearest_similarity"] = similarities.max(axis=1)
    for k in (1, 3, 5, 10):
        test[f"knn{k}_score"] = [neighbour_prediction(s, experimental, k) for s in similarities]
    test["knn5_clean_score"] = [neighbour_prediction(s[clean], experimental[clean], 5) for s in similarities]
    test["seen_scaffold"] = test.scaffold.isin(train.scaffold)
    budgets = [5, 10, 20]
    score_names = ["boltz_score","knn5_score","knn1_score","knn3_score","knn10_score","knn5_clean_score"]
    summary = pd.DataFrame([evaluate(test, name, budgets) for name in score_names])
    summary.to_csv(OUT/"method_comparison.csv",index=False)
    subsets = []
    for label, group in test.groupby("seen_scaffold"):
        for name in score_names[:2]:
            subsets.append({"scaffold_in_B1": bool(label), **evaluate(group, name, [])})
    pd.DataFrame(subsets).to_csv(OUT/"scaffold_subsets.csv",index=False)
    for name in ["boltz_score", "knn5_score", "pIC50_exp"]:
        test[f"{name}_top10_weight"] = fractional_top(test[name].to_numpy(), 10)
    export_cols = ["source_row","Ligand","canonical","scaffold","seen_scaffold","nearest_similarity",
                   "IC50_values_nM","IC50_mean_nM","pIC50_exp",*score_names,
                   "boltz_score_top10_weight","knn5_score_top10_weight","pIC50_exp_top10_weight"]
    test[export_cols].to_csv(OUT/"later_predictions.csv",index=False)
    mask = (test.boltz_score_top10_weight + test.knn5_score_top10_weight + test.pIC50_exp_top10_weight) > 0
    test.loc[mask,export_cols].to_csv(OUT/"shortlists.csv",index=False)
    info = {"data_md5":hashlib.md5(DATA.read_bytes()).hexdigest(),"source_rows":len(all_rows),
            "earlier_with_labels":len(train),"later_with_labels":len(later),
            "later_with_score_and_label":int(np.isfinite(later.affinity_pred_value).sum()),
            "repeated_structures":len(overlaps),"test":len(test),"test_scaffolds":test.scaffold.nunique(),
            "at_most_10nM_in_test":int((test.IC50_mean_nM<=10).sum()),
            "at_most_100nM_in_test":int((test.IC50_mean_nM<=100).sum()),
            "earlier_1000fold_exclusions":int((~clean).sum()),"scaffold_bootstrap_replicates":BOOTSTRAPS,
            "bootstrap_seed":SEED,"boltz_minus_knn5_spearman_95pct_scaffold_bootstrap":bootstrap_difference(test),
            "rdkit":rdBase.rdkitVersion,"pandas":pd.__version__,"numpy":np.__version__,"scipy":scipy.__version__}
    (OUT/"summary.json").write_text(json.dumps(info,indent=2)+"\n")
    print(json.dumps(info,indent=2))
    print(summary.round(4).to_string(index=False))
    print(pd.DataFrame(subsets).round(4).to_string(index=False))
    print("boundary weights",[(c,test[c].value_counts().to_dict()) for c in test if c.endswith("_top10_weight")])

if __name__ == "__main__":
    run()

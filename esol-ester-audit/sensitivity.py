"""Paired sensitivity to a hypothetical name-based alignment of seven ESOL rows."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean

import numpy as np

from audit import emit_csv, verified_input

FEATURES = ["Minimum Degree", "Molecular Weight", "Number of H-Bond Donors",
            "Number of Rings", "Number of Rotatable Bonds", "Polar Surface Area"]
MEASURED = "measured log solubility in mols per litre"
PUBLISHED = "ESOL predicted log solubility in mols per litre"

def main(data, results):
    with verified_input(data, "delaney-processed.csv", False).open(newline="") as f:
        rows = {line: row for line, row in enumerate(csv.DictReader(f), 2)}
    with (results / "ester_audit.csv").open(newline="") as f:
        disputed = [r for r in csv.DictReader(f) if r["comparison"] != "agreement"]
    by_structure = {(r["smiles_alkyl_C"], r["smiles_acid_C"]): int(r["csv_line"]) for r in disputed}
    mapping = {int(r["csv_line"]): by_structure[(r["name_alkyl_C"],r["name_acid_C"])]
               for r in disputed if (r["name_alkyl_C"],r["name_acid_C"]) in by_structure}
    if set(mapping) != set(mapping.values()) or len(mapping) != 7:
        raise ValueError("The audit no longer yields the expected closed seven-row permutation.")
    flagged = {int(r["csv_line"]) for r in disputed}
    controls = set(rows) - flagged
    test_controls = {i for i in controls if int.from_bytes(hashlib.sha256(
        rows[i]["smiles"].strip().encode()).digest()[:8], "big") % 5 == 0}
    train = sorted(controls - test_controls)
    test = sorted(test_controls | set(mapping))
    labels_train = {rows[i]["smiles"].strip() for i in train}
    if labels_train & {rows[i]["smiles"].strip() for i in test}:
        raise ValueError("A literal SMILES occurs on both sides of the comparison.")

    def features(i):
        return [1.0] + [float(rows[i][col]) for col in FEATURES]

    fit_x = np.asarray([features(i) for i in train])
    fit_y = np.asarray([float(rows[i][MEASURED]) for i in train])
    beta, _, rank, _ = np.linalg.lstsq(fit_x, fit_y, rcond=None)
    if rank != fit_x.shape[1]:
        raise ValueError("The design matrix is rank deficient.")
    paired = []
    for i in test:
        alternate = mapping.get(i,i)
        paired.append(dict(csv_line=i, group="cycle" if i in mapping else "control",
             alternate_feature_line=alternate, observed=float(rows[i][MEASURED]),
             ols_original=float(features(i) @ beta), ols_aligned=float(features(alternate) @ beta),
             published_original=float(rows[i][PUBLISHED]), published_aligned=float(rows[alternate][PUBLISHED])))
    emit_csv(results / "paired_holdout.csv", paired)

    def mae(records, field):
        return mean(abs(r[field]-r["observed"]) for r in records)

    metrics = {}
    for group in ["cycle","control","all"]:
        subset = [r for r in paired if group=="all" or r["group"]==group]
        metrics[group] = dict(n=len(subset), **{key:mae(subset,key) for key in
            ["ols_original","ols_aligned","published_original","published_aligned"]})
    whole_table = {key:mean(abs(float(rows[i][MEASURED])-float(rows[mapping.get(i,i) if use_name else i][PUBLISHED]))
                     for i in rows) for key,use_name in [("original",False),("seven_rows_aligned",True)]}
    result = dict(training_n=len(train), excluded_without_cycle=sorted(flagged-set(mapping)),
                  holdout=metrics, published_column_full_table_mae=whole_table,
                  coefficients=dict(zip(["intercept"]+FEATURES,beta.tolist())))
    (results/"sensitivity.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    main(args.source_dir,args.out)

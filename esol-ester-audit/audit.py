"""Reproduce the ESOL linear ester audit using Python 3.9+ (standard library)."""
import argparse
import base64
import csv
import hashlib
import json
import math
import re
import urllib.request
from collections import Counter
from decimal import Decimal
from pathlib import Path

FILES = {
    "delaney-processed.csv": ("deepchem/deepchem", "970b0d32771f1d67175d4f4a630e13f446ba97a8",
                              "8c06a76f0c6487d29ab0f903e6a7a7139f189ab3c1178f159c8be8964602f189"),
    "Delaney_SupplData.smi": ("rdkit/UGM_2013", "2328a1c7689a5058848d330773133882667b3260",
                             "37c44928103435b82f756283eff708a1553fa86544e231a7d4382e639e5f7794"),
}
ALKYL = "methyl ethyl propyl butyl pentyl hexyl heptyl octyl nonyl decyl undecyl dodecyl".split()
ACIDS = "methanoate ethanoate propanoate butanoate pentanoate hexanoate heptanoate octanoate nonanoate decanoate undecanoate dodecanoate".split()
ALIASES = dict(formate=1, acetate=2, propionate=3, butyrate=4, valerate=5, caproate=6, laurate=12)
ACID_NUMBER = {**{term: i for i, term in enumerate(ACIDS, 1)}, **ALIASES}

def name_key(name):
    words = name.casefold().strip().split()
    if len(words) != 2 or words[0] not in ALKYL or words[1] not in ACID_NUMBER:
        return None
    return (ALKYL.index(words[0]) + 1, ACID_NUMBER[words[1]])

def smiles_key(smiles):
    # The source contains three linear notations in this class. Restrict full
    # matches to prevent branched molecules and partial strings entering silently.
    match = re.fullmatch(r"(C+)\(=O\)O(C+)", smiles)
    if match:
        acid, alkyl = match.groups()
        return (len(alkyl), len(acid))
    match = re.fullmatch(r"(C+)OC\(=O\)(C+)", smiles)
    if match:
        alkyl, acid_tail = match.groups()
        return (len(alkyl), 1 + len(acid_tail))
    match = re.fullmatch(r"(C+)OC=O", smiles)
    if match:
        return (len(match[1]), 1)
    return None

def label(key):
    return ALKYL[key[0]-1] + " " + ACIDS[key[1]-1]

def verified_input(root, name, fetch):
    path = root / name
    repo, blob, sha256 = FILES[name]
    if fetch and not path.exists():
        url = f"https://api.github.com/repos/{repo}/git/blobs/{blob}"
        req = urllib.request.Request(url, headers={"User-Agent": "esol-ester-audit"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = base64.b64decode(json.load(resp)["content"])
        if hashlib.sha256(raw).hexdigest() != sha256:
            raise ValueError(f"Download hash mismatch for {name}")
        path.write_bytes(raw)
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        raise ValueError(f"Unexpected version of {name}")
    return path

def scan(path, sep, columns):
    selected, unmatched_names, extra_structures = {}, [], []
    total = 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=sep, quoting=csv.QUOTE_NONE if sep=="\t" else csv.QUOTE_MINIMAL)
        for total, row in enumerate(reader, 1):
            name, smiles, sol = (row[col].strip().strip('"') for col in columns)
            nkey, skey = name_key(name), smiles_key(smiles)
            if nkey is None and skey is None:
                continue
            if skey is None:
                unmatched_names.append((total+1, name))
                continue
            if nkey is None:
                extra_structures.append((total+1, name))
                continue
            if nkey in selected:
                raise ValueError(f"Duplicate name key {nkey}")
            selected[nkey] = dict(line=total+1, name=name, smiles=smiles, sol=sol, skey=skey)
    return selected, total, unmatched_names, extra_structures

def find_cycles(edges):
    cycles = set()
    for start in edges:
        path = []
        current = start
        while current in edges and current not in path:
            path.append(current)
            current = edges[current]
        if current in path:
            cycle = path[path.index(current):]
            first = cycle.index(min(cycle))
            cycles.add(tuple(cycle[first:] + cycle[:first]))
    return sorted(cycles)

def emit_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def carbon_baseline(rows):
    train = [r for r in rows if r["comparison"] == "agreement"]
    hold = [r for r in rows if r["comparison"] != "agreement"]
    x = [r["name_alkyl_C"] + r["name_acid_C"] for r in train]
    y = [float(r["reported_logS"]) for r in train]
    x_mean, y_mean = sum(x)/len(x), sum(y)/len(y)
    slope = sum((a-x_mean)*(b-y_mean) for a,b in zip(x,y)) / sum((a-x_mean)**2 for a in x)
    intercept = y_mean - slope*x_mean
    individual = []
    for r in hold:
        result = {"csv_line": r["csv_line"], "compound_id": r["compound_id"], "comparison": r["comparison"]}
        for prefix in ("name", "smiles"):
            prediction = intercept + slope*(r[prefix+"_alkyl_C"] + r[prefix+"_acid_C"])
            result[prefix+"_prediction"] = prediction
            result[prefix+"_absolute_error"] = abs(prediction-float(r["reported_logS"]))
        individual.append(result)
    metrics = {}
    for group in ("all", "different_formula", "same_formula"):
        eligible = [r for r in individual if group=="all" or r["comparison"]==group]
        metrics[group] = {k:sum(r[k+"_absolute_error"] for r in eligible)/len(eligible) for k in ("name","smiles")}
    return dict(training_n=len(train), test_n=len(hold), intercept=intercept, slope=slope, mae=metrics), individual

def run(source_dir, out, fetch):
    source_dir.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    main, n, misses, extras = scan(verified_input(source_dir, "delaney-processed.csv", fetch), ",",
        ("Compound ID", "smiles", "measured log solubility in mols per litre"))
    earlier, n_old, misses_old, extras_old = scan(verified_input(source_dir, "Delaney_SupplData.smi", fetch), "\t",
        ("Compound Name", "SMILES", "measured log(solubility:mol/L)"))
    rows = []
    edges = {}
    counts = Counter()
    for nkey, r in sorted(main.items(), key=lambda item:item[1]["line"]):
        skey = r["skey"]
        if nkey == skey:
            kind = "agreement"
        else:
            edges[nkey] = skey
            kind = "same_formula" if sum(nkey) == sum(skey) else "different_formula"
        counts[kind] += 1
        archived = earlier.get(nkey)
        archive_match = bool(archived and r["smiles"] == archived["smiles"] and Decimal(r["sol"]) == Decimal(archived["sol"]))
        rows.append(dict(csv_line=r["line"], compound_id=r["name"], name_alkyl_C=nkey[0],
            name_acid_C=nkey[1], supplied_smiles=r["smiles"], smiles_alkyl_C=skey[0],
            smiles_acid_C=skey[1], smiles_implies=label(skey), comparison=kind,
            reported_logS=r["sol"], archive_line=archived["line"] if archived else "",
            archive_smiles_and_logS_match=archive_match))
    emit_csv(out/"ester_audit.csv", rows)
    checks = []
    with Path(__file__).with_name("reference_inputs.csv").open(newline="", encoding="utf-8") as file:
        for record in csv.DictReader(file):
            point = float(record["solubility"])
            if record["unit"] == "g/L":
                point /= float(record["molar_mass_g_mol"])
            elif record["unit"] != "mol/L":
                raise ValueError("Unrecognised unit")
            key = name_key(record["compound"])
            # Compare the same physical-reference value against the row bearing
            # that name and against the row encoding that structure.
            matches = [r for r in main.values() if r["skey"] == key]
            if len(matches) != 1:
                raise ValueError(f"Expected exactly one structure match for {record['compound']}")
            name_obs = float(main[key]["sol"])
            structure_obs = float(matches[0]["sol"])
            ref = math.log10(point)
            checks.append(dict(**record, reference_logS=f"{ref:.5f}", name_row_logS=name_obs,
                structure_row_label=matches[0]["name"], structure_row_logS=structure_obs,
                name_abs_gap=f"{abs(name_obs-ref):.5f}", structure_abs_gap=f"{abs(structure_obs-ref):.5f}"))
    emit_csv(out/"reference_checks.csv", checks)
    baseline, predictions = carbon_baseline(rows)
    emit_csv(out/"baseline_predictions.csv", predictions)
    summary = dict(baseline=baseline, source_counts=[n,n_old], eligible=len(rows), eligible_archive=len(earlier),
        source_name_keys_match=set(main)==set(earlier), identical_archive_rows=sum(r["archive_smiles_and_logS_match"] for r in rows),
        unmatched_names=[misses, misses_old], unmatched_structures=[extras, extras_old],
        counts=dict(counts), cycles=[[label(k) for k in c] for c in find_cycles(edges)])
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source-dir", type=Path, default=Path("data"))
    cli.add_argument("--out", type=Path, default=Path("results"))
    cli.add_argument("--fetch", action="store_true", help="Download missing input files by Git blob and verify their hashes.")
    opts = cli.parse_args()
    run(opts.source_dir, opts.out, opts.fetch)

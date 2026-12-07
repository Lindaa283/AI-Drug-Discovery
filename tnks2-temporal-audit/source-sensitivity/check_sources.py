"""Print the leave-one-DOI-out counts from the published TNKS2 evidence table."""

import csv
import sys
from collections import defaultdict
from pathlib import Path


def main():
    evidence_path = Path(__file__).resolve().parents[1] / "results" / "historical_evidence.csv"
    sources = defaultdict(set)
    exact_sources = defaultdict(set)
    with evidence_path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            compound = row["inchikey"]
            doi = row["doi"].strip().lower()
            if not doi or not compound or row["exact_value_in_benchmark"] not in {"True", "False"}:
                raise ValueError(f"Invalid evidence for source row {row['source_row']}")
            sources[compound].add(doi)
            if row["exact_value_in_benchmark"] == "True":
                exact_sources[compound].add(doi)

    records = []
    for doi in sorted(set().union(*sources.values())):
        exclusive = sum(refs == {doi} for refs in sources.values())
        remaining = len(sources) - exclusive
        exact_remaining = sum(bool(refs - {doi}) for refs in exact_sources.values())
        supported = sum(doi in refs for refs in sources.values())
        records.append((doi, supported, exclusive, remaining, exact_remaining))

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("omitted_doi", "supported_compounds", "sole_source_compounds",
                     "remaining_matched_compounds", "remaining_exact_value_compounds"))
    writer.writerows(sorted(records, key=lambda row: (-row[2], row[0])))


if __name__ == "__main__":
    main()

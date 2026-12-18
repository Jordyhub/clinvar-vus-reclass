"""Build the cohort: baseline germline missense VUS joined to follow-up calls."""
import argparse
import csv
import re
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
MISSENSE = re.compile(r"\(p\.([A-Z][a-z]{2})\d+([A-Z][a-z]{2})\)") # example p.Arg12His
KEEP = ["VariationID", "GeneSymbol", "Name", "ClinicalSignificance", "ReviewStatus",
        "LastEvaluated", "Chromosome", "PositionVCF", "ReferenceAlleleVCF",
        "AlternateAlleleVCF"]


def is_missense(name):
    match = MISSENSE.search(str(name))
    return bool(match) and match[1] != match[2] and "Ter" not in match.groups() # exclude synonymous and nonsense vars


def read_chunks(path):
    return pd.read_csv(path, sep="\t", dtype=str, chunksize=200_000,
                       quoting=csv.QUOTE_NONE)


def baseline_vus(path, genes=None):
    # First use a mask to identify VUS, then filter for missense vars
    parts = []
    for chunk in read_chunks(path):
        mask = (
            (chunk["Assembly"] == "GRCh38")
            & (chunk["Type"] == "single nucleotide variant")
            & (chunk["ClinicalSignificance"] == "Uncertain significance")
            & chunk["OriginSimple"].str.contains("germline", na=False)
        )
        if genes:
            mask &= chunk["GeneSymbol"].isin(genes) # if targetting single gene
        hits = chunk.loc[mask]
        parts.append(hits.loc[hits["Name"].map(is_missense).astype(bool), KEEP])
    return pd.concat(parts).drop_duplicates("VariationID")


def followup_calls(path, ids):
    cols = ["VariationID", "ClinicalSignificance", "ReviewStatus", "LastEvaluated"]
    parts = [c.loc[(c["Assembly"] == "GRCh38") & c["VariationID"].isin(ids), cols]
             for c in read_chunks(path)]
    return pd.concat(parts).drop_duplicates("VariationID")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default="2021-01")
    parser.add_argument("--followup", default="2026-11")
    parser.add_argument("--genes", nargs="*", help="gene symbols; omit for all genes")
    args = parser.parse_args()
    raw = DATA / "raw"
    base = baseline_vus(raw / f"variant_summary_{args.baseline}.txt.gz", args.genes)
    later = followup_calls(raw / f"variant_summary_{args.followup}.txt.gz",
                           set(base["VariationID"]))
    cohort = base.merge(later, on="VariationID", how="left",
                        suffixes=("_baseline", "_followup"))
    out = DATA / "processed"
    out.mkdir(parents=True, exist_ok=True)
    cohort.to_csv(out / "cohort.tsv", sep="\t", index=False)
    print(f"{len(cohort):,} baseline missense VUS")
    print(cohort["ClinicalSignificance_followup"]
          .fillna("Not found in follow-up").value_counts().to_string())


if __name__ == "__main__":
    main()

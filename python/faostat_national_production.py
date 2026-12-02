"""Extract original FAOSTAT QCL production and compare basin-country MapSPAM.

Run locally against the audited shared snapshot. No milling conversion.
Country matches are provisional until geometry/reporting territory reviewed.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path

import pandas as pd

CROPS = {15: "wheat", 27: "rice", 56: "maize"}
EXPECTED = "c4ff713e4b8e0f30eadf5a37632ede4faf95bb8e60c12becd16ef793b0cbac01"
NAME = "Production_Crops_Livestock_E_All_Data_(Normalized).csv"


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def extract(source):
    rows = []
    for chunk in pd.read_csv(source, encoding="utf-8-sig", chunksize=250000,
                             low_memory=False, usecols=["Area Code", "Area", "Item Code",
                             "Element Code", "Year", "Unit", "Value", "Flag"]):
        q = chunk.loc[chunk["Year"].isin([2019, 2020, 2021])
                      & chunk["Item Code"].isin(CROPS)
                      & chunk["Element Code"].eq(5510)].copy()
        rows.append(q)
    q = pd.concat(rows, ignore_index=True)
    if q.empty or not q["Unit"].eq("t").all():
        raise ValueError("Missing production or incompatible units")
    if q.duplicated(["Area Code", "Item Code", "Year"]).any():
        raise ValueError("Duplicate FAOSTAT area/item/year")
    q["crop"] = q["Item Code"].map(CROPS)
    q["Value"] = pd.to_numeric(q["Value"], errors="coerce")
    if q["Value"].lt(0).any():
        raise ValueError("Negative production")
    return q


def compare(q, bridge, crosswalk):
    cv = crosswalk[["iso3", "fao_code", "country_name"]].copy()
    cv = cv.dropna(subset=["iso3", "fao_code"]).drop_duplicates()
    cv = cv[~cv.iso3.duplicated(False) & ~cv.fao_code.duplicated(False)]
    p = q.rename(columns={"Area Code": "fao_code", "Value": "production_t",
                          "Flag": "faostat_flag", "Area": "faostat_area"})
    p = p.merge(cv, on="fao_code", how="inner", validate="many_to_one")
    p.loc[p.faostat_flag.eq("M"), "production_t"] = float("nan")
    base = p[p.Year.eq(2020)][["iso3", "fao_code", "crop", "production_t",
                              "faostat_flag", "faostat_area"]]
    avg = p.groupby(["iso3", "crop"]).production_t.agg(["mean", "count"]).reset_index()
    avg["mean_2019_2021_t"] = avg["mean"].where(avg["count"].eq(3))
    b = bridge.loc[bridge.variable.eq("production") & bridge.crop.isin(CROPS.values())].copy()
    if b.duplicated(["intersection_id", "crop"]).any():
        raise ValueError("Duplicate intersection/crop")
    b = b.merge(base, left_on=["iso3_clean", "crop"], right_on=["iso3", "crop"],
                how="left", validate="many_to_one")
    b = b.merge(avg[["iso3", "crop", "mean_2019_2021_t"]], on=["iso3", "crop"],
                how="left", validate="many_to_one")
    for denom, result in [("production_t", "ratio_2020"), ("mean_2019_2021_t", "ratio_2019_2021")]:
        b[result] = b.value / b[denom].where(b[denom].gt(0) & ~b.is_residual)
    b["status"] = "territorial_match_review_required"
    b.loc[b.ratio_2020.gt(1 + 1e-6), "status"] = "ratio_gt_one_review"
    b.loc[b.production_t.eq(0), "status"] = "zero_denominator"
    b.loc[b.production_t.isna(), "status"] = "missing_denominator"
    b.loc[b.is_residual, "status"] = "unassigned_boundary"
    return b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(os.environ.get("FAOSTAT_DATA_DIR", "~/ResearchData/FAOSTAT")).expanduser()
    snapshot = os.environ.get("FAOSTAT_SNAPSHOT", "2026-11-19")
    parser.add_argument("--source", type=Path, default=root/"raw"/snapshot/NAME)
    parser.add_argument("--sha256", default=EXPECTED)
    parser.add_argument("--out", type=Path, default=root/"processed"/snapshot)
    parser.add_argument("--bridge", type=Path)
    parser.add_argument("--crosswalk", type=Path)
    args = parser.parse_args()
    if bool(args.bridge) != bool(args.crosswalk):
        parser.error("--bridge and --crosswalk must be supplied together")
    digest = sha256(args.source)
    if digest != args.sha256.lower():
        raise ValueError("FAOSTAT source checksum mismatch")
    q = extract(args.source)
    args.out.mkdir(parents=True, exist_ok=True)
    extract_path = args.out/"qcl_grain_production_2019_2021.csv"
    q.to_csv(extract_path, index=False)
    manifest = {"source": args.source.name, "source_sha256": digest,
                "extract_sha256": sha256(extract_path), "rows": len(q),
                "years": [2019, 2020, 2021], "item_codes": CROPS,
                "element": 5510, "unit": "t", "rice": "paddy",
                "scope": "all FAOSTAT reporting areas, including aggregates"}
    if args.bridge:
        b = compare(q, pd.read_csv(args.bridge), pd.read_csv(args.crosswalk))
        b.to_csv(args.out/"basin_country_faostat_benchmark.csv", index=False)
        manifest.update(bridge_sha256=sha256(args.bridge), crosswalk_sha256=sha256(args.crosswalk),
                        comparison_rows=len(b), statuses=b.status.value_counts().to_dict(),
                        warning="Cross-source benchmark only; territorial matches require review.")
    (args.out/"qcl_grain_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

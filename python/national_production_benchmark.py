"""National grain benchmark from existing SHEAF USDA PSD inputs.

This is NOT a FAOSTAT QCL production join; the FAOSTAT bulk snapshot in
FoodShockCascadeModel is local-only (per AgRichter provenance).
Wheat and maize ratios are provisional cross-source calendar-vs-market-year
benchmarks. Rice is not comparable (MapSPAM paddy vs USDA milled).
"""
import hashlib,json,os
from pathlib import Path
from urllib.request import urlopen
import numpy as np,pandas as pd

ROOT=Path(os.environ.get("MAPSPAM_DEST","results/food_typology_all_crops"))
OUT=ROOT/"national_benchmark"
PSD_URL="https://raw.githubusercontent.com/mjpuma/sheaf-model/main/data/usda_psd/psd_grains_country_year.csv"
CONV_URL="https://raw.githubusercontent.com/mjpuma/sheaf-model/main/data/faostat_network/country_conversion_table.csv"
def download(url,name):
    b=urlopen(url,timeout=90).read()
    path=OUT/name
    path.write_bytes(b)
    return path,hashlib.sha256(b).hexdigest()
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    path,sha=download(PSD_URL,"source_usda_psd_country_year.csv")
    cp,csha=download(CONV_URL,"source_sheaf_country_conversion.csv")
    pdsrc=pd.read_csv(path,low_memory=False)
    conv=pd.read_csv(cp,encoding="utf-8-sig",low_memory=False)
    bridge=pd.read_csv(ROOT/"country_accounting"/"basin_country_crop_contributions.csv",low_memory=False)
    assert set(["Market_Year","Country_Code","grain","Production","Imports","Exports","Domestic Consumption","Ending Stocks"]).issubset(pdsrc.columns)
    assert set(["ISO3 alpha","USDA PSD"]).issubset(conv.columns)
    assert set(["basin","intersection_id","crop","variable","value","iso3_clean","is_residual"]).issubset(bridge.columns)
    assert pdsrc.grain.isin(["wheat","maize","rice"]).any()
    p=pdsrc.loc[(pdsrc.Market_Year==2020)&pdsrc.grain.isin(["wheat","maize","rice"])].copy()
    assert not p.duplicated(["Country_Code","grain"]).any()
    assert len(p)>30
    cv=conv[["ISO3 alpha","USDA PSD"]].copy()
    cv.columns=["iso3","psd_country_code"]
    cv.iso3=cv.iso3.astype("string").str.strip()
    cv.psd_country_code=cv.psd_country_code.astype("string").str.strip()
    cv=cv.loc[cv.iso3.str.fullmatch("[A-Z]{3}",na=False)&cv.psd_country_code.str.fullmatch("[A-Z0-9]{2,3}",na=False)]
    cv=cv.drop_duplicates()
    # Never choose between ambiguous SHEAF crosswalk matches.
    duplicated_iso=set(cv.loc[cv.iso3.duplicated(False),"iso3"])
    cv=cv.loc[~cv.iso3.isin(duplicated_iso)].copy()
    assert cv.iso3.is_unique
    # A few legacy table rows reuse USDA identifiers (e.g. 'MO').
    # Exclude ambiguous codes outright, never assign a model-country silently.
    duplicates=set(cv.loc[cv.psd_country_code.duplicated(False),"psd_country_code"])
    cv=cv.loc[~cv.psd_country_code.isin(duplicates)].copy()
    assert cv.psd_country_code.is_unique
    p=p.merge(cv.rename(columns={"psd_country_code":"Country_Code"}),on="Country_Code",how="left",validate="many_to_one")
    # Reject ambiguous PSD codes mapping to multiple ISO3; do not duplicate totals.
    mapping_counts=p.dropna(subset=["iso3"]).groupby("Country_Code").iso3.nunique()
    conflict=set(mapping_counts[mapping_counts>1].index)
    p.loc[p.Country_Code.isin(conflict),"iso3"]=pd.NA
    assert not p.dropna(subset=["iso3"]).duplicated(["iso3","grain"]).any()
    assert (p[["Production","Imports","Exports","Domestic Consumption","Ending Stocks"]].dropna()>=0).all().all()
    # PSD unit: 1000 metric tons -> tons
    attrs=["Production","Imports","Exports","Domestic Consumption","Beginning Stocks","Ending Stocks"]
    for key in attrs:
        p[key+"_tonnes"]=pd.to_numeric(p[key],errors="coerce")*1000
    keep=["iso3","Country_Code","Country_Name","grain"]+[x+"_tonnes" for x in attrs]
    p[keep].to_csv(OUT/"usda_national_reference_2020.csv",index=False)
    q=bridge.loc[(bridge.variable=="production") & bridge.crop.isin(["wheat","maize","rice"])].copy()
    assert not q.duplicated(["intersection_id","crop"]).any()
    q["join_iso3"]=q.iso3_clean.where(q.iso3_clean.astype("string").str.fullmatch("[A-Z]{3}",na=False),pd.NA)
    q=q.merge(p.loc[p.iso3.notna(),keep],left_on=["join_iso3","crop"],right_on=["iso3","grain"],how="left",validate="many_to_one")
    q["usda_psd_market_year"]=2020
    q["mapspam_calendar_year"]=2020
    q["commodity_match"]=np.where(q.crop=="rice","not_comparable_paddy_versus_milled",
        np.where(q["Production_tonnes"].notna(),"provisional_wheat_maize","no_usda_reference"))
    q["basin_part_share_of_usda_national_production"]=np.where(
        (q.commodity_match=="provisional_wheat_maize")&(q["Production_tonnes"]>0),
        q.value/q["Production_tonnes"],np.nan)
    # A cross-source ratio can exceed 1, and indicates incompatibility/audit need.
    q["ratio_gt_one_flag"]=q.basin_part_share_of_usda_national_production>1+1e-6
    q["psd_imports_to_domestic_consumption"]=np.where(
        (q.crop!="rice") & (q["Domestic Consumption_tonnes"]>0),
        q["Imports_tonnes"]/q["Domestic Consumption_tonnes"],np.nan)
    # Not a nutritional self-sufficiency measure; no basin-origin attribution of trade.
    q["national_self_sufficiency"]=np.nan
    q["basin_part_share_of_faostat_production"]=np.nan
    q["mapspam_usda_comparison_status"]=np.select(
        [q.is_residual,q.crop=="rice",q["Production_tonnes"].isna(),q["Production_tonnes"].eq(0),q.ratio_gt_one_flag],
        ["unassigned_boundary","rice_milling_conversion_required","missing_psd_national_reference","zero_psd_production","ratio_gt_one_review"],
        default="provisional_cross_source_comparison")
    q.to_csv(OUT/"basin_country_usda_benchmark.csv",index=False)
    problem=q.loc[q.mapspam_usda_comparison_status!="provisional_cross_source_comparison",[
        "basin","intersection_id","crop","join_iso3","value","Production_tonnes","mapspam_usda_comparison_status"]]
    problem.to_csv(OUT/"benchmark_review_queue.csv",index=False)
    summary=q.groupby(["crop","mapspam_usda_comparison_status"]).size().rename("rows").reset_index()
    summary.to_csv(OUT/"benchmark_status_counts.csv",index=False)
    manifest=dict(
        source="USDA Foreign Agricultural Service PSD via SHEAF committed country dataset",
        reference_url=PSD_URL,reference_sha256=sha,crosswalk_url=CONV_URL,crosswalk_sha256=csha,
        source_data_year=2020,reference_year_semantics="USDA marketing year, not necessarily calendar 2020",
        mapspam_year=2020,usda_unit="1000 MT, converted to metric tonnes",
        rice_exclusion="MapSPAM/FAOSTAT primary rice is paddy; USDA PSD Rice, Milled is not comparable without documented conversion",
        country_codes="SHEAF fixed ISO3 alpha to USDA PSD Country_Code; ambiguous codes excluded",
        rows=int(len(q)),matched_wheat_maize=int((q.commodity_match=="provisional_wheat_maize").sum()),
        ratio_gt_one=int(q.ratio_gt_one_flag.sum()),
        disclaimer="Exploratory USDA benchmarks only. FAOSTAT national denominator, actual self-sufficiency and food security NOT derived.",
        status_counts=summary.to_dict(orient="records"))
    (OUT/"benchmark_manifest.json").write_text(json.dumps(manifest,indent=2))
    print(json.dumps(manifest,indent=2),flush=True)
    print("PASS: national USDA PSD reference, explicit rice exclusion, unresolved country/status diagnostics",flush=True)
if __name__=="__main__":main()

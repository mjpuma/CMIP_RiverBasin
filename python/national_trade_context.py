"""Join basin-country crop contributions to SHEAF's 2019-2021 trade-network structure.

Trade-matrix magnitudes are treated as unit-agnostic, as in SHEAF; this
does NOT measure national import dependency or basin-level food movements.
"""
import json,os,re
from pathlib import Path
from urllib.request import urlretrieve
import numpy as np,pandas as pd

ROOT=Path(os.environ.get("MAPSPAM_DEST","results/food_typology_all_crops"))
OUT=ROOT/"national_trade_bridge"
BASE="https://raw.githubusercontent.com/mjpuma/sheaf-model/main/data/faostat_network/"
FSC="https://raw.githubusercontent.com/mjpuma/FoodShockCascadeModel/master/outputs/export_for_partners/country_lookup_ISO3_FAO.csv"
CROPS={"wheat":"Wheat","maize":"Maize","rice":"Rice"}
def clean_iso(x):
    v=str(x).strip().upper()
    return v if re.fullmatch(r"[A-Z]{3}",v) and v not in {"NUL","NAN"} else None
def get(name):
    target=OUT/name
    urlretrieve(BASE+name,target)
    return target
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    src=pd.read_csv(ROOT/"country_accounting"/"basin_country_crop_contributions.csv")
    assert set(CROPS).issubset(set(src.crop))
    conv=pd.read_csv(get("country_conversion_table.csv"),encoding="utf-8-sig")
    conv["iso3"]=conv["ISO3 alpha"].map(clean_iso)
    conv["fao_code"]=pd.to_numeric(conv["FAOSTAT"],errors="coerce")
    # Historic reporting entities and disputed codes are not safely
    # coalesced onto a contemporary country when country mapping is ambiguous.
    pairs=conv.dropna(subset=["fao_code","iso3"])[["fao_code","iso3"]].drop_duplicates()
    fao_conflict=pairs.groupby("fao_code").iso3.nunique()
    good_codes=set(fao_conflict[fao_conflict==1].index)
    fao={int(x.fao_code):x.iso3 for _,x in pairs[pairs.fao_code.isin(good_codes)].iterrows()}
    names=conv.dropna(subset=["iso3"])[["Country","iso3"]].drop_duplicates()
    name_conflict=names.groupby("Country").iso3.nunique()
    good_names=set(name_conflict[name_conflict==1].index)
    name={x.Country:x.iso3 for _,x in names[names.Country.isin(good_names)].iterrows()}
    # SHEAF-documented limited aliases.
    name.update({"China (mainland)":"CHN","Cote dIvoire":"CIV","Taiwan":"TWN"})
    fao.update({41:"CHN",107:"CIV",214:"TWN"})
    # Source-specific supplemental adapter; SHEAF's mapping stays immutable.
    fsc_path=OUT/"foodshock_country_lookup_ISO3_FAO.csv"
    urlretrieve(FSC,fsc_path)
    fsc=pd.read_csv(fsc_path,dtype={"fao_code":"Int64","iso3":"string","m49":"string"})
    fsc["iso3"]=fsc.iso3.map(clean_iso)
    assert not fsc.duplicated(["fao_code"]).any(), "Ambiguous FSC FAOSTAT code"
    fscmap={int(row.fao_code):row.iso3 for _,row in fsc.dropna(subset=["fao_code","iso3"]).iterrows()}
    conflicts={str(k):{"sheaf_iso3":v,"fsc_iso3":fscmap[k]} for k,v in fao.items()
               if k in fscmap and fscmap[k]!=v}
    rescued={k:v for k,v in fscmap.items() if k not in fao}
    assert fscmap.get(276)=="SDN", "Expected Sudan FAOSTAT code 276"
    assert fsc.loc[fsc.iso3.eq("DEU"),"fao_code"].eq(79).any()
    assert fsc.loc[fsc.iso3.eq("DEU"),"m49"].astype(str).eq("276").any()
    (OUT/"crosswalk_compatibility_audit.json").write_text(json.dumps(dict(
        sheaf_mapping_unchanged=True,
        supplementary_mapping=FSC,
        imported_fsc_rows=int(len(fsc)),sheaf_fsc_conflicts=conflicts,
        supplemental_codes_eligible=rescued,
        critical_disambiguation="FAOSTAT 276: Sudan (SDN); M49 276: Germany (DEU)",
        interpretation="Source-specific adapters; preserve all conflicts; never silently harmonize."
    ),indent=2))
    # Explicitly flag any source mapping conflicts and preserve original keys.
    assert src["iso3_clean"].dropna().map(clean_iso).notna().all()
    src=src[(src.variable=="production") & (src.crop.isin(CROPS))].copy()
    src["join_iso3"]=src.iso3_clean.map(clean_iso)
    src["join_status"]=np.where(src.is_residual,"unassigned_residual",np.where(src.join_iso3.notna(),"iso3_candidate","unmapped_country"))
    outputs=[];audit=[]
    for crop,filename in CROPS.items():
        matrix=pd.read_csv(get(f"{filename}_Avg20192021E0.csv"),index_col=0)
        assert matrix.index.is_unique and matrix.columns.is_unique
        values=matrix.apply(pd.to_numeric,errors="raise")
        assert values.notna().all().all() and (values.to_numpy()>=0).all()
        exporter=matrix.index.to_series().map(name)
        importer=pd.Series([fao.get(int(s),rescued.get(int(s))) if str(s).isdigit() else None for s in matrix.columns],index=matrix.columns)
        importer_source=pd.Series(["sheaf_fixed" if str(c).isdigit() and int(c) in fao else
                                   "foodshock_supplement" if str(c).isdigit() and int(c) in rescued else
                                   "unmapped" for c in matrix.columns],index=matrix.columns)
        # Existing country conversion contains historical entities and possible
        # ambiguities. Do not silently aggregate unmapped nodes into a nation.
        known_exp=exporter.notna()
        known_imp=importer.notna()
        trades=values.loc[known_exp.values,known_imp.values].copy()
        trades.index=exporter[known_exp].values
        trades.columns=importer[known_imp].values
        # No diagonal assumption: domestic/internal entries, if any, are excluded
        # when computing cross-border partner shares.
        bilateral=trades.stack().rename("network_weight").reset_index()
        bilateral.columns=["exporter_iso3","importer_iso3","network_weight"]
        bilateral=bilateral[bilateral.exporter_iso3!=bilateral.importer_iso3]
        bilateral=bilateral.groupby(["exporter_iso3","importer_iso3"],as_index=False).network_weight.sum()
        inbound=bilateral.groupby("importer_iso3").network_weight.sum()
        outbound=bilateral.groupby("exporter_iso3").network_weight.sum()
        q=src[src.crop==crop].copy()
        q["network_import_weight"]=q.join_iso3.map(inbound)
        q["network_export_weight"]=q.join_iso3.map(outbound)
        q["matched_trade_node"]=q.join_iso3.isin(set(inbound.index)|set(outbound.index))
        # These are relative fractions for comparing exposure to the network;
        # not a % of national domestic supply, and never a flow from the basin.
        q["network_import_to_total_weight_ratio"]=q.network_import_weight/(q.network_import_weight+q.network_export_weight)
        q["network_import_to_total_weight_ratio"]=q.network_import_to_total_weight_ratio.where(np.isfinite(q.network_import_to_total_weight_ratio))
        q["trade_window"]="2019-2021 mean"
        q["production_year"]=2020
        q["national_import_dependency"]=np.nan
        q["basin_share_of_national_production"]=np.nan
        outputs.append(q)
        bilateral["crop"]=crop
        bilateral.to_csv(OUT/f"{crop}_mapped_bilateral_network.csv",index=False)
        audit.append(dict(crop=crop,matrix_exporter_nodes=int(len(matrix)),matrix_importer_nodes=int(len(matrix.columns)),
             importer_code_sources={str(k):int(v) for k,v in importer_source.value_counts().items()},
             supplementary_importer_codes={str(c):importer[c] for c in matrix.columns if importer_source[c]=="foodshock_supplement"},
             unmatched_exporter_labels=sorted(map(str,matrix.index[~known_exp.values])),
             unmatched_importer_codes=sorted(map(str,matrix.columns[~known_imp.values])),
             eligible_country_intersections=int(q.join_iso3.notna().sum()),
             network_matched_intersections=int(q.matched_trade_node.sum()),
             note="weights are unit-agnostic per SHEAF; the ratio is not national import dependence"))
    result=pd.concat(outputs,ignore_index=True)
    assert len(result)==len(src) and not result.duplicated(["intersection_id","crop"]).any()
    result.to_csv(OUT/"basin_country_grain_trade_context.csv",index=False)
    (OUT/"trade_network_audit.json").write_text(json.dumps(dict(sheaf_source=BASE,source_window="2019-2021 mean",
        mapspam_year=2020,country_crosswalk="SHEAF country_conversion_table.csv, candidate only; unresolved mappings retained",
        cross_border_only=True,crops=audit),indent=2))
    print(json.dumps(audit,indent=2),flush=True)
    print("PASS: wheat, maize, rice country-level trade-structure context; no national balances asserted",flush=True)
if __name__=="__main__":main()

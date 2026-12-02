"""Compare native pixels, no resampling or missing-value imputation."""
import hashlib,json,zipfile,tempfile
from pathlib import Path
import requests,rasterio,numpy as np,pandas as pd
from food_production import BASE,DEST
URL="https://www.dropbox.com/scl/fi/sw2z9pimrkqqv71pqf5z8/spam2020V2r2_global_harvested_area.geotiff.zip?dl=1&rlkey=e11l395kofek5233pj4e1t9wf"
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        archive=Path(tmp)/"source.zip"
        digest=hashlib.sha256()
        with requests.get(URL,stream=True,timeout=(30,120)) as r:
            r.raise_for_status()
            with archive.open("wb") as f:
                for chunk in r.iter_content(1024*1024):
                    f.write(chunk);digest.update(chunk)
        assert zipfile.is_zipfile(archive),"Source response is not a ZIP"
        with zipfile.ZipFile(archive) as z,rasterio.open(BASE+"spam2020-harvested_area-all.tif") as cog:
            manifest=dict(url=URL,archive_sha256=digest.hexdigest(),bytes=archive.stat().st_size,members=z.namelist(),cog=cog.name)
            (DEST/"original_area_manifest.json").write_text(json.dumps(manifest,indent=2))
            for i,code in enumerate(cog.descriptions,1):
                suffix=f"_H_{code.upper()}_A.tif".lower()
                matches=[n for n in z.namelist() if n.lower().endswith(suffix)]
                assert len(matches)==1,(code,matches)
                local=Path(tmp)/"crop.tif"
                with z.open(matches[0]) as src,local.open("wb") as dst:
                    import shutil
                    shutil.copyfileobj(src,dst)
                with rasterio.open(local) as src:
                    assert src.shape==cog.shape and src.crs==cog.crs
                    corners=[(0,0),(src.width,0),(0,src.height),(src.width,src.height)]
                    delta=max(abs(a-b) for ij in corners for a,b in zip(src.transform*ij,cog.transform*ij))
                    assert delta<=1e-6,(code,delta)
                    counts=dict(crop=code,source_nodata=src.nodata,cog_nodata=cog.nodata,max_corner_delta_deg=delta,mask_mismatches=0,value_mismatches=0,source_valid=0,cog_valid=0,source_zero=0,cog_zero=0,max_abs_difference=0.0)
                    from rasterio.windows import Window
                    for y in range(0,src.height,128):
                        w=Window(0,y,src.width,min(128,src.height-y))
                        a=src.read(1,window=w,masked=True).astype("float64").filled(np.nan)
                        b=cog.read(i,window=w,masked=True).astype("float64").filled(np.nan)
                        av=np.isfinite(a);bv=np.isfinite(b);both=av&bv
                        counts["mask_mismatches"]+=int((av!=bv).sum())
                        counts["value_mismatches"]+=int((a[both]!=b[both]).sum())
                        counts["source_valid"]+=int(av.sum());counts["cog_valid"]+=int(bv.sum())
                        counts["source_zero"]+=int((a==0).sum());counts["cog_zero"]+=int((b==0).sum())
                        counts["max_abs_difference"]=max(counts["max_abs_difference"],float(np.max(np.abs(a[both]-b[both]),initial=0)))
                local.unlink()
                rows.append(counts)
                pd.DataFrame(rows).to_csv(DEST/"original_area_equivalence.csv",index=False)
                print(counts,flush=True)
    d=pd.DataFrame(rows)
    assert len(d)==46
    assert d.mask_mismatches.sum()==0 and d.value_mismatches.sum()==0,"Original and COG differ"
if __name__=="__main__":main()

"""Discover authoritative original release assets; do not infer missing-value semantics."""
import json
from pathlib import Path
import requests
from food_production import DEST
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    url="https://dataverse.harvard.edu/api/datasets/:persistentId/"
    r=requests.get(url,params={"persistentId":"doi:10.7910/DVN/SWPENT"},timeout=120)
    if r.status_code==403:
        # Official MapSPAM data center links, verified 2026-12-02.
        urls={
            "readme":"https://www.dropbox.com/scl/fi/n5qyf8uk2ylwg8zmvbmng/Readme_SPAM2020V2r2.txt?dl=1&rlkey=riphyjg4k2drkvt8ak9l8g4jk",
            "harvested_area_csv":"https://www.dropbox.com/scl/fi/py1g3yovxt8ws7hcfq3ys/spam2020V2r2_global_harvested_area.csv.zip?dl=1&rlkey=6oay3zyojlhcz1416qsf10o31",
            "production_csv":"https://www.dropbox.com/scl/fi/asxrhdtpvu2kbymii5a6z/spam2020V2r2_global_production.csv.zip?dl=1&rlkey=lhoh7dpeskozqhuh7lli20udu",
            "harvested_area_tiff":"https://www.dropbox.com/scl/fi/sw2z9pimrkqqv71pqf5z8/spam2020V2r2_global_harvested_area.geotiff.zip?dl=1&rlkey=e11l395kofek5233pj4e1t9wf"
        }
        import hashlib
        report={}
        for name,link in urls.items():
            with requests.get(link,stream=True,timeout=120) as response:
                response.raise_for_status()
                if name=="readme":
                    body=response.content
                    assert len(body)<2000000 and b"<html" not in body[:500].lower()
                    (DEST/"Readme_SPAM2020V2r2.txt").write_bytes(body)
                    print(body.decode("utf-8",errors="replace"),flush=True)
                    report[name]=dict(url=link,sha256=hashlib.sha256(body).hexdigest())
                else:
                    signature=next(response.iter_content(chunk_size=1024))
                    assert signature.startswith(b"PK"),(name,"not a ZIP archive")
                    report[name]=dict(url=link,content_length=response.headers.get("Content-Length"),zip_signature=True)
        (DEST/"official_download_manifest.json").write_text(json.dumps(report,indent=2))
        print(json.dumps(report,indent=2),flush=True)
        return
    r.raise_for_status()
    data=r.json()["data"]
    version=data["latestVersion"]
    assert data["persistentUrl"].endswith("10.7910/DVN/SWPENT")
    files=[]
    for entry in version["files"]:
        f=entry["dataFile"]
        files.append(dict(id=f["id"],name=f["filename"],size_bytes=f.get("filesize"),checksum=f.get("checksum"),description=entry.get("description"),restricted=entry.get("restricted"),content_type=f.get("contentType")))
    result=dict(doi=data["persistentUrl"],version=[version["versionNumber"],version["versionMinorNumber"]],metadata=version.get("metadataBlocks"),files=files)
    (DEST/"original_release_manifest.json").write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!="metadata"},indent=2),flush=True)
if __name__=="__main__":main()

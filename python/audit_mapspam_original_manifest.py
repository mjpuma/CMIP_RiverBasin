"""Discover authoritative original release assets; do not infer missing-value semantics."""
import json
from pathlib import Path
import requests
from food_production import DEST
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    url="https://dataverse.harvard.edu/api/datasets/:persistentId/"
    r=requests.get(url,params={"persistentId":"doi:10.7910/DVN/SWPENT"},timeout=120)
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

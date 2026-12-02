"""Discover upstream code through official links, recording evidence rather than inferring semantics."""
import json,re
from pathlib import Path
import requests
from urllib.parse import urlparse
from food_production import DEST
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    session=requests.Session()
    session.headers["User-Agent"]="RBFST-reproducibility-audit"
    pages=["https://foresight.cgiar.org/spam/","https://www.mapspam.info/","https://www.ifpri.org/blog/webinar-launching-spam2020-latest-innovation-global-crop-mapping/"]
    candidates=set()
    report=[]
    for url in pages:
        try:
            r=session.get(url,timeout=45)
            links=re.findall(r'https?://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',r.text)
            candidates.update(x.rstrip(".") for x in links if "spam" in x.lower())
            report.append(dict(url=url,status=r.status_code,links=links))
        except requests.RequestException as e:report.append(dict(url=url,error=str(e)))
    for q in ["spam2020","mapspam in:name","spatial production allocation model in:description"]:
        r=session.get("https://api.github.com/search/repositories",params={"q":q,"per_page":30},timeout=45)
        report.append(dict(query=q,status=r.status_code))
        if r.ok:
            candidates.update(x["html_url"] for x in r.json().get("items",[]))
    (DEST/"discovery.json").write_text(json.dumps(dict(pages=report,candidates=sorted(candidates)),indent=2))
    print(json.dumps(dict(pages=report,candidates=sorted(candidates)),indent=2),flush=True)
    assert candidates,"No upstream candidates found"
    evidence=[]
    for url in sorted(candidates):
        name=urlparse(url).path.strip("/")
        try:
            r=session.get("https://api.github.com/repos/"+name,timeout=30)
            if not r.ok:continue
            m=r.json()
            head=session.get("https://api.github.com/repos/"+name+"/commits/"+m["default_branch"],timeout=30)
            if not head.ok:continue
            sha=head.json()["sha"]
            tree=session.get("https://api.github.com/repos/"+name+"/git/trees/"+sha,params={"recursive":1},timeout=45)
            if not tree.ok:continue
            paths=[x["path"] for x in tree.json().get("tree",[]) if x["type"]=="blob" and re.search(r'\.(r|rmd|py)$',x["path"],re.I)]
            selected=[p for p in paths if re.search(r'post|output|export|raster|tif|result|write|aggregate',p,re.I)]
            entry=dict(repo=name,commit=sha,description=m.get("description"),paths=paths,selected=selected,tree_truncated=tree.json().get("truncated"))
            evidence.append(entry)
            for path in selected[:30]:
                res=session.get("https://raw.githubusercontent.com/"+name+"/"+sha+"/"+path,timeout=30)
                if not res.ok:continue
                matches=[]
                lines=res.text.splitlines()
                for i,line in enumerate(lines):
                    if re.search(r'round\s*\(|trunc\s*\(|is\.na\s*\(|NAflag|writeRaster|rasterize|replace_na|na\.rm|==\s*0|>\s*0|nodata',line,re.I):
                        matches.append(dict(line=i+1,context=lines[max(0,i-2):i+3]))
                if matches:
                    entry.setdefault("evidence",[]).append(dict(path=path,matches=matches))
                    print(name,sha,path,json.dumps(matches[:15]),flush=True)
        except requests.RequestException as e:evidence.append(dict(repo=name,error=str(e)))
        (DEST/"source_evidence.json").write_text(json.dumps(evidence,indent=2))
    assert evidence,"No repositories inspected"
if __name__=="__main__":main()

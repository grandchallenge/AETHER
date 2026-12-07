"""Shared projection of retained real DAGs and frozen hypothetical cuts."""
import importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("kr01_source_project",ROOT.parent/"knowledge-reuse"/"project.py")
source=importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)
load,sha,PATH=source.load,source.sha,source.PATH
def cases():
    rows=[]
    acquisition=json.loads((ROOT.parent/"knowledge-reuse"/"acquisition.json").read_text())
    verified={r["pr"]:(r["merge"],r["sha256"]) for r in acquisition["files"]}
    for n,h,digest,nodes,edges in load():
        assert verified[n]==(h,digest)
        rows.append((n,f"https://github.com/grandchallenge/MATHSOLVE/blob/{h}/{PATH}",digest,nodes,edges))
    _,_,_,nodes,edges=rows[-1]
    a=("HC-R021-L030","HC-R021-L033")
    b=("HC-R021-L030","HC-R021-L031")
    assert {a,b}<=edges
    changed=dict(nodes)
    assert changed["HC-R021-L034"]!="unknown"
    changed["HC-R021-L034"]="unknown"
    digest=sha((ROOT/"PROTOCOL.md").read_bytes())
    for label,ns,es in [("C1",nodes,edges-{a}),("C2",nodes,edges-{a,b}),("C3",nodes,edges),("C4",changed,edges),("C5",changed,edges)]:
        rows.append((label,f"urn:gcl:fii-kr02:{label}",digest,ns,es))
    return rows
def main():
    for label,url,digest,nodes,edges in cases():
        print("cut",label,url,digest,sep="\t")
        for n,s in sorted(nodes.items()):print("node",n,s,sep="\t")
        for a,b in sorted(edges):print("edge",a,b,sep="\t")
        print("end")
if __name__=="__main__":main()

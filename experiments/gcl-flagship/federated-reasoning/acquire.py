"""Acquire exact public PRs, guide heading evidence and retained check inventory."""
import datetime,hashlib,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PAIRS=[(1441,4040,["L026","L027"],"A presentation-independent design test: Hamiltonian residues (L026/L027)"),(1453,4076,["L030","L031","L032"],"Relational reconstruction on the genuine RM source (L030–L032)"),(1456,4082,["L033","L034"],"The trace radical of reverse morphisms (L033/L034)")]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
requests=0
def read(path,raw=False):
    global requests
    requests+=1
    args=["gh","api"]
    if raw:args+=["-H","Accept: application/vnd.github.raw+json"]
    return subprocess.check_output(args+[path])
def pr(repo,n):
    x=json.loads(read(f"repos/grandchallenge/{repo}/pulls/{n}"))
    return dict(number=n,body=x["body"],head=x["head"]["sha"],merge=x["merge_commit_sha"],merged=x["merged"],merged_at=x["merged_at"],url=x["html_url"])
def main():
    t=time.perf_counter_ns();start=now();rows=[]
    for sn,pn,lemmas,heading in PAIRS:
        s=pr("MATHSOLVE",sn);p=pr("MATH-PROGRAMME",pn)
        assert s["merged"] and p["merged"] and s["merge"] in p["body"] and s["merged_at"]<=p["merged_at"]
        assert all(l in s["body"] for l in lemmas)
        path="docs/domains/HC_001_RESEARCH_GUIDE.md"
        guide=read(f"repos/grandchallenge/MATH-PROGRAMME/contents/{path}?ref={p['merge']}",True)
        assert ("### "+heading) in guide.decode().splitlines()
        checks=json.loads(read(f"repos/grandchallenge/MATH-PROGRAMME/commits/{p['head']}/check-runs?per_page=100"))
        assert checks["total_count"]==len(checks["check_runs"])<100
        selected=[{k:x[k] for k in ("id","name","head_sha","status","conclusion","html_url")} for x in checks["check_runs"]]
        assert all(x["head_sha"]==p["head"] and x["status"]=="completed" and x["conclusion"] for x in selected)
        rows.append(dict(source=s,publication=p,lemmas=lemmas,guide=dict(path=path,heading=heading,sha256=hashlib.sha256(guide).hexdigest()),checks=sorted(selected,key=lambda x:x["id"])))
    out=dict(start=start,end=now(),elapsed_ns=time.perf_counter_ns()-t,requests=requests,pairs=rows,limits="Retrospective exact immutable subject checks as observed now, not historical contemporaneous inventories or independent mathematical attestation.")
    (ROOT/"capture.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print([(r["source"]["number"],r["publication"]["number"],len(r["checks"])) for r in rows],requests,out["elapsed_ns"])
if __name__=="__main__":main()

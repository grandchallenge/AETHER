"""Fresh immutable readback; never overwrite original source files."""
import datetime,json,subprocess,time
from project import ROOT, PATH, sha, load
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
t=time.perf_counter_ns(); rows=[]
for n,h,digest,nodes,edges in load():
    s=time.perf_counter_ns()
    raw=subprocess.check_output(["gh","api","-H","Accept: application/vnd.github.raw+json",f"repos/grandchallenge/MATHSOLVE/contents/{PATH}?ref={h}"])
    assert sha(raw)==digest
    rows.append(dict(pr=n,merge=h,sha256=digest,bytes=len(raw),elapsed_ns=time.perf_counter_ns()-s))
out=dict(start_utc=start,end_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_ns=time.perf_counter_ns()-t,requests=len(rows),bytes=sum(r["bytes"] for r in rows),files=rows,limits="Application response bytes only; six immutable reads; no live polling or per-arm network savings. Scouting excluded.")
(ROOT/"acquisition.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
print(json.dumps(out))

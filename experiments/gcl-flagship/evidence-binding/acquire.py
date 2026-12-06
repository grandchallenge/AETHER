"""Read-only acquisition of the two native identities, retaining public fields."""
import datetime, json, subprocess, time
from pathlib import Path
root = Path(__file__).resolve().parent
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(repo, n):
    return json.loads(subprocess.check_output(["gh","api",f"repos/grandchallenge/{repo}/pulls/{n}","--jq", "{number,html_url,body,state,merged,merged_at,head_sha:.head.sha,merge_commit_sha}"]))
start = now()
t = time.perf_counter_ns()
publication = read("MATH-PROGRAMME",4082)
source = read("MATHSOLVE",1456)
record = dict(start_utc=start,end_utc=now(),elapsed_ns=time.perf_counter_ns()-t,requests=2,publication=publication,source=source,limits="Two sequential public PR identity reads; not atomic or a fresh check census.")
(root/"readback.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")

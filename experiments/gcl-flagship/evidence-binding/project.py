"""Common, source-verified input projection; both arms pay this cost."""
import hashlib,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
def load(p):
    data=p.read_bytes()
    return json.loads(data),hashlib.sha256(data).hexdigest()
x,xd=load(root.parent/"hc-4082-current-observation.json")
y,yd=load(root/"readback.json")
pd=hashlib.sha256((root/"PROTOCOL.md").read_bytes()).hexdigest()
assert xd=="62f7b3f9853f6766c19398a52bc3e58673d7362cf87ab7179d76629a848d8404"
p,s=x["observed"],x["source"]
q,r=y["publication"],y["source"]
h=p["head_sha"]; m=s["merge_commit_sha"]
assert x["bookended_identity_stable"] and p["state"]=="open" and not p["merged"] and s["merged"]
assert p["number"]==q["number"]==4082 and s["number"]==r["number"]==1456
assert p["html_url"]==q["html_url"] and s["html_url"]==r["html_url"]
assert q["merged"] and q["state"]=="closed" and q["head_sha"]==h and q["body"]==p["body"]
assert r["merged"] and r["merge_commit_sha"]==m and r["head_sha"]==s["head_sha"] and r["body"]==s["body"]
assert f"Protected source MATHSOLVE #1456 {m}" in p["body"]
assert q["merge_commit_sha"]!=h and s["base_sha"]!=m
checks=sorted(x["exact_head_checks"],key=lambda c:c["id"])
assert len(checks)==len({c["id"] for c in checks})==27
assert all(c["head_sha"]==h and c["status"]=="completed" for c in checks)
assert [sum(c["conclusion"]==k for c in checks) for k in ("success","skipped")]==[19,8]
cases=[
 ("observed_open","open",h,m),
 ("observed_merged","merged",h,m),
 ("cf_head_changed","open",q["merge_commit_sha"],m),
 ("cf_head_unknown","open","unknown",m),
 ("cf_source_changed","open",h,s["base_sha"]),
 ("cf_source_unknown","open",h,"unknown"),
]
for name,state,head,observed in cases:
    i=0
    def emit(entity,attr,value,uri,digest):
        global i
        i+=1
        print(name,i,entity,attr,value,uri,digest,sep="\t")
    cf=f"urn:gcl:fii-eb01:{name}"
    later=name=="observed_merged"
    emit(4082,1,head,cf if head!=h else p["html_url"],pd if head!=h else (yd if later else xd))
    emit(4082,2,state,p["html_url"],yd if later else xd)
    emit(4082,3,m,p["html_url"],yd if later else xd)
    emit(4082,4,observed,cf if observed!=m else s["html_url"],pd if observed!=m else (yd if later else xd))
    for c in checks:
        emit(c["id"],5,c["head_sha"],c["html_url"],xd)
        emit(c["id"],6,c["conclusion"],c["html_url"],xd)
        emit(c["id"],7,4082,c["html_url"],xd)

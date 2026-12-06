"""EB01-D1, separate same-language comparison; primary results immutable."""
import argparse, json, statistics, subprocess, sys
from pathlib import Path
from benchmark import ROOT, run, validate, sha
p=argparse.ArgumentParser()
p.add_argument("control",type=Path)
p.add_argument("treatment",type=Path)
p.add_argument("--build-ns",required=True,type=int)
a=p.parse_args()
control=[str(a.control.resolve())]
treatment=[str(a.treatment.resolve())]
primary=(ROOT/"results.json").read_bytes()
original=json.loads(primary)
assert sha(a.treatment.read_bytes())==original["binary_sha256"],"different treatment binary"
expected=(ROOT/"answers.tsv").read_bytes()
project=[sys.executable,str(ROOT/"project.py")]
data,_=run(project)
assert sha(data)==original["projection_sha256"] and sha(expected)==original["answer_sha256"]
for cmd in (control,treatment):
    result,_=run(cmd,data)
    assert result==expected
    validate(data,result)
raw=[]
for i in range(21):
    d,pt=run(project)
    assert d==data
    row={"pair":i+1,"first":"direct_rust" if i%2==0 else "aether","projection_ns":pt}
    for name,cmd in ([("direct_rust",control),("aether",treatment)] if i%2==0 else [("aether",treatment),("direct_rust",control)]):
        result,dt=run(cmd,d)
        assert result==expected
        validate(d,result)
        row[name+"_ns"]=dt
        row[name+"_total_ns"]=dt+pt
    raw.append(row)
stats={key:{"median":statistics.median(r[key] for r in raw),"min":min(r[key] for r in raw),"max":max(r[key] for r in raw)} for key in ("projection_ns","direct_rust_ns","aether_ns","direct_rust_total_ns","aether_total_ns")}
ratio=statistics.median(r["aether_total_ns"]/r["direct_rust_total_ns"] for r in raw)
result=dict(primary_sha256=sha(primary),diagnostic_protocol_sha256=sha((ROOT/"DIAGNOSTIC.md").read_bytes()),control_binary_sha256=sha(a.control.read_bytes()),treatment_binary_sha256=sha(a.treatment.read_bytes()),control_build_ns=a.build_ns,answer_sha256=sha(expected),projection_sha256=sha(data),implementation_commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),raw=raw,stats=stats,median_paired_ratio=ratio,local_cost_signal=ratio<=0.8,institutional_adoption_gate="NOT_EVALUATED")
assert (ROOT/"results.json").read_bytes()==primary
(ROOT/"diagnostic-results.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in result.items() if k!="raw"},sort_keys=True,indent=2))

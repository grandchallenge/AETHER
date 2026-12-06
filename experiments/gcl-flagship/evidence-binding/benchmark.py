"""Frozen EB01 paired replay; no native writes or network calls."""
import argparse, collections, hashlib, json, platform, statistics, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[2]
CASES={
 "observed_open":("open","bound","match"),
 "observed_merged":("merged","bound","match"),
 "cf_head_changed":("open","stale","match"),
 "cf_head_unknown":("open","unknown","match"),
 "cf_source_changed":("open","bound","mismatch"),
 "cf_source_unknown":("open","bound","unknown"),
}
def sha(data): return hashlib.sha256(data).hexdigest()
def run(command,data=None):
    start=time.perf_counter_ns()
    result=subprocess.run(command,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=30)
    assert not result.stderr, result.stderr
    return result.stdout,time.perf_counter_ns()-start
def validate(projected,answer):
    inputs={}
    for line in projected.decode().splitlines():
        case,i,e,a,v,uri,digest=line.split("\t")
        key=(case,int(i))
        assert key not in inputs and len(digest)==64 and uri
        inputs[key]=(int(e),int(a),v,uri,digest)
    assert len(inputs)==510
    counts=collections.Counter()
    seen=set()
    for line in answer.decode().splitlines():
        case,entity,tag,value,ids=line.split("\t")
        e=int(entity)
        assert (case,e,tag) not in seen
        seen.add((case,e,tag))
        assert case in CASES
        state,check,source=CASES[case]
        support=[inputs[case,int(i)] for i in ids.split(",")]
        keys={(row[0],row[1]) for row in support}
        assert len(keys)==len(support)
        if tag=="context_state":
            assert e==4082 and value==state and keys=={(4082,2)}
        elif tag.startswith("source_"):
            assert e==4082 and tag=="source_"+source and keys=={(4082,3),(4082,4)}
            assert value==next(r[2] for r in support if r[1]==3)
        else:
            assert tag=="check_"+check and keys=={(4082,1),(e,5),(e,6),(e,7)}
            assert value==next(r[2] for r in support if r[1]==6)
            counts[case,value]+=1
        counts[case,tag]+=1
    assert len(seen)==174
    for case,(state,check,source) in CASES.items():
        assert counts[case,"context_state"]==counts[case,"source_"+source]==1
        assert counts[case,"check_"+check]==27
        assert counts[case,"success"]==19 and counts[case,"skipped"]==8
    return counts
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("binary",type=Path)
    parser.add_argument("--verify-only",action="store_true")
    parser.add_argument("--build-ns",type=int)
    args=parser.parse_args()
    binary=args.binary.resolve()
    project=[sys.executable,str(ROOT/"project.py")]
    control=[sys.executable,str(ROOT/"control.py")]
    treatment=[str(binary)]
    data,_=run(project)
    baseline,_=run(control,data)
    actual,_=run(treatment,data)
    assert actual==baseline,"answer/proof support mismatch"
    counts=validate(data,actual)
    if args.verify_only:
        print("PASS: 6 scenarios; 174 exact answer/support rows; 510 source rows; 19 success + 8 skipped each; unknown distinct from stale")
        return
    assert args.build_ns is not None and args.build_ns>0
    raw=[]
    for i in range(21):
        d,pt=run(project)
        assert d==data
        timings={"projection_ns":pt}
        for name,command in ([("control",control),("aether",treatment)] if i%2==0 else [("aether",treatment),("control",control)]):
            result,dt=run(command,d)
            assert result==baseline
            validate(d,result)
            timings[name+"_ns"]=dt
            timings[name+"_total_ns"]=dt+pt
        timings["pair"]=i+1
        timings["first"]="control" if i%2==0 else "aether"
        raw.append(timings)
    stats={}
    for key in ("projection_ns","control_ns","aether_ns","control_total_ns","aether_total_ns"):
        values=[r[key] for r in raw]
        stats[key]={"median":statistics.median(values),"min":min(values),"max":max(values)}
    ratios=[r["aether_total_ns"]/r["control_total_ns"] for r in raw]
    ratio=statistics.median(ratios)
    result=dict(protocol_sha256=sha((ROOT/"PROTOCOL.md").read_bytes()),
        readback_sha256=sha((ROOT/"readback.json").read_bytes()),
        projection_sha256=sha(data),projection_bytes=len(data),source_rows=len(data.splitlines()),
        answer_sha256=sha(actual),answer_rows=len(actual.splitlines()),
        binary_sha256=sha(binary.read_bytes()),build_ns=args.build_ns,
        python=platform.python_version(),architecture=platform.machine(),kernel=platform.release(),
        rustc=subprocess.check_output([str(Path.home()/".cargo/bin/rustc"),"--version"],text=True).strip(),
        implementation_commit=subprocess.check_output(["git","-C",str(REPO),"rev-parse","HEAD"],text=True).strip(),
        acquisition=json.loads((ROOT/"readback.json").read_text())["elapsed_ns"],
        acquisition_requests=2,scenarios={k:{a:b for (c,a),b in counts.items() if c==k} for k in CASES},
        raw=raw,stats=stats,median_paired_ratio=ratio,local_cost_signal=ratio<=0.8,
        institutional_adoption_gate="NOT_EVALUATED")
    (ROOT/"answers.tsv").write_bytes(actual)
    (ROOT/"results.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="raw"},indent=2,sort_keys=True))
if __name__=="__main__": main()

"""Independent set semantics and support-subset validation, plus frozen timing."""
import argparse,collections,json,platform,statistics,subprocess,sys,time
from pathlib import Path
from project import ROOT,cases,sha
MODES=("native-separate","native-shared","direct-shared")
def infer(facts):
    a=collections.defaultdict(set)
    for _,e,k,v,*_ in facts:a[k].add((e,v))
    covers={("coverage",l,p) for l,s in a[3] for p,t in a[5] if s==t
            for q,m in a[4] if q==s and (p,m) in a[6] and (p,l) in a[11]}
    reach={(r,r) for r,v in a[2] if v=="root"}
    while True:
        more=reach|{(r,b) for r,x in reach for y,b in a[1] if x==y}
        if more==reach:break
        reach=more
    impact={("impact",r,p) for r,l in reach for _,k,p in covers if l==k}
    applicable={("applicable",r,c,k) for _,r,p in impact for c,q in a[8] if p==q
                for z,h in a[9] if c==z and (p,h) in a[7]
                for y,k in a[10] if y==c}
    unknown={("unknown_evidence",r,p) for _,r,p in impact if (p,"unknown") in a[7]}
    return covers|impact|applicable|unknown
def reference():
    refs={}
    for case,scope,rows in cases():
        visible={r[0]:r for r in rows if scope or not r[-1]}
        assert all(r[4] and len(r[5])==64 for r in visible.values())
        refs[case]=(visible,infer(visible.values()))
    actual=refs["actual"][1]
    assert actual==refs["restricted_permitted"][1]
    assert refs["restricted_public"][1]==refs["omitted_public"][1]
    assert refs["restricted_public"][1]<actual
    # All affected publications remain in scope under candidate uncertainty.
    without_checks={r for r in actual if r[0]!="applicable"}
    for case in ("unknown_head","mismatch_head"):
        assert {r for r in refs[case][1] if r[0] in ("coverage","impact")}==without_checks
    lost={r for r in actual if r[0]=="applicable" and r not in refs["mismatch_head"][1]}
    check_ids={r[1] for r in refs["actual"][0].values() if r[2]==8 and r[3]=="24082"}
    assert lost=={r for r in actual if r[0]=="applicable" and r[2] in check_ids}
    assert {r for r in refs["unknown_head"][1] if r[0]!="unknown_evidence"}==refs["mismatch_head"][1]
    assert {r for r in refs["unknown_head"][1] if r[0]=="unknown_evidence"}=={("unknown_evidence",k[1],k[2]) for k in actual if k[0]=="impact" and k[2]=="24082"}
    return refs
def validate(raw,refs):
    groups=collections.defaultdict(dict); verified=set()
    for line in raw.decode().splitlines():
        case,round_,*rest=line.split("\t")
        i=int(round_);assert 0<=i<5
        *key,support=rest; key=tuple(key)
        visible,expected=refs[case]
        ids=tuple(map(int,support.split(",")))
        assert ids and len(set(ids))==len(ids)
        assert key in expected and key not in groups[case,i]
        groups[case,i][key]=ids
        if (case,key,ids) not in verified:
            assert key in infer([visible[x] for x in ids]),(case,key,ids)
            verified.add((case,key,ids))
    assert set(groups)=={(c,i) for c in refs for i in range(5)}
    for (case,i),rows in groups.items():
        assert set(rows)==refs[case][1] and rows==groups[case,0]
    for i in range(5):
        assert groups["restricted_public",i]==groups["omitted_public",i]
    return {c:dict(collections.Counter(k[0] for k in refs[c][1])) for c in refs}
def run(cmd,data=None,profile=False):
    t=time.perf_counter_ns();p=subprocess.run(cmd,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=60);dt=time.perf_counter_ns()-t
    if profile:return p.stdout,dt,json.loads(p.stderr)
    assert not p.stderr,p.stderr
    return p.stdout,dt
def main():
    p=argparse.ArgumentParser();p.add_argument("binary",type=Path);p.add_argument("--verify-only",action="store_true");p.add_argument("--build-ns",type=int);a=p.parse_args()
    binary=str(a.binary.resolve());project=[sys.executable,str(ROOT/"project.py")]
    data,_=run(project);refs=reference();outputs={};profiles={}
    for mode in MODES:
        o,_,pr=run([binary,mode],data,True)
        counts=validate(o,refs);outputs[mode]=o;profiles[mode]=pr
    print(json.dumps(dict(counts=counts,profiles=profiles),sort_keys=True))
    assert profiles["native-separate"]["evals"]==18 and profiles["native-shared"]["evals"]==6
    if a.verify_only:return
    assert a.build_ns and a.build_ns>0
    raw=[]
    for i in range(21):
        d,pt=run(project);assert d==data
        order=MODES[i%3:]+MODES[:i%3];row=dict(trial=i+1,order=order,projection_ns=pt,modes={})
        for m in order:
            o,dt,pr=run([binary,m],d,True)
            # Exact byte replay of independently validated every-row witnesses.
            assert o==outputs[m]
            assert all(pr[k]==profiles[m][k] for k in ("rows","evals"))
            row["modes"][m]=dict(process_ns=dt,total_ns=dt+pt,**pr)
        raw.append(row)
    stats={}
    for m in MODES:
        stats[m]={}
        for k in raw[0]["modes"][m]:
            v=[r["modes"][m][k] for r in raw];stats[m][k]=dict(median=statistics.median(v),min=min(v),max=max(v))
    ratios={m:statistics.median(r["modes"]["native-shared"]["total_ns"]/r["modes"][m]["total_ns"] for r in raw) for m in ("native-separate","direct-shared")}
    for m,o in outputs.items():
        sample=b"\n".join(l for l in o.splitlines() if l.split(b"\t",2)[1]==b"0")+b"\n"
        (ROOT/(m+"-witnesses.tsv")).write_bytes(sample)
    x=dict(protocol_sha256=sha((ROOT/"PROTOCOL.md").read_bytes()),capture_sha256=sha((ROOT/"capture.json").read_bytes()),projection_sha256=sha(data),projection_bytes=len(data),binary_sha256=sha(Path(binary).read_bytes()),build_ns=a.build_ns,implementation_commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),architecture=platform.machine(),kernel=platform.release(),python=platform.python_version(),rustc=subprocess.check_output([str(Path.home()/".cargo/bin/rustc"),"--version"],text=True).strip(),outputs={m:dict(sha256=sha(o),rows=len(o.splitlines()),first_round_sha256=sha((ROOT/(m+"-witnesses.tsv")).read_bytes())) for m,o in outputs.items()},counts=counts,stats=stats,projection_median_ns=statistics.median(r["projection_ns"] for r in raw),ratios=ratios,internal_gate=ratios["native-separate"]<=.8,architectural_cost_signal=all(v<=.8 for v in ratios.values()),institutional_adoption_gate="NOT_EVALUATED",raw=raw)
    (ROOT/"results.json").write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in x.items() if k!="raw"},sort_keys=True,indent=2))
if __name__=="__main__":main()

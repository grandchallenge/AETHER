"""KR01 frozen comparison; verify answers and witnesses independently of Rust."""
import argparse, collections, hashlib, itertools, json, platform, statistics, subprocess, sys, time
from pathlib import Path
from project import ROOT, load, sha

ROOTS=["HC-R021-"+s for s in ("L006","L016","L017","L019","L023","L027","L030","L033")]
MODES=("cold","retained-direct","retained-aether")
def run(command,data=None):
    start=time.perf_counter_ns()
    p=subprocess.run(command,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=60)
    assert not p.stderr,p.stderr
    return p.stdout,time.perf_counter_ns()-start

def reference():
    # Independent fixed-point relation via set expansion, not Rust BFS.
    ref={}; first={}; counts=[]
    for n,h,digest,nodes,edges in load():
        for e in edges:first.setdefault(e,n)
        closure=set(edges)
        while True:
            larger=closure|{(a,d) for a,b in closure for c,d in edges if b==c}
            if larger==closure:break
            closure=larger
        assert not any(a==b for a,b in closure)
        for root in ROOTS:
            reach={b:nodes[b] for a,b in closure if a==root}
            ref[n,root]=(nodes.get(root),reach,edges,dict(first))
        counts.append(dict(pr=n,nodes=len(nodes),edges=len(edges),closure_pairs=len(closure),
                           roots_present=sum(r in nodes for r in ROOTS),
                           reachable_rows=sum(len(ref[n,r][1]) for r in ROOTS)))
    return ref,counts

def validate(raw,ref):
    """Require each of 240 queries to match the reference and prove each answer."""
    rows=raw.decode().splitlines()
    groups={}; current=None; items=[]; ended=set()
    for line in rows:
        n,round_,root,*fields=line.split("\t")
        key=(n,int(round_),root)
        assert key[:1] and (n,root) in ref and 0<=key[1]<5
        if current is None:current=key
        assert current==key and key not in ended
        if fields==["end"]:
            groups[key]=items; ended.add(key);current=None;items=[]
        else:items.append(fields)
    assert current is None and len(groups)==240
    expected={(n,r,root) for n,root in ref for r in range(5)}
    assert set(groups)==expected
    totals=collections.Counter()
    max_path=0
    for (n,round_,root),items in groups.items():
        status,reach,edges,first=ref[n,root]
        if status is None:
            assert items==[["unknown"]]
            totals["unknown_queries"]+=1
            continue
        assert items and items[0]==["root",status]
        totals["known_queries"]+=1
        actual={}
        for target,target_status,witness in items[1:]:
            assert target not in actual
            actual[target]=target_status
            assert witness
            prev=root; path=[]
            for step in witness.split(","):
                edge,src=step.rsplit("@",1)
                a,b=edge.split(">")
                assert a==prev and (a,b) in edges and first[a,b]==src
                path.append((a,b));prev=b
            assert prev==target
            max_path=max(max_path,len(path))
            totals["witness_edges"]+=len(path)
        assert actual==reach,(n,root,actual,reach)
        totals["downstream_rows"]+=len(actual)
    totals["queries"]=len(groups)
    totals["max_witness_length"]=max_path
    return dict(totals)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("binary",type=Path)
    p.add_argument("--verify-only",action="store_true")
    p.add_argument("--build-ns",type=int)
    a=p.parse_args()
    binary=a.binary.resolve()
    project=[sys.executable,str(ROOT/"project.py")]
    data,_=run(project)
    ref,cuts=reference()
    outputs={}; summaries={}
    for mode in MODES:
        raw,_=run([str(binary),mode],data)
        summaries[mode]=validate(raw,ref);outputs[mode]=raw
    print(json.dumps(dict(cuts=cuts,answers=summaries),sort_keys=True))
    if a.verify_only:return
    assert a.build_ns is not None and a.build_ns>0
    samples=[]
    for i in range(21):
        d,pt=run(project)
        assert d==data
        order=MODES[i%3:]+MODES[:i%3]
        row=dict(trial=i+1,order=order,projection_ns=pt)
        for mode in order:
            result,dt=run([str(binary),mode],d)
            assert result==outputs[mode],"nondeterministic output"
            validate(result,ref)
            row[mode+"_ns"]=dt
            row[mode+"_total_ns"]=dt+pt
        samples.append(row)
    stats={}
    for key in ["projection_ns"]+[m+s for m in MODES for s in ("_ns","_total_ns")]:
        v=[r[key] for r in samples]
        stats[key]=dict(median=statistics.median(v),min=min(v),max=max(v))
    ratios={m:statistics.median(r["retained-aether_total_ns"]/r[m+"_total_ns"] for r in samples) for m in MODES[:2]}
    direct_ratio=statistics.median(r["retained-direct_total_ns"]/r["cold_total_ns"] for r in samples)
    for mode,raw in outputs.items():
        # Save one representative per cut/root; all 5 identical repetitions
        # remain verified via the full output digest and exact replay.
        sample=b"\n".join(l for l in raw.splitlines() if l.split(b"\t",2)[1]==b"0")+b"\n"
        (ROOT/(mode+"-witnesses.tsv")).write_bytes(sample)
    result=dict(protocol_sha256=sha((ROOT/"PROTOCOL.md").read_bytes()),
        acquisition_sha256=sha((ROOT/"acquisition.json").read_bytes()),binary_sha256=sha(binary.read_bytes()),
        implementation_commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
        projection_sha256=sha(data),projection_bytes=len(data),build_ns=a.build_ns,
        python=platform.python_version(),architecture=platform.machine(),kernel=platform.release(),
        rustc=subprocess.check_output([str(Path.home()/".cargo/bin/rustc"),"--version"],text=True).strip(),
        outputs={m:dict(sha256=sha(v),bytes=len(v),rows=len(v.splitlines()),counts=summaries[m]) for m,v in outputs.items()},
        cuts=cuts,stats=stats,raw=samples,median_paired_aether_ratios=ratios,
        median_paired_direct_retention_ratio=direct_ratio,local_cost_signal=all(r<=.8 for r in ratios.values()),
        institutional_adoption_gate="NOT_EVALUATED")
    (ROOT/"results.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="raw"},indent=2,sort_keys=True))
if __name__=="__main__":main()

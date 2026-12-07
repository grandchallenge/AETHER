"""KR02 matched profile and independent exact active-witness validation."""
import argparse,collections,json,platform,statistics,subprocess,sys,time
from pathlib import Path
from project import ROOT,cases,sha
ROOTS=["HC-R021-"+r for r in ("L006","L016","L017","L019","L023","L027","L030","L033")]
FAMILIES=("all","open","unknown")
MODES=("full-native","demand-reuse","direct-reuse")
def run(command,data=None,profile=False):
    t=time.perf_counter_ns()
    p=subprocess.run(command,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=60)
    elapsed=time.perf_counter_ns()-t
    if profile:return p.stdout,elapsed,json.loads(p.stderr)
    assert not p.stderr,p.stderr
    return p.stdout,elapsed
def reference():
    ref={}; active={}; prev=set(); closures={}
    for cut,uri,digest,nodes,edges in cases():
        for e in prev-edges:del active[e]
        for e in edges-prev:active[e]=cut
        prev=edges
        closure=set(edges)
        while True:
            extended=closure|{(a,d) for a,b in closure for c,d in edges if b==c}
            if extended==closure:break
            closure=extended
        assert not any(a==b for a,b in closure)
        closures[cut]=closure
        for root in ROOTS:
            assert root in nodes or not any(a==root for a,b in closure)
            for family in FAMILIES:
                targets={b:nodes[b] for a,b in closure if a==root and (family=="all" or nodes[b]==family)}
                ref[cut,root,family]=(nodes.get(root),targets,dict(active))
    a,b="HC-R021-L030","HC-R021-L033"
    assert (a,b) in closures["C1"] and (a,b) not in closures["C2"] and (a,b) in closures["C3"]
    assert ref["C4",a,"unknown"][1]==ref["C5",a,"unknown"][1]=={"HC-R021-L034":"unknown"}
    return ref
def validate(data,ref):
    groups={};current=None;items=[]
    for line in data.decode().splitlines():
        cut,round_,root,family,*row=line.split("\t")
        key=cut,int(round_),root,family
        assert 0<=key[1]<5 and (cut,root,family) in ref
        if current is None:current=key
        assert current==key and key not in groups
        if row==["end"]:
            groups[key]=items;items=[];current=None
        else:items.append(row)
    assert current is None and set(groups)=={(cut,r,root,f) for cut,root,f in ref for r in range(5)}
    counts=collections.Counter();max_path=0
    for (cut,r,root,f),items in groups.items():
        status,expected,active=ref[cut,root,f]
        counts["queries"]+=1
        if status is None:
            assert items==[["unknown"]]
            counts["absent_root_queries"]+=1
            continue
        counts["known_root_queries"]+=1
        assert items and items[0]==["root",status]
        actual={}
        for target,s,witness in items[1:]:
            assert target not in actual and witness
            actual[target]=s
            prev=root;length=0
            for step in witness.split(","):
                edge,source=step.rsplit("@",1)
                a,b=edge.split(">")
                assert a==prev and active[a,b]==source,(cut,root,target,step)
                prev=b;length+=1
            assert prev==target
            max_path=max(max_path,length)
            counts["witness_edges"]+=length
            counts["answer_rows"]+=1
            counts[f+"_rows"]+=1
        assert actual==expected,(cut,root,f)
    counts["max_witness_length"]=max_path
    return dict(counts)
def main():
    p=argparse.ArgumentParser();p.add_argument("binary",type=Path);p.add_argument("--verify-only",action="store_true");p.add_argument("--build-ns",type=int);a=p.parse_args()
    binary=str(a.binary.resolve()); project=[sys.executable,str(ROOT/"project.py")]
    data,_=run(project)
    ref=reference();outputs={};counts={};profiles={}
    for mode in MODES:
        out,_,pr=run([binary,mode],data,True)
        counts[mode]=validate(out,ref);outputs[mode]=out;profiles[mode]=pr
        assert pr["adds"]==88 and pr["removes"]==2 and pr["dirty"]+pr["reused"]==73
    assert profiles["demand-reuse"]["dirty"]==profiles["direct-reuse"]["dirty"]
    assert profiles["demand-reuse"]["reused"]==profiles["direct-reuse"]["reused"]>0
    assert profiles["demand-reuse"]["evaluations"]==9 and profiles["full-native"]["evaluations"]==11
    print(json.dumps(dict(counts=counts,profiles=profiles),sort_keys=True))
    if a.verify_only:return
    assert a.build_ns and a.build_ns>0
    raw=[]
    for i in range(21):
        d,pt=run(project);assert d==data
        order=MODES[i%3:]+MODES[:i%3]
        row=dict(trial=i+1,order=order,projection_ns=pt,modes={})
        for m in order:
            out,dt,pr=run([binary,m],d,True)
            assert out==outputs[m]
            assert validate(out,ref)==counts[m]
            assert all(pr[k]==profiles[m][k] for k in ("dirty","reused","adds","removes","rows","evaluations"))
            row["modes"][m]=dict(process_ns=dt,total_ns=dt+pt,**pr)
        raw.append(row)
    stats={}
    for m in MODES:
        stats[m]={}
        for k in raw[0]["modes"][m]:
            v=[r["modes"][m][k] for r in raw]
            stats[m][k]=dict(median=statistics.median(v),min=min(v),max=max(v))
    ratios={m:statistics.median(r["modes"]["demand-reuse"]["total_ns"]/r["modes"][m]["total_ns"] for r in raw) for m in ("full-native","direct-reuse")}
    for m,out in outputs.items():
        sample=b"\n".join(l for l in out.splitlines() if l.split(b"\t",2)[1]==b"0")+b"\n"
        (ROOT/(m+"-witnesses.tsv")).write_bytes(sample)
    x=dict(protocol_sha256=sha((ROOT/"PROTOCOL.md").read_bytes()),projection_sha256=sha(data),projection_bytes=len(data),binary_sha256=sha(Path(binary).read_bytes()),build_ns=a.build_ns,implementation_commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),architecture=platform.machine(),kernel=platform.release(),python=platform.python_version(),rustc=subprocess.check_output([str(Path.home()/".cargo/bin/rustc"),"--version"],text=True).strip(),source_acquisition_sha256=sha((ROOT.parent/"knowledge-reuse"/"acquisition.json").read_bytes()),source_requests_this_cohort=0,outputs={m:dict(sha256=sha(o),rows=len(o.splitlines()),counts=counts[m]) for m,o in outputs.items()},stats=stats,projection_ns=dict(median=statistics.median(r["projection_ns"] for r in raw),min=min(r["projection_ns"] for r in raw),max=max(r["projection_ns"] for r in raw)),ratios=ratios,internal_gate=ratios["full-native"]<=.8,architectural_cost_signal=all(v<=.8 for v in ratios.values()),institutional_adoption_gate="NOT_EVALUATED",raw=raw)
    (ROOT/"results.json").write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in x.items() if k!="raw"},sort_keys=True,indent=2))
if __name__=="__main__":main()

"""Frozen data, adversarial cases, process-contained executable acceptance."""
import json,os,pathlib,resource,signal,subprocess,tempfile,hashlib,time
import reference as ref
HERE=pathlib.Path(__file__).resolve().parent
RUN=pathlib.Path.home()/".local/share/gcl/aether-wp03/coverage-comparison-20261222"
def j(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
def write(path,x):path.write_text(j(x)+"\n")
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def prepare():
    RUN.mkdir(mode=0o700,exist_ok=False)
    oracle=RUN/"heldout";oracle.mkdir(mode=0o700)
    data=ref.data()
    files={}
    for name,d in ref.fixtures(data):
        p=oracle/(name+".json");write(p,{"data":d,"expected":ref.evaluate(d)});files[name]=sha(p)
    write(oracle/"freeze.json",files)
    print("Frozen actual corpus and three held-out replay cases:",len(data["registry"]),len(data["rows"]),len(data["comments"]))
def cases():
    m=ref.load_json(RUN/"heldout/freeze.json")
    for name,h in m.items():
        p=RUN/"heldout"/(name+".json")
        if sha(p)!=h:raise RuntimeError("case changed")
        x=ref.load_json(p)
        yield name,x["data"],x["expected"]
def limits():
    for k,v in [(resource.RLIMIT_CPU,12),(resource.RLIMIT_AS,1024*1024**2),(resource.RLIMIT_FSIZE,32*1024**2),(resource.RLIMIT_CORE,0),(resource.RLIMIT_NPROC,256)]:resource.setrlimit(k,(v,v))
def execute(form,paths,tmp):
    inp=tmp/"input.json";write(inp,form)
    out=tmp/"out";err=tmp/"err"
    args=["bwrap","--die-with-parent","--unshare-net","--unshare-pid","--unshare-ipc","--unshare-uts","--clearenv","--cap-drop","ALL","--ro-bind","/usr","/usr","--ro-bind","/lib","/lib","--ro-bind","/lib64","/lib64","--proc","/proc","--dev","/dev","--tmpfs","/tmp","--ro-bind",str(HERE/"sandbox_driver.py"),"/tmp/driver.py","--ro-bind",str(inp),"/tmp/input.json","--setenv","HOME","/tmp","--setenv","PATH","/usr/bin","--chdir","/tmp"]
    for name,p in paths.items():args+=["--ro-bind",str(p.resolve()),"/tmp/"+name+".py"]
    args+=["/usr/bin/python3","-I","-B","/tmp/driver.py"]
    with out.open("wb") as o,err.open("wb") as e:
        p=subprocess.Popen(args,stdout=o,stderr=e,preexec_fn=limits,start_new_session=True)
        try:rc=p.wait(timeout=18)
        except subprocess.TimeoutExpired:
            try:os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            p.wait();return None,"sandbox timeout"
    if rc:
        # Return only exception class/line, not candidate stdout or hidden inputs.
        last=err.read_text(errors="replace").splitlines()[-1:] 
        kind=(last[0].split(":",1)[0][:100] if last else "")
        return None,"sandbox exit "+str(rc)+" "+kind
    try:return json.loads(out.read_text()),""
    except (ValueError,UnicodeError):return None,"invalid JSON output"
def compare(got,want):
    if j(got)==j(want):return 0
    if isinstance(got,dict) and isinstance(want,dict):return sum(j(got.get(k))!=j(want.get(k)) or (k in got)!=(k in want) for k in got.keys()|want.keys())
    return 1
def verify(code,modules):
    result={m:[] for m in modules}
    t=time.monotonic()
    with tempfile.TemporaryDirectory(prefix="cov-accept-",dir=RUN) as td:
        tmp=pathlib.Path(td)
        for name,d,expected in cases():
            for m in modules:
                form={"data":d,"mode":"module","module":m,"upstream":{k:expected[k] for k in ref.DEPS[m]}}
                got,err=execute(form,{"code":code},tmp)
                diff=compare(got,expected[m]) if not err else None
                result[m].append({"case":name,"pass":not err and diff==0,"mismatched_keys":diff,"error":err})
    return {"modules":result,"verify_seconds":time.monotonic()-t}
def integration(paths):
    receipts=[]
    with tempfile.TemporaryDirectory(prefix="cov-integrate-",dir=RUN) as td:
        tmp=pathlib.Path(td)
        for name,d,e in cases():
            got,err=execute({"data":d,"mode":"package"},paths,tmp)
            diff=compare(got,e) if not err else None
            receipts.append({"case":name,"pass":not err and diff==0,"mismatched_modules":diff,"error":err})
    return receipts
if __name__=="__main__":prepare()

"""Qualified narrow core-Lean proof-body verifier; not arbitrary Lean execution."""
import hashlib
import os
import pathlib
import re
import resource
import signal
import subprocess
import tempfile
import time
from solo_role import HEADER as ORIGINAL_HEADER, TOOLCHAIN, safe_proof

HEADER = ORIGINAL_HEADER.removeprefix("import Lean\n")
TAIL = "\n#check erdos4_tail_transfer\n#print axioms erdos4_tail_transfer\n"
# Reject unknown qualified identifiers and all other existing proof guard hazards.
# For this fixed theorem, only a small proof vocabulary is admitted.
QUALIFIED = frozenset({"Nat.le_max_left","Nat.le_max_right","Nat.le_trans"})
WORDS = frozenset({"by","intro","intros","obtain","refine","exact","apply","have",
                  "show","from","let","fun","assumption","constructor","cases",
                  "max","scale","gap","q","T","htrans","hmono","hq","hsource",
                  "Nat","le_max_left","le_max_right","le_trans","n","N","hn",
                  "hngap","h","hN","hT","hgap","w","a","b","c","x","y","z","h1","h2","h3","_"})

def check_body(body):
    # Allow the ordinary Lean tactic goal marker; the kernel must solve it.
    safe_proof(body.replace("?_","_"))
    if "?" in body.replace("?_",""):
        raise ValueError("unexpected metavariable")
    ids = re.findall(r"[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*",body)
    if any(w not in WORDS and w not in QUALIFIED for w in ids):
        raise ValueError("identifier not in fixed theorem vocabulary")
    return body

def limits():
    for kind,value in ((resource.RLIMIT_CPU,10),
                       (resource.RLIMIT_AS,16*1024**3),
                       (resource.RLIMIT_FSIZE,1024**2),
                       (resource.RLIMIT_CORE,0)):
        resource.setrlimit(kind,(value,value))

def sandbox_args(source):
    return ["bwrap","--die-with-parent","--unshare-net","--unshare-pid",
            "--unshare-ipc","--unshare-uts","--clearenv","--cap-drop","ALL",
            "--ro-bind","/usr","/usr","--ro-bind","/lib","/lib",
            "--ro-bind","/lib64","/lib64","--ro-bind",str(TOOLCHAIN),"/lean",
            "--proc","/proc","--dev","/dev","--tmpfs","/tmp",
            "--ro-bind",str(source),"/tmp/Test.lean","--setenv","HOME","/tmp",
            "--setenv","PATH","/lean/bin:/usr/bin","--chdir","/tmp",
            "/lean/bin/lean","-j","1","-M","1024","-s","8192","/tmp/Test.lean"]

def _trusted_compile(source, log):
    start=time.monotonic()
    timeout=False
    with log.open("wb") as f:
        p=subprocess.Popen(sandbox_args(source),stdout=f,stderr=subprocess.STDOUT,
                           preexec_fn=limits,start_new_session=True)
        try:
            code=p.wait(timeout=20)
        except subprocess.TimeoutExpired:
            timeout=True
            try: os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError: pass
            p.wait()
            code=None
    raw=log.read_bytes()
    return {"exit":code,"timeout":timeout,"seconds":time.monotonic()-start,
            "stdout_sha256":hashlib.sha256(raw).hexdigest(),
            "stdout":raw.decode(errors="replace")}

def verify(body):
    body=check_body(body)
    with tempfile.TemporaryDirectory(prefix="aether-bounded-lean-") as directory:
        p=pathlib.Path(directory)
        results={}
        for key,header in (("positive",HEADER),("negative",HEADER.replace("n ≤ q n","q n ≤ n"))):
            source=p/(key+".lean")
            source.write_text(header+body+TAIL)
            results[key]=_trusted_compile(source,p/(key+".log"))
        pos,neg=results["positive"],results["negative"]
        results["pass"]=(pos["exit"]==0 and not pos["timeout"]
                         and "'erdos4_tail_transfer' depends on axioms: [propext]" in pos["stdout"]
                         and "sorryAx" not in pos["stdout"]
                         and neg["exit"]==1 and not neg["timeout"]
                         and "Application type mismatch" in neg["stdout"]
                         and "q n ≤ n" in neg["stdout"])
        return results

"""Two-request, source-bound solo-role probe. No arbitrary agent tool execution."""
import hashlib,json,os,pathlib,re,resource,subprocess,time,uuid
from responses_canary import Ledger,read_key,transport,bounded_request,failure_receipt,MODEL,TOTAL_CAP

SOURCE_HASH="5b58f12d30af44184a6ab39ed366d8da3cac27848ba5aec3fccd771b1c8181ae"
HEADER="""import Lean
set_option warningAsError true
set_option maxHeartbeats 100000
theorem erdos4_tail_transfer {α : Type} [LE α] [LT α]
    (scale gap : Nat → α) (q : Nat → Nat) (T : Nat)
    (htrans : ∀ {a b c : α}, a ≤ b → b < c → a < c)
    (hmono : ∀ a b : Nat, T ≤ a → a ≤ b → scale a ≤ scale b)
    (hq : ∀ n : Nat, n ≤ q n)
    (hsource : ∀ N : Nat, ∃ n : Nat, N ≤ n ∧ scale (q n) < gap n) :
    ∀ N : Nat, ∃ n : Nat, N ≤ n ∧ scale n < gap n :=
"""
TOOL={"type":"function","name":"read_locked_source","description":"Read exact pinned public Erdős #4 source reconciliation evidence; no path argument.",
      "parameters":{"type":"object","properties":{},"additionalProperties":False},"strict":True}
TOOLCHAIN=pathlib.Path("/home/jim/.elan/toolchains/leanprover--lean4---v4.33.0")

def sha(b):return hashlib.sha256(b).hexdigest()
def text(r):
    return "".join(c["text"] for x in r["output"] if x.get("type")=="message" for c in x.get("content",[]) if c.get("type")=="output_text")
def safe_proof(s):
    # Fixed proof tactic vocabulary plus ordinary local names, no command syntax.
    if not s.startswith("by\n") or len(s.encode())>4096:
        raise ValueError("proof body shape")
    if not re.fullmatch(r"[A-Za-z0-9_ .\t\n(),⟨⟩:=≤<≥>∧∀∃→λ·'α-]+",s) or "--" in s:
        raise ValueError("unexpected proof characters")
    forbidden={"sorry","admit","axiom","theorem","def","example","unsafe","run_tac","run_cmd","set_option","import","open","namespace","end","macro","elab","syntax","initialize","IO","System","Lean","native_decide","eval","trace","dbg_trace","panic"}
    if forbidden.intersection(re.findall(r"[A-Za-z_][A-Za-z_0-9]*",s)):
        raise ValueError("forbidden proof identifier")
    for ln in s.splitlines()[1:]:
        if ln.strip() and not ln.startswith("  "):
            raise ValueError("proof indentation")
    return s

def limits():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10))
    resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
    resource.setrlimit(resource.RLIMIT_FSIZE,(1024*1024,1024*1024))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))

def compile_proof(p):
    args=["bwrap","--die-with-parent","--unshare-net","--unshare-pid","--clearenv",
          "--cap-drop","ALL","--ro-bind","/usr","/usr","--ro-bind","/lib","/lib",
          "--ro-bind","/lib64","/lib64","--ro-bind",str(TOOLCHAIN),"/lean",
          "--proc","/proc","--dev","/dev","--tmpfs","/tmp",
          "--ro-bind",str(p),"/tmp/Result.lean","--setenv","HOME","/tmp",
          "--setenv","PATH","/lean/bin:/usr/bin","--chdir","/tmp",
          "/lean/bin/lean","/tmp/Result.lean"]
    # Bound captured output using a file-size limit; no host filesystem in sandbox.
    log=p.with_suffix(".log")
    start=time.monotonic()
    with log.open("wb") as out:
        r=subprocess.run(args,stdout=out,stderr=subprocess.STDOUT,timeout=20,preexec_fn=limits,check=False)
    b=log.read_bytes()
    return {"exit":r.returncode,"seconds":time.monotonic()-start,
            "stdout_sha256":sha(b),"stdout":b.decode(errors="replace")}

def main():
    p=pathlib.Path("/home/jim/gcl-wp03-solo-20261216-pointer").read_text().strip()
    p=pathlib.Path(p); assert p.name.startswith("aether-wp03-solo.")
    source=p/"source.md"
    assert source.is_file() and not source.is_symlink() and source.stat().st_size==4271
    assert sha(source.read_bytes())==SOURCE_HASH
    l=Ledger("/tmp/aether-wp03-canary-0vdt6dg5/budget.sqlite",TOTAL_CAP,TOTAL_CAP)
    s=l.snapshot()
    assert s["charged"]==4427 and len(s["rows"])==4 and not s["halted"]
    # Intent file created exclusively. No rerun of this experiment under same packet.
    with (p/"intent.json").open("x") as f:json.dump({"source":SOURCE_HASH,"before":s,"header":HEADER,"model":MODEL},f)
    post=transport(read_key())
    result={"source_sha256":SOURCE_HASH,"receipts":[]}
    start=time.monotonic()
    def ask(common,name):
        (p/(name+"-prompt.json")).write_text(json.dumps(common,ensure_ascii=False,indent=2))
        r,receipt=bounded_request(l,post,common,"canary",uuid.uuid4().hex)
        result["receipts"].append(receipt)
        (p/(name+"-receipt.json")).write_text(json.dumps(receipt,indent=2))
        # Persist only output items, not authorization or headers.
        (p/(name+"-output.json")).write_text(json.dumps(r["output"],ensure_ascii=False,indent=2))
        return r
    try:
        r=ask({"model":MODEL,"input":"You are a solo mathematical verification agent. Read the locked Erdős #4 source before developing its conditional normalization proof. Call read_locked_source once with empty arguments, do not guess.","tools":[TOOL]},"01")
        calls=[x for x in r["output"] if x.get("type")=="function_call"]
        if len(calls)!=1 or calls[0].get("name")!="read_locked_source" or json.loads(calls[0]["arguments"])!={}:
            raise ValueError("unexpected tool request")
        data=source.read_bytes()
        assert len(data)==4271 and sha(data)==SOURCE_HASH
        result["tool"]={"name":"read_locked_source","bytes":len(data),"sha256":sha(data)}
        prompt="You are the same solo-role worker. The read-only tool returned the exact protected review below. Produce only a Lean 4 proof body starting with by, no Markdown, no additional declarations or comments. Complete the exact fixed theorem header below. The abstract scale includes C, so this checks only the finite-tail order step, not the analytic theorem or prime enumeration. Core Lean only. Nat.le_max_left, Nat.le_max_right and Nat.le_trans available. No sorry, admit, extra axioms, unsafe, metaprogramming or IO. Indent every nonempty line after by with at least two spaces.\n\nSOURCE:\n"+data.decode()+"\n\nFIXED HEADER:\n"+HEADER
        r=ask({"model":MODEL,"input":prompt},"02")
        proof=safe_proof(text(r).strip())
        result["proof"]=proof
        good=p/"Result.lean"; bad=p/"WrongDirection.lean"
        tail="\n#check erdos4_tail_transfer\n#print axioms erdos4_tail_transfer\n"
        good.write_text(HEADER+proof+tail)
        bad.write_text(HEADER.replace("n ≤ q n","q n ≤ n")+proof+tail)
        result["positive"]=compile_proof(good)
        if result["positive"]["exit"]!=0 or "sorryAx" in result["positive"]["stdout"]:
            raise RuntimeError("positive proof rejected")
        result["negative"]=compile_proof(bad)
        if result["negative"]["exit"]==0:
            raise RuntimeError("wrong-direction control accepted")
        result["qualification"]="SOLO_ROLE_KERNEL_CHECK_PASS"
    except Exception as e:
        result["qualification"]="SOLO_ROLE_INCOMPLETE"
        result["failure"]=failure_receipt(e,l)
    result["ledger"]=l.snapshot()
    result["elapsed_seconds"]=time.monotonic()-start
    (p/"result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if result["qualification"]!="SOLO_ROLE_KERNEL_CHECK_PASS":raise SystemExit(1)
if __name__=="__main__":main()

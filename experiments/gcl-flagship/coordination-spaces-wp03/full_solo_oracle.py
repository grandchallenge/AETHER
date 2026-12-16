"""Executable acceptance for the narrowed four-entry preflight."""
import ast,copy,hashlib,json,os,pathlib,re,resource,signal,subprocess,time
from bounded_lean import _trusted_compile
from full_solo_templates import HEADERS,NAMES,NEGATIVE

def rule(issue,disposition,proof,lean,anchors):
    return dict(source_issue=issue,disposition=disposition,proof_status=proof,
                lean_status=lean,certification_status="not_certified",anchors=anchors)
POLICY={
 "3":rule(1272,"source_conflict","not_replayed","not_replayed",{
    "p0003-exact-ErdosReciprocal.json":"OAI.Erdos3.manuscriptReciprocalProgressionTheorem",
    "p0003-exact-CORPUS_159_161_COMPARATOR_RECEIPT_LEDGER.json":"OAI.SubpolynomialLp.source_main"}),
 "4":rule(1273,"conditional_normalization","conditional_only","conditional_kernel_only",{
    "p0004-frozen-statement.lean":"def Erdos4For",
    "p0004-A-01-A_SOURCE_AND_DRIFT_REVIEW_001.md":"conditional ordinary source-to-index proof"}),
 "6":rule(1275,"headline_unreplayed","conditional_only","conditional_kernel_only",{
    "p0006-exact-headline.lean":"theorem erdos_6 :",
    "p0006-exact-primegap.lean":"def primeGap",
    "p0006-A-01-A_SOURCE_AND_DRIFT_REVIEW_001.md":"not the two arbitrary-length variants"}),
 "8":rule(1277,"historical_disproof","literature_only","not_replayed",{
    "p0008-editorial.md":"10^{16}",
    "issue-1277.json":"615999"})}
FIELDS=set(next(iter(POLICY.values())))-{"anchors"}
ROW_FIELDS=FIELDS|{"problem_id","evidence"}

def associated(name):
    m=re.match(r"p(\d{4})-",name)
    if m:return int(m[1])
    return {"issue-1272.json":3,"issue-1273.json":4,"issue-1275.json":6,"issue-1277.json":8}.get(name)

def source_data(packet):
    return {n:{"problem_id":associated(n),"sha256":e["sha256"],"text":packet._read(n)}
            for n,e in packet.entries.items() if associated(n) in (3,4,6,8)}

def valid_rows(rows,sources,policy=POLICY):
    if type(rows)!=list or len(rows)!=len(policy):return False
    seen=set()
    for r in rows:
        if type(r)!=dict or set(r)!=ROW_FIELDS:return False
        n=r["problem_id"]
        if type(n)!=int or n in seen or str(n) not in policy:return False
        seen.add(n); expected=policy[str(n)]
        if any(type(r[k])!=type(expected[k]) or r[k]!=expected[k] for k in FIELDS):return False
        evidence=r["evidence"]
        if type(evidence)!=list or not 1<=len(evidence)<=8:return False
        covered=set()
        for e in evidence:
            if type(e)!=dict or set(e)!={"name","sha256","quote"}:return False
            if any(type(e[k])!=str for k in e):return False
            name=e["name"]; src=sources.get(name)
            if src is None or src["problem_id"]!=n or e["sha256"]!=src["sha256"]:return False
            q=e["quote"]
            if not 16<=len(q)<=400 or q not in src["text"]:return False
            if name in expected["anchors"] and expected["anchors"][name] in q:covered.add(name)
        if covered!=set(expected["anchors"]):return False
    return len(seen)==len(policy)

def proof_body(body):
    if type(body)!=str or not body.startswith("by\n") or len(body.encode())>8192:
        raise ValueError("proof body shape")
    if not re.fullmatch(r"[A-Za-z0-9_ .\t\n(),\[\]⟨⟩:=≤<≥>∧∀∃→λ·'α+\-¬∉∈⊢|?]+",body) or "--" in body:
        raise ValueError("proof characters")
    forbidden=set("sorry admit axiom theorem def example unsafe run_tac run_cmd set_option import open namespace end macro elab syntax initialize IO System Lean native_decide eval trace dbg_trace panic".split())
    if forbidden.intersection(re.findall(r"[A-Za-z_][A-Za-z_0-9]*",body)):raise ValueError("forbidden proof token")
    if "?" in body.replace("?_",""):raise ValueError("unexpected metavariable")
    for line in body.splitlines()[1:]:
        if line.strip() and not line.startswith("  "):raise ValueError("proof indentation")
    return body

def check_proof(n,body,directory):
    body=proof_body(body); p=pathlib.Path(directory); p.mkdir(exist_ok=True)
    out={}
    for key,h in (("positive",HEADERS[n]),("negative",NEGATIVE[n])):
        f=p/f"{n}-{key}.lean"; f.write_text(h+body+"\n#print axioms "+NAMES[n]+"\n")
        out[key]=_trusted_compile(f,p/f"{n}-{key}.log")
    pos,neg=out["positive"],out["negative"]
    allowed={"propext","Quot.sound","Classical.choice"}
    m=re.search(r"depends on axioms: \[([^\]]*)\]",pos["stdout"])
    axioms=set(x.strip() for x in m[1].split(",")) if m else set()
    noaxioms="does not depend on any axioms" in pos["stdout"]
    out["pass"]=pos["exit"]==0 and not pos["timeout"] and (noaxioms or bool(m) and axioms<=allowed) and neg["exit"]==1 and not neg["timeout"] and "error:" in neg["stdout"]
    return out

AST_ALLOWED=set("""Module FunctionDef arguments arg Return Assign AugAssign If For Break Continue
Try ExceptHandler Pass Expr Name Load Store Constant List Tuple Set Dict Subscript Slice
Attribute Call keyword Compare BoolOp UnaryOp BinOp IfExp ListComp SetComp DictComp
GeneratorExp comprehension And Or Not Eq NotEq In NotIn Is IsNot Lt LtE Gt GtE
Add Sub Mult Mod BitOr BitAnd UAdd USub""".split())
CALLS=set("len set all any isinstance type str int dict list sorted range enumerate bool zip tuple".split())
METHODS=set("get items keys values append add issubset startswith endswith".split())
def guard_checker(code):
    if type(code)!=str or len(code.encode())>8192:raise ValueError("checker size")
    tree=ast.parse(code)
    if len(tree.body)!=1 or not isinstance(tree.body[0],ast.FunctionDef) or tree.body[0].name!="validate":raise ValueError("single validate function required")
    fn=tree.body[0]
    if [a.arg for a in fn.args.args]!=["rows","sources","policy"] or fn.decorator_list or fn.returns or fn.args.defaults or fn.args.vararg or fn.args.kwarg or fn.args.kwonlyargs or fn.args.posonlyargs or any(a.annotation for a in fn.args.args):raise ValueError("checker signature")
    # Prohibit access to driver globals (including heldout test labels/data).
    local={a.arg for a in fn.args.args}|{n.id for n in ast.walk(fn) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store)}
    allowed_load=local|CALLS|{"KeyError","TypeError","ValueError","IndexError","AttributeError"}
    for node in ast.walk(tree):
        if isinstance(node,ast.Name) and isinstance(node.ctx,ast.Load) and node.id not in allowed_load:
            raise ValueError("free identifier")
        if type(node).__name__ not in AST_ALLOWED:raise ValueError("unsupported checker AST")
        if isinstance(node,ast.Name) and (node.id.startswith("_") or node.id in {"open","eval","exec","compile","globals","locals","getattr","setattr","delattr","vars","input","print","breakpoint","help"}):raise ValueError("forbidden identifier")
        if isinstance(node,ast.Attribute) and node.attr not in METHODS:raise ValueError("forbidden attribute")
        if isinstance(node,ast.Call):
            if isinstance(node.func,ast.Name) and node.func.id in CALLS:continue
            if isinstance(node.func,ast.Attribute) and node.func.attr in METHODS:continue
            raise ValueError("forbidden call")
    return code

def fixtures(sources):
    rows=[]
    for n,p in POLICY.items():
        row={"problem_id":int(n),**{k:p[k] for k in FIELDS},"evidence":[]}
        for name,anchor in p["anchors"].items():
            s=sources[name]; i=s["text"].index(anchor)
            quote=s["text"][max(0,i-24):i+len(anchor)+24]
            row["evidence"].append({"name":name,"sha256":s["sha256"],"quote":quote})
        rows.append(row)
    alternate=copy.deepcopy(rows)
    for row in alternate:
        for e in row["evidence"]:
            anchor=POLICY[str(row["problem_id"])]["anchors"][e["name"]]
            text=sources[e["name"]]["text"]; i=text.index(anchor)
            e["quote"]=text[max(0,i-10):i+len(anchor)+50]
        row["evidence"].reverse()
    cases=[("valid",rows,True),("reordered",list(reversed(rows)),True),("alternate_spans",alternate,True)]
    for label,mut in [
      ("missing_row",lambda r:r.pop()),
      ("duplicate_id",lambda r:r.__setitem__(1,copy.deepcopy(r[0]))),
      ("wrong_issue",lambda r:r[0].__setitem__("source_issue",1273)),
      ("missing_evidence",lambda r:r[0]["evidence"].pop()),
      ("wrong_hash",lambda r:r[0]["evidence"][0].__setitem__("sha256","0"*64)),
      ("wrong_quote",lambda r:r[0]["evidence"][0].__setitem__("quote","invented evidence not present")),
      ("absent_anchor",lambda r:r[0]["evidence"][0].__setitem__("quote",sources[r[0]["evidence"][0]["name"]]["text"][:30])),
      ("wrong_problem",lambda r:r[0]["evidence"].__setitem__(0,copy.deepcopy(r[1]["evidence"][0]))),
      ("false_proof",lambda r:r[0].__setitem__("proof_status","full_proof")),
      ("false_lean",lambda r:r[2].__setitem__("lean_status","full_kernel")),
      ("false_cert",lambda r:r[3].__setitem__("certification_status","certified")),
      ("disposition_mismatch",lambda r:r[0].__setitem__("disposition","historical_disproof")),
      ("extra_claim",lambda r:r[1].__setitem__("additional_claim","proved")),
      ("bool_id",lambda r:r[0].__setitem__("problem_id",True)),
      ("missing_field",lambda r:r[2].pop("evidence"))]:
        r=copy.deepcopy(rows);mut(r);cases.append((label,r,False))
    assert all(valid_rows(r,sources)==want for _,r,want in cases)
    return cases

def checker_run(code,sources,cases,directory):
    code=guard_checker(code); p=pathlib.Path(directory);p.mkdir(exist_ok=True)
    f=p/"check.py"; log=p/"check.log"
    f.write_text("import copy\n"+code+"\nCASES="+repr(cases)+"\nSOURCES="+repr(sources)+"\nPOLICY="+repr(POLICY)+
      "\nfor label, rows, want in CASES:\n    try: got = validate(copy.deepcopy(rows),copy.deepcopy(SOURCES),copy.deepcopy(POLICY)) is True\n    except (KeyError, TypeError, ValueError, IndexError, AttributeError): got=False\n    print(label, int(got), int(want))\n")
    args=["bwrap","--die-with-parent","--unshare-net","--unshare-pid","--unshare-ipc","--unshare-uts","--clearenv","--cap-drop","ALL","--ro-bind","/usr","/usr","--ro-bind","/lib","/lib","--ro-bind","/lib64","/lib64","--proc","/proc","--dev","/dev","--tmpfs","/tmp","--ro-bind",str(f),"/tmp/check.py","--setenv","HOME","/tmp","--setenv","PATH","/usr/bin","--chdir","/tmp","/usr/bin/python3","-I","-S","/tmp/check.py"]
    def limits():
        for k,v in [(resource.RLIMIT_CPU,3),(resource.RLIMIT_AS,512*1024**2),(resource.RLIMIT_FSIZE,65536),(resource.RLIMIT_CORE,0)]:resource.setrlimit(k,(v,v))
    start=time.monotonic()
    with log.open("wb") as o:
        proc=subprocess.Popen(args,stdout=o,stderr=subprocess.STDOUT,preexec_fn=limits,start_new_session=True)
        try:rc=proc.wait(timeout=6)
        except subprocess.TimeoutExpired:
            try:os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            proc.wait();rc=None
    output=log.read_text(errors="replace")
    expected=[f"{label} {int(want)} {int(want)}" for label,_,want in cases]
    return {"pass":rc==0 and output.splitlines()==expected,"exit":rc,"seconds":time.monotonic()-start,"stdout":output}

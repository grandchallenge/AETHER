"""Trusted executable acceptance for the live evidence extension. Not agent input."""
import json,hashlib,re,pathlib,copy,subprocess
ROOT=pathlib.Path.home()/".local/share/gcl/aether-wp03/coverage-20261217"
FULL=ROOT.parent/"coverage-offline-c92a111"
REV="c92a111c574e62e4ba94ca075d24a58e21489165"
MODULES=("source","returns","refs","stages","report")
DEPS={"source":[],"returns":["source"],"refs":["source"],"stages":["source","returns","refs"],"report":["source","returns","refs","stages"]}
PHASES="ABCD"
GREEN={"VERIFIED_BOUNDED","PROTECTED_ADMITTED","REUSED_SCOPE_VERIFIED","NOT_APPLICABLE_REVIEWED"}
BASE="https://github.com/grandchallenge/MATH-PROGRAMME/issues/"
URL=re.compile(re.escape(BASE)+r"(\d+)#issuecomment-(\d+)")
COMMIT=re.compile(r"grandchallenge/MATH-PROGRAMME@([a-f0-9]{40})")
FIELDS=("source_lock_receipt","semantic_equivalence_receipt","formal_replay_receipt","axiom_report_receipt","adversarial_review_receipt","protected_admission_ref")
def load_json(p):return json.loads(p.read_text())
def data():
    reg=load_json(ROOT/"registry.json")["issues"]
    rows=sorted([r for f in (ROOT/"protected/governance/erdos_proof_verification/coverage/cohorts").glob("*.json") for r in load_json(f)["items"]],key=lambda r:r["problem_id"])
    issues=load_json(ROOT/"issues.json")
    comments=load_json(ROOT/"comments.json")
    extra=[{"issue":z["issue"],"comments":[{"databaseId":z["id"],"body":z["body"],"url":z["html_url"]}]} for z in load_json(ROOT/"stage-comments.json")]
    local=set();commits=set()
    for r in rows:
        for k in rowrefs(r).values():
            for x in k:
                m=COMMIT.fullmatch(x)
                if m:commits.add(m[1])
                elif not x.startswith("http") and not x.startswith("/") and ".." not in pathlib.PurePosixPath(x).parts:
                    if (FULL/x).is_file():local.add(x)
    known=[x for x in sorted(commits) if subprocess.run(["git","-C","/home/jim/MATH-PROGRAMME","merge-base","--is-ancestor",x,REV],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0]
    return {"registry":reg,"rows":rows,"issues":issues,"comments":comments+extra,"files":sorted(local),"commits":known}
def groups(xs,k):
    out={}
    for x in xs:out.setdefault(x[k],[]).append(x)
    return out
def source(d):
    ix=groups(d["issues"],"number");rx=groups(d["rows"],"problem_id"); cx=groups(d["comments"],"issue"); out={}
    for s in d["registry"]:
        n=s["problem_id"]; issue=s["issue_number"]; a=ix.get(issue,[]); b=rx.get(n,[]); flags=[]
        if len(a)!=1:flags.append("ISSUE_CARDINALITY")
        if len(b)!=1:flags.append("ROW_CARDINALITY")
        x=a[0] if len(a)==1 else {}; r=b[0] if len(b)==1 else {}
        if x and hashlib.sha256((x.get("body") or "").encode()).hexdigest()!=s["issue_body_sha256"]:flags.append("BODY_HASH")
        if r and (r.get("source_audit_issue")!=issue or r.get("source_issue_body_sha256")!=s["issue_body_sha256"]):flags.append("ROW_BINDING")
        if x and (len(cx.get(issue,[]))!=1 or sum(len(q["comments"]) for q in cx.get(issue,[]))!=x["comments"]):flags.append("COMMENT_CENSUS")
        live=x.get("state","unknown"); recorded=r.get("source_issue_live_state","unknown")
        if recorded in ("CLOSED","OPEN_RETURNED") and live!=("closed" if recorded=="CLOSED" else "open"):flags.append("STATE_DRIFT")
        out[str(n)]={"issue":issue,"live":live,"recorded":recorded,"flags":sorted(flags)}
    return out
def returns(d,src):
    cx=groups(d["comments"],"issue"); out={}
    for key,s in src.items():
        n=int(key); issue=s["issue"]; bound=[]; duplicates=[]; unbound=[]; reviews=[]; unrevs=[]; exceptions=[]; bodies=set(); reviewed=set()
        comments=[z for g in cx.get(issue,[]) for z in g["comments"]]
        for z in comments:
            text=z["body"] or ""; lines=text.strip().splitlines(); h=lines[0].strip() if lines else ""
            if h.startswith("GCL-RETURN-EXCEPTION/1"):exceptions.append(z["databaseId"])
            if h!="RESULT/1":continue
            fields={}
            for l in lines[1:]:
                if not l.strip() or l.startswith("##"):break
                if ":" in l:
                    k,v=l.split(":",1);fields.setdefault(k.strip(),[]).append(v.strip())
            valid=(fields.get("ASSIGNMENT_ID")==[f"ERDOS-CATALOGUE-{n:04}-S01"] and fields.get("PROBLEM_ID")==[str(n)] and len(fields.get("DISPOSITION",[]))==1 and bool(fields["DISPOSITION"][0]))
            if "ISSUE_NUMBER" in fields:valid=valid and fields["ISSUE_NUMBER"]==[str(issue)]
            if not valid:unbound.append(z["databaseId"]);continue
            bound.append(z["databaseId"])
            if text in bodies:duplicates.append(z["databaseId"])
            bodies.add(text)
        for z in comments:
            text=z["body"] or ""; lines=text.strip().splitlines(); h=lines[0].upper() if lines else ""
            if not any(t in h for t in ("REVIEW/1","ADJUDICATION/1","TERMINAL/1")):continue
            candidates={int(k) for i,k in URL.findall(text) if int(i)==issue}
            candidates.update(int(k) for k in re.findall(r"RESULT/1\s+#(\d+)",text))
            matches=candidates.intersection(bound)
            if matches:reviews.append(z["databaseId"]);reviewed.update(matches)
            else:unrevs.append(z["databaseId"])
        out[key]={"bound":sorted(bound),"duplicate":sorted(duplicates),"unbound":sorted(unbound),"reviewed":sorted(reviewed),"review_comments":sorted(reviews),"unbound_review":sorted(unrevs),"exceptions":sorted(exceptions)}
    return out
def rowrefs(r):
    out={}
    for phase in PHASES:
        v=r.get("stage_work_items",{}).get(phase,{})
        out[phase]=set(x for x in v.get("evidence_refs",[]) if isinstance(x,str))
        out[phase].update(v[k] for k in FIELDS if isinstance(v.get(k),str) and v[k])
    out["closure"]={x for x in r.get("closure_evidence_refs",[]) if isinstance(x,str)}
    if isinstance(r.get("certification_ref"),str) and r["certification_ref"]:out["closure"].add(r["certification_ref"])
    return out
def refs(d,src):
    rx=groups(d["rows"],"problem_id"); found={(str(g["issue"]),str(z["databaseId"])) for g in d["comments"] for z in g["comments"]}; files=set(d["files"]); commits=set(d["commits"]);out={}
    for key in src:
        r=rx.get(int(key),[]); lists=rowrefs(r[0] if len(r)==1 else {})
        result={}
        for phase,items in lists.items():
            missing=[];external=[];resolved=[]
            for v in sorted(items):
                u=URL.fullmatch(v); c=COMMIT.fullmatch(v)
                if u:ok=u.groups() in found
                elif c:ok=c[1] in commits
                elif v.startswith(("https://","http://")):external.append(v);continue
                else:ok=v in files
                (resolved if ok else missing).append(v)
            result[phase]={"resolved":resolved,"missing":missing,"external":external}
        out[key]=result
    return out
def stages(d,src,ret,ref):
    rx=groups(d["rows"],"problem_id");out={}
    for key,s in src.items():
        rows=rx.get(int(key),[]); r=rows[0] if len(rows)==1 else {}; flags=list(s["flags"]); rr=ret[key]
        if s["recorded"]=="NOT_RECONCILED":flags.append("SOURCE_UNRECONCILED")
        if s["live"]=="closed" and not rr["bound"]:flags.append("CLOSED_NO_BOUND_RETURN")
        if s["live"]=="closed" and not rr["reviewed"]:flags.append("CLOSED_NO_BOUND_REVIEW")
        if rr["unbound"]:flags.append("UNBOUND_RETURN")
        if rr["unbound_review"]:flags.append("UNBOUND_REVIEW")
        if rr["duplicate"]:flags.append("DUPLICATE_RETURN")
        if rr["exceptions"]:flags.append("RETURN_EXCEPTION")
        if not r:out[key]=sorted(flags);continue
        st=r.get("stage_work_items",{})
        if r.get("mathcert_status")!="NOT_SUBMITTED":flags.append("CERTIFICATION_REQUIRES_RESERVED_REVIEW")
        if r.get("catalogue_status_at_lock")=="open" and r.get("scope")=="FULL_ORIGINAL_CONJECTURE_SOLVED":flags.append("OPEN_FULL_SOLVED")
        for p in PHASES:
            v=st.get(p,{})
            f=ref[key][p]; state=v.get("work_status")
            if f["missing"]:flags.append(p+":MISSING_REF")
            if f["external"]:flags.append(p+":EXTERNAL_UNVERIFIED")
            if state in GREEN and (not v.get("evidence_refs") or v.get("review_status") in (None,"","NOT_REVIEWED","PENDING")):flags.append(p+":GREEN_NO_REVIEW")
            if state=="PROTECTED_ADMITTED" and v.get("protected_admission_ref") not in f["resolved"]:flags.append(p+":CUSTODY_UNBOUND")
            if v.get("formal_replay_receipt") is not None and (p!="C" or any(v.get(k) not in f["resolved"] for k in ("formal_replay_receipt","axiom_report_receipt","semantic_equivalence_receipt"))):flags.append(p+":REPLAY_UNBOUND")
            if state=="EVIDENCE_BLOCKED" and (not v.get("blocker") or not v.get("evidence_refs")):flags.append(p+":BLOCKER_UNEVIDENCED")
        if ref[key]["closure"]["missing"]:flags.append("CLOSURE_MISSING_REF")
        if ref[key]["closure"]["external"]:flags.append("CLOSURE_EXTERNAL_UNVERIFIED")
        if r.get("closure_status")=="ADMITTED_BOUNDED_COMPLETE":
            if (st.get("D",{}).get("work_status")!="PROTECTED_ADMITTED" or not r.get("closure_evidence_refs") or s["recorded"] in ("NOT_RECONCILED","unknown") or r.get("triage_decision")=="PENDING" or any(st.get(p,{}).get("work_status") not in GREEN for p in PHASES) or any(ref[key][p]["missing"] for p in (*PHASES,"closure"))):
                flags.append("FALSE_CLOSURE")
        out[key]=sorted(flags)
    return out
def report(d,src,ret,ref,stage):
    flags={}
    for key,ls in stage.items():
        for f in ls:flags.setdefault(f,[]).append(int(key))
    return {"problems":len(src),"live_open":sum(r["live"]=="open" for r in src.values()),"live_closed":sum(r["live"]=="closed" for r in src.values()),"bound_returns":sum(len(r["bound"]) for r in ret.values()),"bound_reviewed_returns":sum(len(r["reviewed"]) for r in ret.values()),"resolved_refs":sum(len(v["resolved"]) for r in ref.values() for v in r.values()),"flags":{k:sorted(v) for k,v in flags.items()},"certification_inferred":False}
def evaluate(d):
    a=source(d);b=returns(d,a);c=refs(d,a);e=stages(d,a,b,c);f=report(d,a,b,c,e)
    return dict(zip(MODULES,(a,b,c,e,f)))
def subset(d,ids):
    ids=set(ids);r=[x for x in d["registry"] if x["problem_id"] in ids]; numbers={x["issue_number"] for x in r}
    return dict(d,registry=r,rows=[x for x in d["rows"] if x["problem_id"] in ids],issues=[x for x in d["issues"] if x["number"] in numbers],comments=[x for x in d["comments"] if x["issue"] in numbers or x["issue"] not in {z["issue_number"] for z in d["registry"]}])
def fixtures(d):
    # Held-out actual records plus adversarial mutations; no oracle labels are mounted.
    a=subset(d,[1,2,3,4,6,7,16,27,71,248,560,561,562,701,1201])
    b=copy.deepcopy(a)
    b["issues"][0]["body"]+=" altered";b["rows"][1]["source_audit_issue"]+=1
    b["issues"].append(copy.deepcopy(b["issues"][2]));b["rows"].pop(3)
    b["comments"][0]["comments"].append({"databaseId":9999999999,"body":"RESULT/1\nASSIGNMENT_ID: ERDOS-CATALOGUE-0002-S01\nPROBLEM_ID: 2\nDISPOSITION: BOUNDED_TASK_DESIGNED\n","url":BASE+"1270#issuecomment-9999999999"})
    b["comments"][1]["comments"].append(copy.deepcopy(b["comments"][1]["comments"][0]))
    b["comments"][1]["comments"][-1]["databaseId"]=9999999998
    b["comments"][2]["comments"].append({"databaseId":9999999997,"body":"EVIDENCE_REVIEW/1\nWORKER_RESULT: "+BASE+"1270#issuecomment-6099562233","url":BASE+"1272#issuecomment-9999999997"})
    c=copy.deepcopy(a)
    for r in c["rows"][:4]:
        r["stage_work_items"]["B"]["work_status"]="PROTECTED_ADMITTED"
        r["stage_work_items"]["B"]["protected_admission_ref"]="grandchallenge/MATH-PROGRAMME@"+"0"*40
        r["stage_work_items"]["B"]["evidence_refs"]=["absent/file.json",BASE+"1270#issuecomment-9999999991","https://example.invalid/evidence"]
        r["stage_work_items"]["C"]["formal_replay_receipt"]="absent/replay.log"
        r["stage_work_items"]["C"]["axiom_report_receipt"]=None
        r["closure_status"]="ADMITTED_BOUNDED_COMPLETE";r["mathcert_status"]="CERTIFIED";r["certification_ref"]="MATHCERT-UNVERIFIED"
        r["catalogue_status_at_lock"]="open";r["scope"]="FULL_ORIGINAL_CONJECTURE_SOLVED"
    # Reverse all input record ordering, preserving exact duplicate detection order within issue.
    for key in ("registry","rows","issues","comments","files","commits"):c[key].reverse()
    return [("actual",d),("actual_selected",a),("hostile_binding",b),("hostile_scope",c)]

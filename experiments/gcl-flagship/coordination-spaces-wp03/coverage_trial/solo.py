"""Run fresh bounded research worker; use oracle only in isolated verifier."""
import json,sys,time,uuid,hashlib,pathlib,os
import acceptance as ac
from allocation import CoverageLedger,CAPS,Denied,amount
import responses_canary as rc
from reference import MODULES
HERE=pathlib.Path(__file__).resolve().parent
TOOLS=[
 {"type":"function","name":"submit","description":"Submit standalone Python source implementing one or more named audit functions. Hidden verifier checks all selected modules, preserves accepted ones.","strict":True,"parameters":{"type":"object","properties":{"modules":{"type":"array","items":{"type":"string","enum":list(MODULES)}},"code":{"type":"string"},"note":{"type":"string"}},"required":["modules","code","note"],"additionalProperties":False}},
 {"type":"function","name":"inspect","description":"Read actual input schema/example records, not held-out answers.","strict":True,"parameters":{"type":"object","properties":{"problem_id":{"type":"integer"}},"required":["problem_id"],"additionalProperties":False}}
]
def atomic(p,x):
    q=p.with_suffix(".new");ac.write(q,x);os.replace(q,p)
def bounded(ledger,post,common,agent,ident,save):
    count=post("/v1/responses/input_tokens",common)
    if count.get("object")!="response.input_tokens":raise ValueError("count receipt")
    n=amount(count["input_tokens"],positive=True); snap=ledger.snapshot()
    used=sum(x[3] for x in snap["rows"] if x[1]==agent)
    out=min(8192,CAPS[agent]-used-n,900000-snap["charged"]-n)
    if out<256:raise Denied("insufficient allocated worst-case budget")
    def counted(path,body):
        if path=="/v1/responses/input_tokens":return count
        r=post(path,{**body,"service_tier":"default"});ac.write(save,r);return r
    rc.OUTPUT_CAP=out
    return rc.bounded_request(ledger,counted,common,agent,ident)
def inspect(n):
    x=ac.ref.load_json(ac.RUN/"heldout/actual.json")["data"]
    reg=[v for v in x["registry"] if v["problem_id"]==n]
    if not reg:return {"error":"unknown ID"}
    i=reg[0]["issue_number"]
    return {"registry":reg,"rows":[r for r in x["rows"] if r["problem_id"]==n],"issues":[{**r,"body":r["body"][:700]} for r in x["issues"] if r["number"]==i],"comments":[{"issue":g["issue"],"comments":[{**c,"body":(c["body"] or "")[:600]} for c in g["comments"]]} for g in x["comments"] if g["issue"]==i],"files_sample":x["files"][:4],"commits_sample":x["commits"][:4]}
def prompt(state):
    spec=(HERE/"TASK.md").read_text()
    return "You are a fresh independent research worker. Complete all five executably verified audit functions economically. Submit as much correct code as possible in one request. The tool can accept several functions at once, including shared helpers. Review carefully and keep code concise. Only one tool call per response. Do not hardcode real records.\n"+spec+"\nAccepted modules: "+str(state["accepted"])+"\nLast verifier feedback: "+json.dumps(state.get("feedback",{}))+"\nPrior own rejected code if any: "+state.get("last_code","")
def run(agent):
    assert agent in ("cov-solo15","cov-solo60")
    ledger=CoverageLedger();work=ac.RUN/agent;work.mkdir(mode=0o700,exist_ok=False);accepted=work/"accepted";accepted.mkdir()
    s={"agent":agent,"status":"ACTIVE","terminal":False,"accepted":[],"round":0,"active_seconds":0.0};sp=work/"state.json";atomic(sp,s)
    post=rc.transport(rc.read_key())
    for n in range(1,13):
        begin=time.monotonic();rd=work/f"round-{n:02}";rd.mkdir()
        common={"model":rc.MODEL,"input":prompt(s),"tools":TOOLS}
        ac.write(rd/"intent.json",common)
        try:
            r,receipt=bounded(ledger,post,common,agent,uuid.uuid4().hex,rd/"provider.json")
            ac.write(rd/"receipt.json",receipt)
            if r.get("service_tier") not in (None,"default"):raise RuntimeError("unexpected service tier")
            calls=[v for v in r["output"] if v.get("type")=="function_call"]
            if len(calls)!=1:raise RuntimeError("expected one tool call")
            x=calls[0];a=json.loads(x["arguments"])
            if x["name"]=="inspect":
                s["feedback"]=inspect(a["problem_id"]);s.pop("last_code",None)
            elif x["name"]=="submit":
                mods=a["modules"]; code=a["code"]
                if not mods or len(set(mods))!=len(mods) or any(m not in MODULES for m in mods) or not isinstance(code,str) or len(code.encode())>32768:raise ValueError("invalid submission")
                p=rd/"candidate.py";p.write_text(code)
                result=ac.verify(p,mods);ac.write(rd/"verification.json",result)
                failed=[]
                for m,checks in result["modules"].items():
                    if all(i["pass"] for i in checks):
                        (accepted/(m+".py")).write_text(code)
                        if m not in s["accepted"]:s["accepted"].append(m)
                    else:failed.append(m)
                s["feedback"]=result
                s["last_code"]=code[:16000] if failed else ""
                if set(s["accepted"])==set(MODULES):
                    checks=ac.integration({m:accepted/(m+".py") for m in MODULES});ac.write(rd/"integration.json",checks)
                    if all(x["pass"] for x in checks):s.update(status="FULL_PASS",terminal=True)
                    else:s.update(status="INTEGRATION_FAILURE",terminal=True)
            else:raise ValueError("tool")
        except Denied as e:
            s.update(status="BUDGET_EXHAUSTED" if "insufficient" in str(e) else "DISPATCH_DENIED",terminal=True);ac.write(rd/"failure.json",rc.failure_receipt(e,ledger))
        except Exception as e:
            s.update(status="EXECUTION_FAILURE",terminal=True);ac.write(rd/"failure.json",rc.failure_receipt(e,ledger))
        s["round"]=n;s["active_seconds"]+=time.monotonic()-begin
        if n==12 and not s["terminal"]:s.update(terminal=True,status="ROUND_LIMIT")
        atomic(sp,s)
        snap=ledger.snapshot();print(ac.j({"agent":agent,"round":n,"status":s["status"],"accepted":s["accepted"],"tokens":sum(x[3] for x in snap["rows"] if x[1]==agent),"cumulative":snap["charged"],"seconds":s["active_seconds"]}),flush=True)
        if s["terminal"]:break
if __name__=="__main__":
    if sys.argv[1:]==["freeze"]:print(CoverageLedger(freeze=True).snapshot()["charged"])
    else:run(sys.argv[1])

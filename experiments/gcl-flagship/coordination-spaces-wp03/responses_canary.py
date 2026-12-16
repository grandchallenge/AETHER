"""Two-request live qualification only; not a general agent executor."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import stat
import tempfile
import time
from uuid import uuid4

from budget_ledger import Ledger, Denied, amount

MODEL = "gpt-6-luna"
OUTPUT_CAP = 2048
TOTAL_CAP = 12000
KEY_PATH = Path.home() / ".config/gcl/aether-wp03-api-key"
SOURCE = Path(__file__).with_name("queue-challenge.json")
TOOL = {"type":"function", "name":"source_sha256",
        "description":"Compute SHA256 of the fixed public queue-challenge.json source.",
        "parameters":{"type":"object","properties":{},"additionalProperties":False},
        "strict":True}

def read_key():
    fd = os.open(KEY_PATH, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        s = os.fstat(f.fileno())
        if not stat.S_ISREG(s.st_mode) or s.st_uid != os.getuid() or s.st_mode & 0o077:
            raise RuntimeError("key file must be a private regular file owned by this user")
        key = f.read(4097).decode("ascii").strip()
    if not key or len(key)>4096 or any(c.isspace() for c in key):
        raise RuntimeError("invalid key file")
    return key

# Retain only fixed-vocabulary diagnostics, never provider messages or bodies.
ERROR_CODES = frozenset({
    "insufficient_quota", "rate_limit_exceeded", "model_not_found",
    "invalid_api_key", "invalid_request_error", "unsupported_parameter",
    "unsupported_value", "server_error", "access_denied", "permission_denied",
    "billing_hard_limit_reached", "context_length_exceeded",
    "invalid_value", "invalid_type", "missing_required_parameter",
})
ERROR_PARAMS = frozenset({
    "model", "max_output_tokens", "store", "tools", "input",
    "tools[0].strict", "tools[0].parameters", "reasoning.effort",
})

class ProviderHTTPError(RuntimeError):
    def __init__(self, status, body=b""):
        super().__init__("provider request failed; no retry")
        self.diagnostic = {"http_status": int(status)}
        try:
            err = json.loads(body).get("error", {})
            for field, allowed in (("code", ERROR_CODES), ("type", ERROR_CODES),
                                   ("param", ERROR_PARAMS)):
                v = err.get(field)
                if isinstance(v, str) and v in allowed:
                    self.diagnostic[field] = v
        except (ValueError, AttributeError, TypeError, UnicodeError):
            pass

class ResponseSizeError(RuntimeError):
    pass

def failure_receipt(exc, ledger):
    result = {"qualification": "FAILED_OR_UNKNOWN",
              "error_type": type(exc).__name__, "ledger": ledger.snapshot()}
    if isinstance(exc, ProviderHTTPError):
        result["provider"] = exc.diagnostic
    return result

def transport(key):
    def post(path, body):
        if path not in ("/v1/responses/input_tokens","/v1/responses"):
            raise ValueError("unsupported endpoint")
        raw=json.dumps(body,separators=(",",":"),allow_nan=False).encode()
        if len(raw)>65536:
            raise ValueError("request byte cap")
        c=http.client.HTTPSConnection("api.openai.com",443,timeout=45)
        try:
            c.request("POST",path,body=raw,headers={
                "Authorization":"Bearer "+key,"Content-Type":"application/json",
                "Accept":"application/json"})
            r=c.getresponse()
            if r.status!=200:
                try:
                    body = r.read(65537)
                except (OSError, http.client.HTTPException):
                    body = b""
                raise ProviderHTTPError(r.status, body if len(body)<=65536 else b"")
            data=r.read(1048577)
            if len(data)>1048576:
                raise ResponseSizeError("response byte cap")
            return json.loads(data)
        finally:
            c.close()
    return post

def bounded_request(ledger,post,common,agent,request_id):
    if set(common)-{"model","input","tools"} or common.get("model")!=MODEL:
        raise ValueError("unexpected request fields")
    count=post("/v1/responses/input_tokens",common)
    n=amount(count["input_tokens"],positive=True)
    if count.get("object")!="response.input_tokens":
        raise ValueError("invalid count receipt")
    upper=ledger.reserve(request_id,agent,n,OUTPUT_CAP)
    start=time.monotonic()
    try:
        r=post("/v1/responses",{**common,"max_output_tokens":OUTPUT_CAP,"store":False})
        u=r["usage"]
        a,b=amount(u["input_tokens"]),amount(u["output_tokens"])
        if amount(u["total_tokens"])!=a+b:
            raise ValueError("inconsistent usage")
    except Exception:
        ledger.unknown(request_id)
        raise
    ledger.settle(request_id,a,b)
    if a!=n or b>OUTPUT_CAP:
        with ledger.tx() as db:
            db.execute("UPDATE config SET halted=1")
        raise Denied("count or output contract mismatch; halted")
    receipt={"request_id":request_id,"response_id":r.get("id"),
             "model":r.get("model"),"input_bound":n,"output_bound":OUTPUT_CAP,
             "reserved":upper,"actual_input":a,"actual_output":b,
             "seconds":time.monotonic()-start,"status":r.get("status")}
    if r.get("status")!="completed" or not r.get("model"):
        raise RuntimeError("response not completed")
    return r,receipt

def canary(ledger,post,source):
    r,one=bounded_request(ledger,post,{"model":MODEL,
        "input":"Call source_sha256 exactly once with empty arguments to obtain the digest. Do not guess it.",
        "tools":[TOOL]},"canary",uuid4().hex)
    calls=[x for x in r["output"] if x.get("type")=="function_call"]
    if len(calls)!=1 or calls[0].get("name")!="source_sha256" or json.loads(calls[0]["arguments"])!={}:
        raise RuntimeError("unexpected tool request")
    with source.open("rb") as f:
        data=f.read(65537)
    if len(data)>65536:
        raise ValueError("tool byte cap")
    digest=hashlib.sha256(data).hexdigest()
    r,two=bounded_request(ledger,post,{"model":MODEL,
        "input":"The verified local SHA256 tool returned this exact digest: "+digest+
                ". Respond with only that digest, no other text."},"canary",uuid4().hex)
    text="".join(c["text"] for x in r["output"] if x.get("type")=="message"
                 for c in x.get("content",[]) if c.get("type")=="output_text")
    if text.strip()!=digest or one["model"]!=two["model"]:
        raise RuntimeError("tool return or model mismatch")
    return {"qualification":"NARROW_LIVE_CANARY_PASS","receipts":[one,two],
            "tool":{"name":"source_sha256","bytes":len(data),"digest":digest},
            "ledger":ledger.snapshot(),
            "boundary":"two capped stateless requests and fixed read-only tool only"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--live",action="store_true",required=True,
                   help="explicitly authorized paid live inference")
    p.parse_args()
    key=read_key()
    path=Path(tempfile.mkdtemp(prefix="aether-wp03-canary-"))
    ledger=Ledger(path/"budget.sqlite",TOTAL_CAP,TOTAL_CAP)
    print(json.dumps({"ledger_path":str(path),"aggregate_cap":TOTAL_CAP}),flush=True)
    try:
        print(json.dumps(canary(ledger,transport(key),SOURCE),indent=2))
    except Exception as e:
        print(json.dumps(failure_receipt(e,ledger)))
        raise SystemExit(1)
if __name__=="__main__":
    main()

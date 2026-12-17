"""Research run with adaptive, larger output bound; existing oracle unchanged."""
import re,sys,time,json,uuid
import clean_solo_runner as c
import responses_canary as rc
from budget_ledger import Ledger,Denied,amount
from full_solo_budget import CAPS
AGENT="research-solo20"
CAP=20000
MAX_OUTPUT=6144
OLD={"solo20":8555,"solo80":60454,"clean-solo20":9296}
class ResearchLedger(Ledger):
    def __init__(self,path,freeze=False):
        super().__init__(path,900000,80000)
        with self.tx() as db:
            if dict(db.execute("SELECT agent,ceiling FROM allocation"))!=CAPS:
                raise Denied("original allocations changed")
            found=dict(db.execute("SELECT agent,SUM(charged) FROM requests WHERE agent IN ('solo20','solo80','clean-solo20') GROUP BY agent"))
            if found!=OLD or db.execute("SELECT COUNT(*) FROM requests WHERE agent IN ('solo20','solo80','clean-solo20') AND state!='settled'").fetchone()[0]:
                raise Denied("old ledger mismatch")
            if db.execute("SELECT * FROM preflight_reallocation").fetchall()!=[("clean-solo20",20000,30991,69009)]:
                raise Denied("prior reallocation mismatch")
            db.execute("CREATE TABLE IF NOT EXISTS research_reallocation (agent TEXT PRIMARY KEY, ceiling INTEGER, donor_capacity INTEGER, retired_total INTEGER)")
            wanted=[(AGENT,CAP,21695,78305)]
            got=db.execute("SELECT * FROM research_reallocation").fetchall()
            if freeze and not got:
                if db.execute("SELECT COUNT(*) FROM requests WHERE agent NOT IN ('solo20','solo80','clean-solo20')").fetchone()[0]:raise Denied("unexpected request")
                db.execute("INSERT INTO research_reallocation VALUES(?,?,?,?)",wanted[0])
                db.execute("""CREATE TRIGGER retire_clean_solo BEFORE INSERT ON requests WHEN NEW.agent='clean-solo20'
                  BEGIN SELECT RAISE(ABORT,'retired clean solo'); END""")
            elif got!=wanted:raise Denied("reallocation not frozen")
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='trigger' AND name='retire_clean_solo'").fetchone():raise Denied("retirement missing")
    def reserve(self,request_id,agent,input_upper,output_upper):
        if agent!=AGENT or not isinstance(request_id,str) or not 0<len(request_id)<=128:raise ValueError("identity")
        upper=amount(amount(input_upper)+amount(output_upper),positive=True)
        with self.tx() as db:
            if db.execute("SELECT halted FROM config").fetchone()[0]:raise Denied("halted")
            if db.execute("SELECT 1 FROM requests WHERE id=?",(request_id,)).fetchone():raise Denied("duplicate")
            total,own=db.execute("SELECT COALESCE(SUM(charged),0),COALESCE(SUM(CASE WHEN agent=? THEN charged ELSE 0 END),0) FROM requests",(agent,)).fetchone()
            if total+upper>900000 or own+upper>CAP:raise Denied("insufficient allocated worst-case budget")
            db.execute("INSERT INTO requests VALUES(?,?,?,?,?)",(request_id,agent,upper,upper,"reserved"))
        return upper
def bounded(ledger,post,common,agent,request_id):
    # Reuse the verified exact-count/settlement implementation; only set bound
    # using counted input and remaining tokens. Never enlarge aggregate ceiling.
    count=post("/v1/responses/input_tokens",common)
    if count.get("object")!="response.input_tokens":raise ValueError("invalid count receipt")
    n=amount(count["input_tokens"],positive=True)
    snap=ledger.snapshot()
    own=sum(x[3] for x in snap["rows"] if x[1]==AGENT)
    out=min(MAX_OUTPUT,CAP-own-n,900000-snap["charged"]-n)
    if out<256:raise Denied("insufficient allocated worst-case budget")
    def counted(path,body):
        return count if path=="/v1/responses/input_tokens" else post(path,body)
    before=rc.OUTPUT_CAP
    try:
        rc.OUTPUT_CAP=out
        return rc.bounded_request(ledger,counted,common,agent,request_id)
    finally:rc.OUTPUT_CAP=before
old_request=c.request
def request(s):
    p,t=old_request(s)
    p=p.replace("within 2048 tokens","within the request output allowance (at most 6144 tokens)")
    if c.phase(s) in ("proof4","proof6"):
        p+="\nProof guard accepts the ordinary ASCII letters, digits, underscores, whitespace, periods, commas, parentheses, brackets, colon, equals, apostrophe, plus/minus, comparison signs, pipe, and the Lean symbols ⟨⟩ ≤ ≥ ∧ ∀ ∃ → λ · α ¬ ∉ ∈ ⊢ plus ?_ placeholders. Do not use semicolons, braces, comments or nonlisted characters. Use newline-separated tactics. Core Lean lacks Mathlib's unqualified generic order lemmas; use Nat-qualified lemmas or omega for Nat arithmetic."
    return p,t
old_guard=c.oracle.proof_body
def proof_body(body):
    try:return old_guard(body)
    except ValueError as e:
        if str(e)=="proof characters":
            bad=sorted(set(x for x in body if not re.fullmatch(r"[A-Za-z0-9_ .\t\n(),\[\]⟨⟩:=≤<≥>∧∀∃→λ·'α+\-¬∉∈⊢|?]",x)))
            raise ValueError("disallowed proof characters: "+", ".join(f"U+{ord(x):04X} {x!r}" for x in bad)+"; use permitted syntax") from e
        raise
c.AGENT=AGENT;c.CAP=CAP;c.WORK=c.ROOT/AGENT;c.STATE=c.WORK/"state.json"
c.CleanLedger=ResearchLedger;c.bounded_request=bounded;c.request=request
c.oracle.proof_body=proof_body
if __name__=="__main__":
    if sys.argv[1:]==["freeze"]:
        print(ResearchLedger(c.ROOT/"trial-budget.sqlite",freeze=True).snapshot()["charged"])
    elif not sys.argv[1:]:c.main()
    else:raise ValueError("unsupported argument")

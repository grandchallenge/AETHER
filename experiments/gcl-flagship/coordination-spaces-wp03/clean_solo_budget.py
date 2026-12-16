"""Append-only preflight reallocation; preserve all original request rows."""
from budget_ledger import Ledger, Denied, amount
from full_solo_budget import CAPS
AGENT="clean-solo20"
CAP=20000
OLD={"solo20":8555,"solo80":60454}
class CleanLedger(Ledger):
    def __init__(self,path,freeze=False):
        super().__init__(path,900000,80000)
        with self.tx() as db:
            if dict(db.execute("SELECT agent,ceiling FROM allocation"))!=CAPS:
                raise Denied("original allocation mismatch")
            got=dict(db.execute("SELECT agent,SUM(charged) FROM requests WHERE agent IN ('solo20','solo80') GROUP BY agent"))
            if got!=OLD or db.execute("SELECT COUNT(*) FROM requests WHERE agent IN ('solo20','solo80') AND state!='settled'").fetchone()[0]:
                raise Denied("prior ledger mismatch")
            db.execute("CREATE TABLE IF NOT EXISTS preflight_reallocation (agent TEXT PRIMARY KEY, ceiling INTEGER, donor_capacity INTEGER, retired_total INTEGER)")
            row=db.execute("SELECT * FROM preflight_reallocation").fetchall()
            expected=[(AGENT,CAP,30991,69009)]
            if freeze and not row:
                if db.execute("SELECT COUNT(*) FROM requests WHERE agent NOT IN ('solo20','solo80')").fetchone()[0]:
                    raise Denied("unexpected dispatch")
                db.execute("INSERT INTO preflight_reallocation VALUES(?,?,?,?)",expected[0])
                db.execute("""CREATE TRIGGER retire_original_solo BEFORE INSERT ON requests
                  WHEN NEW.agent IN ('solo20','solo80')
                  BEGIN SELECT RAISE(ABORT,'retired preflight'); END""")
            elif row!=expected:
                raise Denied("missing/mismatched frozen reallocation")
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='trigger' AND name='retire_original_solo'").fetchone():
                raise Denied("retirement missing")
    def reserve(self,request_id,agent,input_upper,output_upper):
        if agent!=AGENT or not isinstance(request_id,str) or not 0<len(request_id)<=128:
            raise ValueError("identity")
        upper=amount(amount(input_upper)+amount(output_upper),positive=True)
        with self.tx() as db:
            if db.execute("SELECT halted FROM config").fetchone()[0]:
                raise Denied("halted")
            if db.execute("SELECT 1 FROM requests WHERE id=?",(request_id,)).fetchone():
                raise Denied("duplicate")
            total,own=db.execute("SELECT COALESCE(SUM(charged),0),COALESCE(SUM(CASE WHEN agent=? THEN charged ELSE 0 END),0) FROM requests",(agent,)).fetchone()
            if total+upper>900000 or own+upper>CAP:
                raise Denied("insufficient allocated worst-case budget")
            db.execute("INSERT INTO requests VALUES(?,?,?,?,?)",(request_id,agent,upper,upper,"reserved"))
        return upper

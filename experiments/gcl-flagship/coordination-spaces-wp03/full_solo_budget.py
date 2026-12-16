"""Trial-wide immutable allocation table, atomic reservations under shared ledger."""
from budget_ledger import Ledger,Denied,amount

CAPS={"solo20":20000,"solo80":80000}
for i in range(1,4):
    for arm in "ABC":
        CAPS.update({f"{arm}{i}-worker{j}":20000 for j in range(1,5)})
        CAPS[f"{arm}{i}-review"]=8000
assert sum(CAPS.values())==892000

class AllocatedLedger(Ledger):
    def __init__(self,path):
        super().__init__(path,900000,80000)
        with self.tx() as db:
            db.execute("CREATE TABLE IF NOT EXISTS allocation (agent TEXT PRIMARY KEY, ceiling INTEGER NOT NULL)")
            rows=dict(db.execute("SELECT agent,ceiling FROM allocation"))
            if not rows:
                db.executemany("INSERT INTO allocation VALUES(?,?)",sorted(CAPS.items()))
            elif rows!=CAPS:
                raise Denied("allocation mismatch")
    def reserve(self,request_id,agent,input_upper,output_upper):
        if not isinstance(request_id,str) or not 0<len(request_id)<=128 or agent not in CAPS:raise ValueError("identity")
        upper=amount(amount(input_upper)+amount(output_upper),positive=True)
        with self.tx() as db:
            if db.execute("SELECT halted FROM config").fetchone()[0]:raise Denied("halted")
            if db.execute("SELECT 1 FROM requests WHERE id=?",(request_id,)).fetchone():raise Denied("duplicate")
            total,own=db.execute("SELECT COALESCE(SUM(charged),0),COALESCE(SUM(CASE WHEN agent=? THEN charged ELSE 0 END),0) FROM requests",(agent,)).fetchone()
            if total+upper>self.total or own+upper>CAPS[agent]:raise Denied("insufficient allocated worst-case budget")
            db.execute("INSERT INTO requests VALUES(?,?,?,?,?)",(request_id,agent,upper,upper,"reserved"))
        return upper

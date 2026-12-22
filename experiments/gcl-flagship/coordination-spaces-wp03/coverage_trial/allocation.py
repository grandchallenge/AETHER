"""Additive allocation under unchanged trial-wide ceiling."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from budget_ledger import Ledger,Denied,amount
LEDGER=Path("/tmp/aether-wp03-full-solo.yqEPq3/trial-budget.sqlite")
CAPS={"cov-solo15":15000,"cov-solo60":60000}
for r in range(1,4):
    for arm in "ABC":
        CAPS.update({f"cov-{arm}{r}-w{j}":15000 for j in range(1,5)})
        CAPS[f"cov-{arm}{r}-review"]=8000
assert sum(CAPS.values())==687000
class CoverageLedger(Ledger):
    def __init__(self,freeze=False,path=LEDGER):
        super().__init__(path,900000,80000)
        with self.tx() as db:
            db.execute("CREATE TABLE IF NOT EXISTS coverage_allocation(agent TEXT PRIMARY KEY,ceiling INTEGER NOT NULL)")
            got=dict(db.execute("SELECT * FROM coverage_allocation"))
            if not got and freeze:
                old=dict(db.execute("SELECT agent,SUM(charged) FROM requests GROUP BY agent"))
                if old!={"solo20":8555,"solo80":60454,"clean-solo20":9296,"research-solo20":16493} or db.execute("SELECT COUNT(*) FROM requests WHERE state!='settled'").fetchone()[0]:raise Denied("old ledger inconsistent")
                db.executemany("INSERT INTO coverage_allocation VALUES(?,?)",sorted(CAPS.items()))
                db.execute("""CREATE TRIGGER retire_previous_allocations BEFORE INSERT ON requests
                    WHEN NEW.agent NOT IN (SELECT agent FROM coverage_allocation)
                    BEGIN SELECT RAISE(ABORT,'retired allocation'); END""")
            elif got!=CAPS:raise Denied("coverage allocation mismatch")
            if not db.execute("SELECT 1 FROM sqlite_master WHERE name='retire_previous_allocations' AND type='trigger'").fetchone():raise Denied("retirement absent")
    def reserve(self,request_id,agent,input_upper,output_upper):
        if agent not in CAPS or not isinstance(request_id,str) or not 0<len(request_id)<=128:raise ValueError("identity")
        upper=amount(amount(input_upper)+amount(output_upper),positive=True)
        with self.tx() as db:
            if db.execute("SELECT halted FROM config").fetchone()[0]:raise Denied("halted")
            if db.execute("SELECT 1 FROM requests WHERE id=?",(request_id,)).fetchone():raise Denied("duplicate")
            total,own=db.execute("SELECT COALESCE(SUM(charged),0),COALESCE(SUM(CASE WHEN agent=? THEN charged ELSE 0 END),0) FROM requests",(agent,)).fetchone()
            if total+upper>900000 or own+upper>CAPS[agent]:raise Denied("insufficient allocated worst-case budget")
            db.execute("INSERT INTO requests VALUES(?,?,?,?,?)",(request_id,agent,upper,upper,"reserved"))
        return upper

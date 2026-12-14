"""Local pre-dispatch reservations; no model transport or provider authority."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3

MAX = 10**12

class Denied(RuntimeError):
    pass

def amount(n, *, positive=False):
    if type(n) is not int or not int(positive) <= n <= MAX:
        raise ValueError("invalid token amount")
    return n

class Ledger:
    def __init__(self, path, total, per_agent):
        self.path = Path(path)
        self.total = amount(total, positive=True)
        self.per_agent = amount(per_agent, positive=True)
        with self.tx() as db:
            db.execute("CREATE TABLE IF NOT EXISTS config (id INTEGER PRIMARY KEY CHECK(id=1), total INTEGER, individual INTEGER, halted INTEGER NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY, agent TEXT NOT NULL, reserved INTEGER NOT NULL, charged INTEGER NOT NULL, state TEXT NOT NULL)")
            db.execute("INSERT OR IGNORE INTO config VALUES(1,?,?,0)", (self.total,self.per_agent))
            if db.execute("SELECT total,individual FROM config").fetchone() != (self.total,self.per_agent):
                raise Denied("ledger ceiling mismatch")

    @contextmanager
    def tx(self):
        db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        try:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def reserve(self, request_id, agent, input_upper, output_upper):
        if not all(isinstance(s,str) and 0<len(s)<=128 for s in (request_id,agent)):
            raise ValueError("invalid identity")
        upper=amount(amount(input_upper)+amount(output_upper),positive=True)
        with self.tx() as db:
            if db.execute("SELECT halted FROM config").fetchone()[0]:
                raise Denied("experiment halted")
            if db.execute("SELECT 1 FROM requests WHERE id=?", (request_id,)).fetchone():
                raise Denied("duplicate request; never resend")
            total,own=db.execute("SELECT COALESCE(SUM(charged),0), COALESCE(SUM(CASE WHEN agent=? THEN charged ELSE 0 END),0) FROM requests",(agent,)).fetchone()
            if total+upper>self.total or own+upper>self.per_agent:
                raise Denied("insufficient worst-case budget")
            db.execute("INSERT INTO requests VALUES(?,?,?,?,?)",(request_id,agent,upper,upper,"reserved"))
        # The caller may dispatch ONCE, only immediately following successful return.
        return upper

    def unknown(self, request_id):
        # Crash or transport failure does not refund capacity.
        with self.tx() as db:
            if db.execute("UPDATE requests SET state='unknown' WHERE id=? AND state='reserved'",(request_id,)).rowcount!=1:
                raise Denied("not an outstanding reservation")

    def settle(self, request_id, input_tokens, output_tokens):
        # Only trusted verified provider receipts may call this. Cached input included.
        used=amount(amount(input_tokens)+amount(output_tokens))
        breach=False
        with self.tx() as db:
            r=db.execute("SELECT reserved,state FROM requests WHERE id=?",(request_id,)).fetchone()
            if r is None or r[1] not in ("reserved","unknown"):
                raise Denied("not an unsettled reservation")
            breach=used>r[0]
            db.execute("UPDATE requests SET charged=?,state=? WHERE id=?",
                       (used,"breach" if breach else "settled",request_id))
            if breach:
                db.execute("UPDATE config SET halted=1")
        if breach:
            raise Denied("provider exceeded bound; experiment halted")

    def snapshot(self):
        with self.tx() as db:
            halted=db.execute("SELECT halted FROM config").fetchone()[0]
            rows=db.execute("SELECT id,agent,reserved,charged,state FROM requests ORDER BY id").fetchall()
            return {"halted":bool(halted),"charged":sum(r[3] for r in rows),"rows":rows}

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import tempfile
import unittest
from budget_ledger import Ledger, Denied

def reserve_process(args):
    path,i=args
    l=Ledger(path,100,100)
    try:
        l.reserve(str(i),str(i),19,6)
        return True
    except Denied:
        return False

class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/"ledger.sqlite"
        self.l=Ledger(self.p,100,60)
    def test_exact_and_agent(self):
        self.l.reserve("a","x",40,20)
        with self.assertRaises(Denied): self.l.reserve("b","x",1,0)
        self.l.reserve("c","y",30,10)
        with self.assertRaises(Denied): self.l.reserve("d","z",1,0)
        self.assertEqual(self.l.snapshot()["charged"],100)
    def test_restart_and_unknown(self):
        self.l.reserve("a","x",40,20)
        # Reopen without any completion receipt, e.g. after a crash.
        l=Ledger(self.p,100,60)
        with self.assertRaises(Denied): l.reserve("a","x",40,20)
        l.unknown("a")
        self.assertEqual(l.snapshot()["charged"],60)
        with self.assertRaises(Denied): l.reserve("b","x",1,0)
        with self.assertRaises(Denied): Ledger(self.p,101,60)
    def test_settlement(self):
        self.l.reserve("a","x",40,20)
        self.l.settle("a",12,8)
        self.assertEqual(self.l.snapshot()["charged"],20)
        with self.assertRaises(Denied): self.l.settle("a",0,0)
        self.l.reserve("b","x",35,5)
    def test_unknown_late_receipt(self):
        self.l.reserve("a","x",10,20)
        self.l.unknown("a")
        self.l.settle("a",10,5)
        self.assertEqual(self.l.snapshot()["charged"],15)
    def test_breach_latched(self):
        self.l.reserve("a","x",10,5)
        with self.assertRaises(Denied): self.l.settle("a",11,5)
        self.assertTrue(Ledger(self.p,100,60).snapshot()["halted"])
        self.assertEqual(self.l.snapshot()["charged"],16)
        with self.assertRaises(Denied): self.l.reserve("b","y",1,1)
    def test_invalid_amounts(self):
        for x in (True,-1,1.5,"2",10**13):
            with self.assertRaises(ValueError): self.l.reserve("a","x",x,1)
        self.assertEqual(self.l.snapshot()["charged"],0)
    def test_concurrent_aggregate(self):
        p=Path(self.tmp.name)/"race.sqlite"
        l=Ledger(p,100,100)
        with ProcessPoolExecutor(max_workers=8) as pool:
            r=list(pool.map(reserve_process,[(str(p),i) for i in range(16)]))
        self.assertEqual(sum(r),4)
        self.assertEqual(l.snapshot()["charged"],100)
        print("16 competing requests; 4 admitted; 12 refused; 100/100 reserved")
if __name__=="__main__":
    unittest.main(verbosity=2)

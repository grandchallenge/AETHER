"""Offline adapter contract tests; no provider call or model qualification."""
import tempfile
from pathlib import Path
import unittest
from budget_ledger import Ledger,Denied
from responses_canary import bounded_request,MODEL,OUTPUT_CAP

class Contract(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.l=Ledger(Path(self.tmp.name)/"l.sqlite",3000,3000)
        self.common={"model":MODEL,"input":"fixture"}
    def test_count_then_reserve_then_one_request(self):
        calls=[]
        def post(path,body):
            calls.append((path,body))
            if path.endswith("input_tokens"):
                return {"object":"response.input_tokens","input_tokens":100}
            self.assertEqual(self.l.snapshot()["charged"],100+OUTPUT_CAP)
            self.assertEqual(body,{**self.common,"max_output_tokens":OUTPUT_CAP,"store":False})
            return {"status":"completed","model":MODEL,"usage":{"input_tokens":100,
                    "output_tokens":30,"total_tokens":130}}
        _,receipt=bounded_request(self.l,post,self.common,"a","1")
        self.assertEqual(len(calls),2)
        self.assertEqual(self.l.snapshot()["charged"],130)
        self.assertEqual(receipt["actual_output"],30)
    def test_no_generation_without_budget(self):
        calls=[]
        def post(path,body):
            calls.append(path)
            return {"object":"response.input_tokens","input_tokens":1000}
        with self.assertRaises(Denied):
            bounded_request(self.l,post,self.common,"a","1")
        self.assertEqual(calls,["/v1/responses/input_tokens"])
    def test_unknown_no_retry(self):
        calls=[]
        def post(path,body):
            calls.append(path)
            if path.endswith("input_tokens"):
                return {"object":"response.input_tokens","input_tokens":100}
            raise TimeoutError()
        with self.assertRaises(TimeoutError):
            bounded_request(self.l,post,self.common,"a","1")
        self.assertEqual(len(calls),2)
        self.assertEqual(self.l.snapshot()["charged"],100+OUTPUT_CAP)
        self.assertEqual(self.l.snapshot()["rows"][0][-1],"unknown")
    def test_mismatch_halts_even_if_total_below_bound(self):
        def post(path,body):
            if path.endswith("input_tokens"):
                return {"object":"response.input_tokens","input_tokens":100}
            return {"status":"completed","model":MODEL,"usage":{"input_tokens":101,
                    "output_tokens":30,"total_tokens":131}}
        with self.assertRaises(Denied):
            bounded_request(self.l,post,self.common,"a","1")
        self.assertTrue(self.l.snapshot()["halted"])
        self.assertEqual(self.l.snapshot()["charged"],131)

if __name__=="__main__":
    unittest.main(verbosity=2)

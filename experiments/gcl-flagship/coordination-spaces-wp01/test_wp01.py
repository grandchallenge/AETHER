"""Acceptance tests against compiled native process, not a mocked backend."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
import os
import json
import subprocess
import tempfile
import time
import unittest
from uuid import uuid4

from aether_tuple_facade import ExperimentalKernelBackend, TupleSpace

EXE = os.environ["AETHER_WP01_EXE"]

def publish(args):
    path, i = args
    b = ExperimentalKernelBackend(EXE, path)
    return b.out(("job", i)).tuple_id

def claim(args):
    path, i = args
    b = ExperimentalKernelBackend(EXE, path)
    c = b.claim(("exclusive", None), owner=f"worker-{i}", ttl_seconds=60)
    return asdict(c) if c else None

class Acceptance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "space"
        self.b = ExperimentalKernelBackend.create(EXE, self.path)
        self.s = TupleSpace(self.b)

    def tearDown(self):
        self.tmp.cleanup()

    def test_native_history_and_completion(self):
        r = self.s.out("need", "proof", payload={"goal": 7})
        initial = self.s.explain(r.tuple_id)
        self.assertEqual(initial["status"], "open")
        self.assertEqual(len(self.s.read(("need", None))), 1)
        c = self.s.claim(("need", None), owner="agent")
        claimed = self.s.explain(r.tuple_id)
        self.assertEqual(claimed["status"], "claimed")
        self.assertEqual(self.s.read(("need", None)), [])
        completed = self.s.complete(c, result={"certificate": "example"})
        self.assertEqual(completed.fields[0], "completion")
        restarted = ExperimentalKernelBackend(EXE, self.path)
        self.assertEqual(restarted.explain(r.tuple_id)["status"], "complete")
        self.assertEqual(restarted.explain_at(r.tuple_id, initial["cut"])["status"], "open")
        self.assertEqual(restarted.explain_at(r.tuple_id, claimed["cut"])["status"], "claimed")
        self.assertEqual(len(restarted.read(("completion", None, None, None))), 1)
        with self.assertRaises(RuntimeError):
            restarted.explain_at(r.tuple_id, initial["cut"] - 1)
        with self.assertRaises(RuntimeError):
            restarted.complete(c)
        self.assertTrue(claimed["proof"]["tuples"])
        self.assertTrue(all(e["provenance"]["source_ref"]["digest"].startswith("sha256:") for e in claimed["events"]))

    def test_independent_process_contention(self):
        self.s.out("exclusive", "one")
        with ProcessPoolExecutor(max_workers=6) as p:
            ids = list(p.map(publish, [(str(self.path), i) for i in range(12)]))
            claims = list(p.map(claim, [(str(self.path), i) for i in range(12)]))
        self.assertEqual(len(set(ids)), 12)
        self.assertEqual(len(self.s.read(("job", None))), 12)
        self.assertEqual(sum(c is not None for c in claims), 1)

    def test_replayed_response_and_no_match(self):
        req = {"op": "out", "request_id": uuid4().hex, "fields": ["task", 1]}
        # Discard the first response, as if transport lost it after commit.
        first = self.b.request(req)
        retry = ExperimentalKernelBackend(EXE, self.path).request(req)
        self.assertTrue(retry["historical"])
        self.assertEqual(first["result"], retry["result"])
        self.assertEqual(len(self.s.read(("task", None))), 1)
        with self.assertRaisesRegex(RuntimeError, "different body"):
            self.b.request({**req, "fields": ["task", 2]})
        empty = {"op":"claim","request_id":uuid4().hex,"pattern":["later"],"owner":"a","ttl_seconds":60}
        self.assertIsNone(self.b.request(empty)["result"])
        self.s.out("later")
        self.assertIsNone(self.b.request(empty)["result"])
        self.assertIsNotNone(self.s.claim(("later",), owner="b"))

    def test_broken_response_pipe_and_exact_retry(self):
        req = {"op":"out","request_id":uuid4().hex,"fields":["lost-response"]}
        p = subprocess.Popen([EXE, str(self.path)], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        assert p.stdout is not None and p.stdin is not None
        p.stdout.close()
        p.stdin.write(json.dumps(req).encode())
        p.stdin.close()
        p.wait(timeout=30)
        # No response can be delivered. A committed request must be recoverable.
        retry = self.b.request(req)
        self.assertTrue(retry["replayed"])
        self.assertEqual(len(self.s.read(("lost-response",))), 1)

    def test_expiry_and_fencing(self):
        r = self.s.out("task")
        first = self.s.claim(("task",), owner="first", ttl_seconds=0.05)
        time.sleep(.12)
        with self.assertRaisesRegex(RuntimeError, "expired"):
            self.s.complete(first)
        with self.assertRaisesRegex(RuntimeError, "expired"):
            self.s.release(first)
        second = self.s.claim(("task",), owner="second", ttl_seconds=60)
        self.assertGreater(second.lease_epoch, first.lease_epoch)
        with self.assertRaisesRegex(RuntimeError, "superseded"):
            self.s.complete(first)
        with self.assertRaises(RuntimeError):
            self.b.request({"op":"release","request_id":uuid4().hex,
                            "claim":{**asdict(second),"owner":"forged"}})
        self.s.release(second)
        third = self.s.claim(("task",), owner="third")
        self.assertGreater(third.lease_epoch, second.lease_epoch)
        self.s.complete(third)
        self.assertEqual(self.s.explain(r.tuple_id)["status"], "complete")

    def test_namespace_and_unknown(self):
        r = self.s.out("secret")
        other = ExperimentalKernelBackend.create(EXE, Path(self.tmp.name) / "other")
        self.assertEqual(other.read(("secret",)), [])
        self.assertEqual(other.explain(r.tuple_id)["status"], "unknown")
        c = self.s.claim(("secret",), owner="agent")
        with self.assertRaisesRegex(RuntimeError, "unknown tuple"):
            other.complete(c)
        self.assertEqual(self.s.explain(r.tuple_id)["status"], "claimed")

    def test_input_bounds(self):
        self.assertEqual(self.s.read(("nothing",), limit=0), [])
        with self.assertRaises(RuntimeError):
            self.b.request({"op":"out","request_id":uuid4().hex,"fields":["x"*70000]})
        with self.assertRaises(RuntimeError):
            self.b.request({"op":"read","pattern":[]})
        with self.assertRaises(RuntimeError):
            self.b.request({"op":"explain","tuple_id":"unknown","at":"oops"})

if __name__ == "__main__":
    unittest.main(verbosity=2)

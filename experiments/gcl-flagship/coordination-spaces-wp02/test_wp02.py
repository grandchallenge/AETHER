"""Native compositional interaction with an independent fixed-point oracle."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os
import tempfile
import unittest
from aether_tuple_facade import ExperimentalKernelBackend, TupleSpace

EXE = os.environ["AETHER_WP01_EXE"]
SCOPE = "DUG-WP04-candidate:1354c0282623417d8be12f0f3ce8fb02b3669e05"
GOAL = "replay-package"

def publish(args):
    path, fields, publisher = args
    backend = ExperimentalKernelBackend(EXE, path)
    r = backend.out(fields, metadata={"publisher": publisher, "source": "fixture:" + publisher})
    return r, os.getpid()

def oracle(records):
    withdrawn = {r.fields[1] for r in records if r.fields[0] == "WITHDRAW"}
    live = [r for r in records if r.tuple_id not in withdrawn]
    demand = {r.fields[1:] for r in live if r.fields[0] == "NEED"}
    present = {r.fields[1:] for r in live if r.fields[0] == "EVIDENCE"}
    contracts = [(r.tuple_id, *r.fields[1:]) for r in live if r.fields[0] == "CONTRACT"]
    possible = set(present)
    while True:
        nxt = possible | {(s,o) for _,s,o,a,b in contracts
                          if (s,a) in possible and (s,b) in possible}
        if nxt == possible:
            break
        possible = nxt
    while True:
        nxt = demand | {(s,x) for _,s,o,a,b in contracts if (s,o) in demand for x in (a,b)}
        if nxt == demand:
            break
        demand = nxt
    return {"demand":demand, "present":present, "possible":possible,
            "route":{(t,s,o) for t,s,o,a,b in contracts if (s,o) in demand
                     and (s,a) in possible and (s,b) in possible},
            "unresolved":demand-present, "unknown":demand-possible,
            "actionable":{(t,s,o) for t,s,o,a,b in contracts if (s,o) in demand-present
                          and (s,a) in present and (s,b) in present}}

class Acceptance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)/"space"
        self.b = ExperimentalKernelBackend.create_semantic(EXE,self.path)
        self.records = []
        self.pids = set()
        self.cuts = []
        self.pool = ProcessPoolExecutor(max_workers=4)

    def tearDown(self):
        self.pool.shutdown()
        self.tmp.cleanup()

    def pub(self, fields, publisher):
        r,pid = self.pool.submit(publish,(str(self.path),fields,publisher)).result()
        self.records.append(r)
        self.pids.add(pid)
        return r

    def batch(self, entries):
        for r,pid in self.pool.map(publish, [(str(self.path),f,p) for f,p in entries]):
            self.records.append(r)
            self.pids.add(pid)

    def check(self):
        report = self.b.semantic_report()
        expected = oracle(self.records)
        values = {k:{tuple(row["values"]) for row in rows} for k,rows in report["relations"].items()}
        self.assertEqual(values, expected)
        cut = report["cut"]
        withdrawn = {r.fields[1] for r in self.records if r.fields[0]=="WITHDRAW"}
        ids = set()
        forbidden = set()
        by_id = {}
        by_id = {}
        for r in self.records:
            e = self.b.explain_at(r.tuple_id, cut)
            self.assertNotEqual(e["status"],"unknown")
            typed = {d["element"] for d in e["events"] if 5 <= d["attribute"] <= 13}
            self.assertTrue(typed)
            by_id.update({n:r for n in typed})
            by_id.update({n:r for n in typed})
            (forbidden if r.tuple_id in withdrawn else ids).update(typed)
        for relation, rows in report["relations"].items():
            for row in rows:
                trace = row["proof"]
                self.assertTrue(trace["tuples"])
                supports = {n for t in trace["tuples"] for n in t["metadata"]["source_datom_ids"]}
                self.assertTrue(supports)
                self.assertTrue(supports <= ids)
                self.assertFalse(supports & forbidden)
                # Independent sufficiency of positive support at this active cut.
                if relation in {"demand","present","possible","route","actionable"}:
                    supported_entities = {by_id[n].tuple_id for n in supports}
                    supporting_records = [r for r in self.records if r.tuple_id in supported_entities]
                    self.assertIn(tuple(row["values"]), oracle(supporting_records)[relation])
                # Independent sufficiency of positive support at this active cut.
                if relation in {"demand","present","possible","route","actionable"}:
                    supported_entities = {by_id[n].tuple_id for n in supports}
                    supporting_records = [r for r in self.records if r.tuple_id in supported_entities]
                    self.assertIn(tuple(row["values"]), oracle(supporting_records)[relation])
        self.cuts.append((cut,values))
        return values

    def goal_routes(self,v):
        return {t for t,s,o in v["route"] if (s,o)==(SCOPE,GOAL)}

    def test_composition_and_retraction(self):
        self.batch([
            (("NEED",SCOPE,GOAL),"requester"),
            (("CONTRACT",SCOPE,"verified-numerical","source-lock","numeric-run"),"numerical-method"),
            (("CONTRACT",SCOPE,GOAL,"verified-numerical","audit"),"packager"),
            (("CONTRACT",SCOPE,GOAL,"independent-replay","audit"),"alternate-packager"),
            (("EVIDENCE",SCOPE,"source-lock"),"source-worker"),
            (("EVIDENCE",SCOPE,"audit"),"audit-worker"),
            (("EVIDENCE","wrong-revision","numeric-run"),"wrong-scope"),
            (("NEED",SCOPE,"cycle-a"),"cycle-requester"),
            (("CONTRACT",SCOPE,"cycle-a","cycle-b","cycle-b"),"cycle-one"),
            (("CONTRACT",SCOPE,"cycle-b","cycle-a","cycle-a"),"cycle-two"),
        ])
        primary=next(r for r in self.records if r.metadata["publisher"]=="packager")
        alt=next(r for r in self.records if r.metadata["publisher"]=="alternate-packager")
        v=self.check()
        self.assertIn((SCOPE,GOAL),v["unknown"])
        self.assertNotIn((SCOPE,"cycle-a"),v["possible"])
        self.assertIn((SCOPE,"numeric-run"),v["demand"])
        late=self.pub(("EVIDENCE",SCOPE,"numeric-run"),"late-numerical-worker")
        v=self.check()
        self.assertEqual(self.goal_routes(v),{primary.tuple_id})
        self.assertIn((SCOPE,GOAL),v["possible"])
        self.assertIn((SCOPE,GOAL),v["unresolved"])
        self.assertNotIn((SCOPE,GOAL),v["present"])
        self.assertNotIn((primary.tuple_id,SCOPE,GOAL),v["actionable"])
        backup=self.pub(("EVIDENCE",SCOPE,"independent-replay"),"late-independent-worker")
        v=self.check()
        self.assertEqual(self.goal_routes(v),{primary.tuple_id,alt.tuple_id})
        self.assertIn((alt.tuple_id,SCOPE,GOAL),v["actionable"])
        self.pub(("WITHDRAW",late.tuple_id),"counterfactual-retraction-one")
        v=self.check()
        self.assertEqual(self.goal_routes(v),{alt.tuple_id})
        self.pub(("WITHDRAW",backup.tuple_id),"counterfactual-retraction-two")
        v=self.check()
        self.assertFalse(self.goal_routes(v))
        self.assertIn((SCOPE,GOAL),v["unknown"])
        restore=self.pub(("EVIDENCE",SCOPE,"numeric-run"),"restored-new-evidence")
        self.assertNotEqual(restore.tuple_id,late.tuple_id)
        v=self.check()
        self.assertEqual(self.goal_routes(v),{primary.tuple_id})
        self.pub(("EVIDENCE",SCOPE,"verified-numerical"),"fixture-executed-numerical")
        v=self.check()
        self.assertIn((primary.tuple_id,SCOPE,GOAL),v["actionable"])
        self.pub(("EVIDENCE",SCOPE,GOAL),"fixture-result")
        v=self.check()
        self.assertIn((SCOPE,GOAL),v["present"])
        self.assertNotIn((SCOPE,GOAL),v["unresolved"])
        self.assertGreaterEqual(len(self.pids),2)
        for cut,expected in self.cuts:
            old=self.b.semantic_report(cut)
            actual={k:{tuple(r["values"]) for r in rows} for k,rows in old["relations"].items()}
            self.assertEqual(expected,actual)
        print(f"verified {len(self.cuts)} cuts, {len(self.records)} publications, {len(self.pids)} publisher processes")

    def test_mode_cannot_change_existing_schema(self):
        plain=ExperimentalKernelBackend.create(EXE,Path(self.tmp.name)/"plain")
        plain.out(("ordinary",))
        with self.assertRaisesRegex(RuntimeError,"not enabled"):
            plain.semantic_report()
        (plain.directory/"semantic-mode").write_text("wp02-v1\n")
        with self.assertRaisesRegex(RuntimeError,"incompatible active schema"):
            plain.semantic_report()
        (plain.directory/"semantic-mode").unlink()
        self.assertEqual(len(plain.read(("ordinary",))),1)

    def test_mode_cannot_change_existing_schema(self):
        plain=ExperimentalKernelBackend.create(EXE,Path(self.tmp.name)/"plain")
        plain.out(("ordinary",))
        with self.assertRaisesRegex(RuntimeError,"not enabled"):
            plain.semantic_report()
        (plain.directory/"semantic-mode").write_text("wp02-v1\n")
        with self.assertRaisesRegex(RuntimeError,"incompatible active schema"):
            plain.semantic_report()
        (plain.directory/"semantic-mode").unlink()
        self.assertEqual(len(plain.read(("ordinary",))),1)

    def test_invalid_inputs_and_ordinary_completion_not_evidence(self):
        s=TupleSpace(self.b)
        with self.assertRaises(RuntimeError):
            s.out("NEED",SCOPE,GOAL)
        with self.assertRaises(RuntimeError):
            s.out("CONTRACT",SCOPE,GOAL,"one",metadata={"publisher":"a","source":"fixture"})
        with self.assertRaises(RuntimeError):
            s.out("WITHDRAW","bogus:1",metadata={"publisher":"a","source":"fixture"})
        self.pub(("NEED",SCOPE,GOAL),"requester")
        c=s.claim(("NEED",None,None),owner="worker")
        s.complete(c,result={"assertion":"done"})
        v=self.check()
        self.assertIn((SCOPE,GOAL),v["unresolved"])
        self.assertNotIn((SCOPE,GOAL),v["present"])
        with self.assertRaises(RuntimeError):
            self.b.semantic_report(self.cuts[-1][0]-1)

if __name__=="__main__":
    unittest.main(verbosity=2)

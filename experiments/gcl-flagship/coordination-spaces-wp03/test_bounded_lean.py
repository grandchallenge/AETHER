import pathlib
import unittest
from bounded_lean import HEADER,TAIL,check_body,verify

EVIDENCE=pathlib.Path(__file__).with_name("solo-role-evidence")
class CompilerQualification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s=(EVIDENCE/"Result.lean").read_text()
        assert s.startswith("import Lean\n"+HEADER) and s.endswith(TAIL)
        cls.body=s[len("import Lean\n"+HEADER):-len(TAIL)]
    def test_original_body_and_wrong_direction(self):
        self.assertIn("?_ ",self.body.replace("?_⟩","?_ ⟩"))
        r=verify(self.body)
        print(r,flush=True)
        self.assertTrue(r["pass"])
    def test_guard(self):
        for body in ("by\n  sorry","by\n  run_tac x","by\n  exact IO.foo",
                     "by\n  exact h\n#eval 1","by\n  exact h\n  axiom h",
                     "by\n  exact ?x","by\n  exact Nat.unknown",
                     "by\n  exact h /- x -/"):
            with self.subTest(body=body),self.assertRaises(ValueError):
                check_body(body)
if __name__=="__main__":unittest.main(verbosity=2)

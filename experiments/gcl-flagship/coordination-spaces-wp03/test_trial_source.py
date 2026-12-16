import pathlib
import unittest
from trial_source import SourcePacket

P=pathlib.Path(pathlib.Path("/home/jim/gcl-wp03-trial-source-20261216-pointer").read_text().strip())
class SourceAccess(unittest.TestCase):
    def test_frozen_packet(self):
        s=SourcePacket(P)
        self.assertEqual(len(s.index()),38)
        self.assertTrue(s.search("Rankin"))
        n="p0004-frozen-statement.lean"
        parts=[]; offset=0
        while offset is not None:
            r=s.read(n,offset,120); parts.append(r["text"]); offset=r["next_offset"]
        self.assertEqual("".join(parts),(P/n).read_text())
        self.assertIn("Erdos4For","".join(parts))
    def test_reject_unlisted_and_overlimit(self):
        s=SourcePacket(P)
        for n in ("../aether-wp03-api-key","/home/jim/.config/gcl/aether-wp03-api-key","manifest.json"):
            with self.assertRaises(ValueError):s.read(n)
        with self.assertRaises(ValueError):s.read("cohort-projection.json",0,2401)
        with self.assertRaises(ValueError):s.search("",8)
if __name__=="__main__":unittest.main(verbosity=2)

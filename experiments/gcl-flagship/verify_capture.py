"""Recompute the retrospective journal from retained public PR records, offline."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
records = json.loads((ROOT / "csm-pr-capture.json").read_text())
assert {r["number"] for r in records} == {4066, 4067, 4084, 4085}
assert len(records) == 4
events = []
for r in records:
    n = r["number"]
    assert r["created_at"] < r["merged_at"]
    assert r["html_url"] == f"https://github.com/grandchallenge/MATH-PROGRAMME/pull/{n}"
    for key in ("head_sha", "merge_commit_sha"):
        assert len(r[key]) == 40 and all(c in "0123456789abcdef" for c in r[key])
    assert all(f"#{m}" in r["body"] for m in r["references"])
    digest = hashlib.sha256(json.dumps(r, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    events.append((r["created_at"], 0, n, "open", 0, digest))
    events.extend((r["created_at"], 1, n, "ref", m, digest) for m in r["references"])
    events.append((r["merged_at"], 2, n, "merged", 0, digest))
events.sort()
expected = "".join(f"{t}\t{n}\t{k}\t{m}\t{d}\n" for t, _, n, k, m, d in events)
assert expected == (ROOT / "csm-events.tsv").read_text()
print("PASS: four captured public PR records; 12 event rows; record digests and selected references match")

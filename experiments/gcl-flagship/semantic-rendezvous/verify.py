"""Frozen source projection, counterfactual cuts and exact witness comparison."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
rows = json.loads((HERE / "cohort.json").read_text())
for row in rows:
    body = json.dumps(row["source"], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    assert hashlib.sha256(body).hexdigest() == row["source_sha256"]
    assert row["source"]["body"] and row["source"]["html_url"]
cases = [
    ("actual", False, False, False),
    ("withdraw", True, False, False),
    ("restricted-public", False, True, False),
    ("physical-omission", True, False, False),
    ("restricted-permitted", False, True, True),
    ("restored", False, False, False),
]
blocks = []
expected = []
for name, omit, restricted, permit in cases:
    blocks.append(f"case\t{name}\t{int(permit)}\n")
    for row in rows:
        i = row["id"]
        if i == 101 and omit:
            continue
        for a, v in enumerate([row["role"], row["capability"], row["kind"], "yes"], 1):
            blocks.append(f'{i*10+a}\t{i}\t{a}\t{v}\t{row["source"]["html_url"]}\t{row["source_sha256"]}\t{int(i==101 and restricted)}\n')
    blocks.append("end\n")
    pairs = [(3, 102), (4, 103)]
    if not omit and (not restricted or permit):
        pairs.insert(0, (1, 101))
    for n, o in pairs:
        support = ",".join(str(i*10+a) for i in (n,o) for a in range(1,5))
        expected.append(f"{name}\trendezvous_candidate\t{n}\t{o}\t{support}")
expected_bytes = ("\n".join(expected)+"\n").encode()
binary = sys.argv[1]
outputs = {}
for mode in ("native", "direct"):
    outputs[mode] = subprocess.check_output([binary, mode], input="".join(blocks).encode())
    assert outputs[mode] == expected_bytes, (mode, outputs[mode].decode(), expected_bytes.decode())
assert outputs["native"] == outputs["direct"]
print(outputs["native"].decode(), end="")
print("PASS: 6 scenarios, 15 candidate rows, exact visible witnesses, matched direct equality")
print("sha256:", hashlib.sha256(expected_bytes).hexdigest())

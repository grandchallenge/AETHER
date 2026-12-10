# WP01 — kernel-backed experimental tuple space

[Contract](CONTRACT.md) | [Acceptance tests](test_wp01.py) | [Observed replay](acceptance.log)

This tranche connects the existing Python TupleSpace facade to a Rust example process using the actual AETHER SqliteKernelService. Python serializes requests and reconstructs records; it does not resolve tuples or claims. The Rust adapter registers a fixed typed schema, resolves current or historical tuples via native Datalog, returns native proof traces, matches finite JSON fields and validates experimental lease transitions under a per-space OS file lock. Each mutation and its replayable request receipt share one exact-cut, schema-bound atomic journal append. Completion creates a new tuple; it does not delete the original.

Replay from repository root:

```sh
cargo build --locked -p aether_api --example experimental_tuple_space
export AETHER_WP01_EXE="$PWD/target/debug/examples/experimental_tuple_space"
PYTHONPATH=python python3 experiments/gcl-flagship/coordination-spaces-wp01/test_wp01.py
PYTHONPATH=python python3 -m unittest discover -s python/tests -p test_tuple_facade.py
```

If using a shared Cargo target, set AETHER_WP01_EXE to the actual executable. On CHAD WSL, seven new executable acceptance tests and three existing facade tests passed. Twelve independent worker requests contended for one tuple and exactly one acquired it. Twelve concurrent publications persisted with unique identities. A closed response pipe prevented receipt delivery; the identical request recovered the committed result without duplicate publication. Expired, superseded and altered claims failed; release/reclaim advanced the epoch; historical state and provenance survived restart. Cross-space discovery and completion failed closed, and malformed/oversized requests were rejected.

Example (PYTHONPATH=python):

```python
from aether_tuple_facade import TupleSpace, ExperimentalKernelBackend
backend = ExperimentalKernelBackend.create(executable, new_private_directory)
space = TupleSpace(backend)
record = space.out("NEED", "proof", payload={"goal": "bounded replay"})
claim = space.claim(("NEED", None), owner="worker", ttl_seconds=60)
if claim:
    space.complete(claim, result={"artifact": "experimental-only"})
print(space.explain(record.tuple_id))
```

UnknownOutcome retains the exact request body for explicit recovery. Replayed receipts are historical; they do not renew claims or authorize external effects. The example is same-host, cooperative, trusted-user only, with a trusted wall clock and finite leases. It is not a security boundary against other processes with write access to the directory, a distributed transaction protocol, a production HTTP backend, an agent scheduler, a replacement for native GitHub/CONTROL custody or a demonstration of organizational benefit. Directory isolation is not mixed-policy qualification. Timing is not a performance gate; actual LLM budget enforcement remains unresolved. No WP02 activation follows from local success.

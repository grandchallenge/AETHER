# WP02 — semantic interaction and composition

[Contract](CONTRACT.md) | [Acceptance tests](test_wp02.py) | [Observed acceptance](acceptance.log)

WP01 is protected at a153a347991548134f52be66435a91eab92bbacd; admitted scoped tree matches its candidate and required gates passed. Human Steward directed next WP under approved Council conditions. INTELLECT #145 remains subject to native review. Non-operative WP02 candidate only.

An opt-in fresh experimental schema projects NEED, EVIDENCE, CONTRACT and WITHDRAW into typed native datoms atomically with the WP01 tuple and receipt. Python remains transport. Native Datalog computes recursive demands, asserted evidence, possible outputs through conjunctive contracts, supported final-contract routes, unresolved demands, unknown possibilities and immediately actionable contracts with directly present inputs. Exact scope strings must agree. Native traces accompany answers. Old WP01 spaces retain schema; switching mode after activation is rejected.

## Executed functional qualification

Motivating source: actual DUG WP04 candidate [#4117](https://github.com/grandchallenge/MATH-PROGRAMME/pull/4117), head 1354c0282623417d8be12f0f3ce8fb02b3669e05, confirmed open/unmerged. Source revision is a scope anchor, not evidence of actual DUG completion. Four OS worker processes published 17 fixture records in the principal test. They received individual prepared contracts/records without partner identities. The harness orchestrated arrival; workers did not discover the content or execute research.

| Cut | Available routes to replay-package | Actual result present? |
|---|---|---|
| Initial | None; wrong-revision evidence does not qualify | No |
| First late evidence | Primary two-contract route | No |
| Second late evidence | Primary and alternative | No |
| First evidence withdrawn | Alternative only | No |
| Second evidence withdrawn | None | No |
| First evidence republished, new identity | Primary restored | No |
| Intermediate result asserted | Primary final contract immediately actionable | No |
| Goal result asserted | Goal present, no longer unresolved | Yes, fixture assertion only |

All seven relations at each observed cut agreed with a separately implemented finite fixed-point oracle. All eight cuts replayed the same answers. Native positive traces referenced only active published semantic datoms; support records sufficed to rederive positive answers in the oracle. Absence/negation are assessed against the exact full cut, not established by a positive proof trace alone. Unsupported cycles did not create evidence. Additional cases rejected malformed/unknown withdrawals, ordinary completion masquerading as evidence, partial-batch historical cuts and incompatible schema mode switches.

Three WP02 tests, seven native WP01 tests and three legacy facade tests passed on CHAD. Clippy with warnings denied passed. Initial build timed out during recompilation; first smoke query exposed incorrect attribute ordering, fixed before acceptance with startup validation of attribute names/IDs. No external dependencies, new model workers, service, permissions or purchases.

## Replay

```sh
cargo build --locked -p aether_api --example experimental_tuple_space
export AETHER_WP01_EXE="$PWD/target/debug/examples/experimental_tuple_space"
PYTHONPATH=python python3 experiments/gcl-flagship/coordination-spaces-wp02/test_wp02.py
PYTHONPATH=python python3 experiments/gcl-flagship/coordination-spaces-wp01/test_wp01.py
PYTHONPATH=python python3 -m unittest discover -s python/tests -p test_tuple_facade.py
cargo clippy --locked -p aether_api --example experimental_tuple_space -- -D warnings
```

Use actual shared target executable path if applicable. Python client:

```python
from aether_tuple_facade import ExperimentalKernelBackend, TupleSpace
backend = ExperimentalKernelBackend.create_semantic(executable, new_private_directory)
space = TupleSpace(backend)
space.out("NEED", "revision-A", "result",
          metadata={"publisher": "requester", "source": "fixture:goal"})
space.out("CONTRACT", "revision-A", "result", "input-a", "input-b",
          metadata={"publisher": "method-worker", "source": "fixture:contract"})
# Other processes can publish matching EVIDENCE tuples.
print(backend.semantic_report())
```

## Residual boundary

Functional contract qualification, not an organization or economy experiment. Possibility is finite positive closure from asserted evidence and contracts, not truth, completed work, validation, unique independent proof paths or authority. Demands conservatively explore all prerequisite branches, not minimal plans. Distinct final contract identities are represented; native explanation supplies a witness, not exhaustive proof enumeration. Separately asserted evidence has no implicit dependency on hypothetical contracts; if its actual justification is invalidated, explicit withdrawal is required. No automatic discovery of evidence dependencies or publisher authentication. A cooperating trusted local publisher may withdraw an existing publication; no live rights change. As in WP01, no hostile multi-tenant, distributed consensus or clock guarantee. Reports recompute relations; no incremental cost claim. No WP03 launch: freeze a genuine nontrivial shared task, strong three-arm controls and enforceable model/tool budgets first. Protected admission and Council archival review remain separate.

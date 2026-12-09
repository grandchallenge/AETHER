# SR03 — collective action on real numerical research data

**Disposition: collective action feasible; AETHER economic gate fails.** Parent #176, founder redo of #188. The earlier SR02 outcome is preserved. This experiment tests actual coordinated numerical actions, not language-model research productivity.

Frozen executable/protocol: d5492c2 (full SHA in parent issue comment 7546661170). Inputs: DUG WP04 candidate #4117 (1354c0282623417d8be12f0f3ce8fb02b3669e05), original normalization and real PGLib IEEE118/300 cases; hashes verified by imported source. Constructed log-cosh loss and envelope, no operational grid claim.

Four real local worker processes executed independent proposal tasks and independent shard validation tasks. The coordinator combines candidate flow increments, but only authorizes a group when all four source-bound shard certificates match current requirements and total measured gain is positive. The same native DSL and same-format direct indexed Rust comparator both derive feasible groups; final numerical checks independently verify gain, all constraints and local box bounds before accepting actions. This is centralized selection over local evidence, not decentralized consensus or privacy.

## Results

18 trajectories: two actual cases, three fixed seeds, three policies, twelve epochs each. 216 epochs per build; 216 proposal/validation batches, 864 proposal tasks, 864 initial validator tasks and 54 refresh tasks per build. Each collective arm committed 38 actions/groups, five multi-worker groups; best joint immediate gain beat best feasible singleton on five of its 72 decision epochs. All 72 paired native/direct choices, feasible sets, witness digests and objective trajectories match exactly. Zero invalid commits and zero stale admissions across all arms. 18 revision changes per arm; all stale evaluations exclude the old certificates; only the changed shard is refreshed. The frozen epoch schedule repeatedly changes shard 3, not arbitrary shard changes. Some stale evaluations may already have had no feasible candidates; do not infer 18 otherwise-admissible stale commits. No temporal journal mutation or actual authority revocation.

| Mean relative reduction of initial objective | Singleton | Direct joint | AETHER joint |
|---|---:|---:|---:|
| IEEE118 | 67.0456% | 65.5314% | 65.5314% |
| IEEE300 | 70.2484% | 72.2417% | 72.2417% |

Joint coordination beats the singleton terminal gain in 2/6 paired cases, ties 3/6, loses 1/6. Myopic joint selection is not a global dynamic optimum. Feasibility gate passes; joint action has actual value in some paths, not universal benefit.

| Measured ratio (native / direct, median of six pairs) | Debug | Optimized release |
|---|---:|---:|
| End-to-end worker + coordination wall time | 1.47593 | 1.09394 |
| Coordinator wall time including process startup | 3.17025 | 1.49633 |

The optimized-build sensitivity replay was requested after debug result inspection, without changing code, seeds or acceptance criteria. Both optimized and debug arms reproduce every numerical trajectory exactly. No 20% end-to-end saving; no local architecture advantage. Results are very short single-host runs; timing noise, process startup, common trusted numerical adjudicator, fixed schema and explicit candidate enumeration limit conclusions. Neither arm uses actual GitHub network traffic; the direct comparator is the relevant strong implementation alternative, not measured GitHub latency. The same 47,491,110 serialized payload bytes per collective arm are estimated from pickle payloads, not physical wire traffic. Coordinator input and output bytes agree across arms. Preparation, source acquisition, rule authoring and maintenance costs are not comprehensively metered; build times are retained separately. No independent provider execution or scientific certification.

## Reproduction

Use NumPy 1.26.4, OPENBLAS_NUM_THREADS=1, the two original hash-pinned case files (not redistributed here), and:
```sh
cargo build --locked --release -p aether_explain --example gcl_collective_workload
OPENBLAS_NUM_THREADS=1 python3 experiments/gcl-flagship/collective-workload/run.py /path/to/pinned-data target/release/examples/gcl_collective_workload
```
Timing and OS PIDs vary, numerical and semantic trajectories should agree. Both result JSON files retained. Rust Clippy with warnings denied passed.

## Decision

Do not integrate AETHER on this evidence. Its general semantic machinery correctly coordinates a consequential collective action workload, but direct conjunction is sufficient for this fixed contract. No need to repeat the same design at greater scale. A separate study would need a materially changing relational contract (not merely values), genuine demand-driven exchange and amortized acquisition/maintenance compared with an equally capable direct coordinator. No automatic successor or claim of LLM collaboration. No live dispatch, service, queue, permissions or authority change. Same-author bounded review: exact numerical check and proof set replay PASS; adversarial stale requirement check PASS within frozen scope; independent attestation absent. Protected admission of this experimental evidence remains subject to existing gates.

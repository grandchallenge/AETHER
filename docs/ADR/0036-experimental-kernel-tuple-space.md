# ADR 0036 — Isolated experimental kernel-backed tuple interaction

Status: candidate WP01 evidence under Council GI-COUNCIL-AETHER-COORDINATION-SPACES-001 and the Human Steward's explicit conditional authorization. No Article IX authority change.

Decision: reuse the existing native SqliteKernelService through a bounded, serialized example-process interface. A per-directory cooperative file lock serializes the replay/transition/admit transaction, with native exact-cut admission as the commit boundary. Keep Python as transport; use native schema, Datalog resolution, proof tracing and journal; use Rust only for pattern matching and local lease checks. No new production service, crates, routing, scheduler or external storage. Preserve the ordinary in-memory backend for the control arm. Do not implement a production HTTP writer or mutate native assignment/lease state.

Alternatives rejected: Python shadow resolver; new daemon; coupling the experiment to live FABRIC or GitHub execution authority. These add duplicated semantics, deployment or custody obligations before empirical need. The adapter is deliberately a narrow experiment, not a general authorization mechanism.

See [contract and acceptance evidence](../../experiments/gcl-flagship/coordination-spaces-wp01/README.md). Limitations: trusted same-user local process boundary, cooperative lock, wall-clock expiry sampled within serialized operation, no hostile filesystem or clock guarantee, no distributed/mixed-policy qualification. WP02 gated on review/admission and bounded next contract; WP03 remains conditional on enforceable budgets and an actual common research challenge.

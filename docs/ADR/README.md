# ADR

Architecture decision records for AETHER should live in this directory.

Seed documents already captured at the repository root:

- `IMPLEMENTATION_DECISION.md`
- `REPO_LAYOUT.md`
- `INTERFACES.md`

As implementation work proceeds, promote durable decisions into numbered ADR documents here.

The durable parts of `IMPLEMENTATION_DECISION.md` are now represented in the
numbered ADR set as the repository has matured. The root document remains as
historical context, but the numbered ADRs are the maintained architecture
record.

## Numbering

Use zero-padded ascending numbers:

- `0001-...`
- `0002-...`

The first formal ADR in this repository is:

- `docs/ADR/0001-authority-partitions-and-federated-cuts.md`

The current numbered ADR set is:

- `docs/ADR/0001-authority-partitions-and-federated-cuts.md`
- `docs/ADR/0002-governed-incident-blackboard-is-demo-packaging.md`
- `docs/ADR/0003-rust-is-mainline-kernel-language.md`
- `docs/ADR/0004-aether-dsl-is-canonical-semantics-surface.md`
- `docs/ADR/0005-recursion-compiles-through-scc-and-semi-naive-execution.md`
- `docs/ADR/0006-go-is-a-shell-not-the-core-runtime.md`
- `docs/ADR/0007-sidecars-remain-subordinate-to-semantic-control.md`
- `docs/ADR/0008-ai-support-resolution-desk-is-reference-app-packaging.md`
- `docs/ADR/0009-service-v2-namespaces-and-postgres-journal.md`
- `docs/ADR/0010-policy-scoped-semantic-snapshots.md`
- `docs/ADR/0011-execution-receipts-and-trace-handles.md`
- `docs/ADR/0012-namespace-schema-and-append-admission.md`
- `docs/ADR/0013-immutable-release-evidence-and-claim-computation.md`
- `docs/ADR/0014-beta-transport-security.md`
- `docs/ADR/0015-namespace-and-partition-concurrency-isolation.md`
- `docs/ADR/0016-capability-negotiated-api-migration.md`
- `docs/ADR/0017-exact-operational-evidence-verdicts.md`
- `docs/ADR/0018-fail-closed-service-resource-controls.md`
- `docs/ADR/0019-responsibility-crates-and-executable-plans.md`
- `docs/ADR/0020-canonical-package-and-candidate-bound-release-subjects.md`
- `docs/ADR/0021-shared-service-capacity-qualification.md`
- `docs/ADR/0022-product-and-qualification-tooling-identities-are-independent.md`
- `docs/ADR/0023-explicit-empty-inputs-in-frozen-pilot-adapter.md`
- `docs/ADR/0024-bounded-probabilistic-reflex-boundary.md`

- `docs/ADR/0025-e3b-source-bound-reference-observation-is-not-authorization.md`

- `docs/ADR/0026-e3b-source-auth-generation-probe-is-not-control-authorization.md`

- `docs/ADR/0028-e3b-source-attempt-start-linearization-is-model-only.md`

- `docs/ADR/0029-e3b-source-owner-lock-order.md`

- [0030: Licensed console dependency and bounded alpha acceptance](0030-licensed-console-dependency-and-alpha-acceptance.md)

- [0031: Portable frozen operator surface](0031-portable-frozen-operator-surface.md)

- `docs/ADR/0032-c3-first-lane-negative-control.md`

- `docs/ADR/0033-e3b-actual-source-worker-boundary.md`

- `docs/ADR/0034-e3b-namespace-lifecycle-and-consumptive-transaction.md`
- [0035: Federated Institutional Intelligence](0035-federated-institutional-intelligence.md)

- [0036: Isolated experimental kernel-backed tuple interaction](0036-experimental-kernel-tuple-space.md)

- [0037: Experimental semantic tuple composition](0037-experimental-semantic-tuple-composition.md)

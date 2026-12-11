# STATUS

WP02 protected at 19ae6591b85150eb4617e556868b4ac63c8e6402. [WP03 preflight](../experiments/gcl-flagship/coordination-spaces-wp03/README.md) checks 12 real DUG paths and 321 commits; live three-arm trial held on enforceable execution budget and solo discrimination. No autonomous-organization result.


WP01 merged at a153a347991548134f52be66435a91eab92bbacd, with required protected checks passed and scoped implementation readback. [WP02](../experiments/gcl-flagship/coordination-spaces-wp02/README.md) candidate passes three local semantic acceptance tests plus ten existing tests; no agent-discovery or economic claim. Council archival PR #145 remains subject to native review.


The [WP01 experimental tuple-space candidate](../experiments/gcl-flagship/coordination-spaces-wp01/README.md) passes seven local native acceptance tests and three existing facade tests. No production integration or organizational-value claim. Protected admission remains distinct.


## GCL institutional reference user (2026-12-05)

The Founder has designated GCL itself as AETHER’s next flagship ([#176](https://github.com/grandchallenge/AETHER/issues/176)). The first non-operative research shadow replays four actual public CSM research/publication PRs through the Rust resolver, DSL compiler, recursive runtime and explainer. All twelve retrospective event cuts agree with an independent graph-traversal comparator; all twelve historical replays reproduce. The [experiment and evidence](../experiments/gcl-flagship/README.md) describe the exact source, assumptions and limits. This does not change the controlled-alpha release, GitHub workflow custody, INTELLECT authority, or FABRIC activation boundary.

The Founder approved [Federated Institutional Intelligence](ADR/0035-federated-institutional-intelligence.md) on 2026-12-05. PR #178 merged at `b803abba2798fee84aeeff29ce480c62ea983f88`, retaining contemporaneous HC-001 observation and isolated real-service candidate evidence (24 datoms, three proof handles recovered after restart). INTELLECT #144 remains pending native nonauthor approval; the protected cross-system replay and matched institutional-utility experiment remain open. No operational deployment or demonstrated cost advantage is claimed.

First matched exact-evidence binding comparison [EB01](../experiments/gcl-flagship/evidence-binding/README.md) agrees on all 174 answer/support rows. The same-language diagnostic rejects a local cost advantage for simple identity lookup; native checks remain native. No institutional adoption gate evaluated.

[KR01](../experiments/gcl-flagship/knowledge-reuse/README.md) verifies retained recursive obligation reachability and explanations on six protected HC-001 cuts, but does not establish a cost advantage over direct retained lookup. Native graph caching remains a strong comparator; the next focus is profiling closure/materialization and shared semantic reuse.

[KR02](../experiments/gcl-flagship/incremental-knowledge/README.md) passes the internal demand-scoped optimization gate (52.5% reduction against full native computation), retains valid witnesses under withdrawal and restoration, but remains 24.0% costlier than direct retained lookup. No operational adoption claim.

[FR01](../experiments/gcl-flagship/federated-reasoning/README.md) verifies scoped heterogeneous source joins and explanation support; both local cost gates fail. Direct shared reasoning remains the stronger local comparator. No adoption claim.

Fresh 2026-10-20 cargo-audit found nine inherited vulnerabilities after the Go
license repair. The successor pins quinn-proto 0.11.18, rustls 0.23.46 and its
rustls-webpki dependency without changing API major versions. The local
repaired scan has zero vulnerabilities and one retained yanked-version
warning. Hosted qualification remains pending. See [the advisory repair
record](evidence/ALPHA_ADVISORY_REPAIR_2026-10-20.md).

Portable Windows operator packaging and readable task inputs are implemented
under ADR 0031. The frozen questions, cases, comparator and scoring are
unchanged. Extracted-package rehearsal, protected qualification and actual
human observations remain required. See
[OPERATOR_ALPHA.md](OPERATOR_ALPHA.md).

## Operator alpha acceptance (2026-10-20)

The current delivery contract is [Reproducible operator
alpha](ALPHA_MILESTONE.md). Its baseline is protected main
`c7ade9370da97a7aade4e4fdd893bcc7991c43b7`. CI passed there; Supply Chain
failed an expired unknown-license exception. ADR 0030 records the licensed
dependency repair. Hosted validation of the repair and new package
qualification remain pending. Historical readiness passes do exist, including
`31285674407` for `dd92467d`; they do not qualify this baseline. Older
candidate narratives below remain historical records. The original checkout
and its personal-console work are preserved separately. The operator
comparison remains incomplete and live FABRIC remains blocked.

## AETHER/FABRIC E3/F1 resource-selection extraction (F1C protected; F1D pending, 2026-10-06)

Issue #94 binds the first proposed real FABRIC extraction to protected E2 merge
`fce5095cfd0db8766ae0c7d5e80c091b41284862`.

The protected specification is
`docs/ARCHITECTURE/AETHER_FABRIC_E3_F1_RESOURCE_SELECTION.md`. Its protected
specification milestone is `1ccce8756f7e79fe16753f2c8b3da182addc94c5`.

Completeness review identified and repaired four material ambiguities before
F1A implementation: the closed E1 `1.0` envelope cannot silently acquire E3
fields; placement precedes and therefore cannot mint `mechanical_attempt_id`;
the live reference path is the existing anonymous local blocking-worker pool,
not an identityful multi-resource scheduler; and replay must bind the exact
selector implementation as well as its policy artifact. ADR 0025 records the
corrected boundary.

The tranche remains split into E3A (shadow implementation-equivalence evidence)
and E3B (separately governed live routing/cutover). E3A does not authorize E3B.
No FABRIC queue, dispatch, execution, semantic, replica, or policy authority is
activated by the protected specification.

### F1A protected implementation

Protected merge `24589252ca5584c1ac4385f8fd57b9c680eebbf3` adds a typed Rust `aether_fabric` contract crate and a
read-only projection of the current `aether_http::BoundedBlockingExecutor`.

Protected F1A surfaces:

- negotiated `aether-fabric/1.1` records for `PlacementConstraintSet`,
  `ControlStateWitness`, `ResourceSnapshot`, `PlacementSelected`, and
  `PlacementUnavailable`;
- exact E1-envelope digest binding and narrowing validation;
- duplicate-key-rejecting deterministic JSON canonicalization
  (`gcl-cjson-set-v1`);
- snapshot freshness, exact-decision-time non-authoritative control-state,
  policy, selector-implementation and length-framed decision-input digest rules;
- stable live resource-pool identity `aether-local-blocking-pool`;
- `HttpKernelState::fabric_reference_pool_snapshot`, which observes semaphore
  counters without acquiring a permit or changing queue/semantic state;
- `HttpKernelState::fabric_reference_pool_admissible`, a read-only predicate
  over the exact E1 envelope, E3 constraint, control witness, and current pool
  snapshot;
- hostile tests covering authority widening, capability relaxation, stale
  snapshots, revoked control state, protocol downgrade, and pre-attempt
  `mechanical_attempt_id` rejection.

F1A is protected contract/reference evidence only. No FABRIC placement decision is on the live
routing path. The next bounded successor is F1B, a pure deterministic selector; E3B live cutover remains unauthorized.

### F1B protected deterministic selector

Protected F1B merge `04393c83eebe00ef7b24b5efcd767ffbdbc3b3d3` adds a pure selector in `crates/aether_fabric/src/selector.rs` and an exact
policy artifact at `schemas/aether_fabric/e3/f1b_selector_policy.json`. It filters
resources only through F1A `reference_resource_admissible`, then ranks eligible
resources by lower queue depth, greater available admission capacity, and stable
resource ID. Identical exact inputs replay to the same logical placement decision.

F1B remains completely non-operative: it is not wired into `aether_http`, does
not acquire permits or queue work, does not create `RouteRealized` attempts, and
does not authorize live FABRIC routing.

### F1C hostile/replay evidence protected

F1C adds tests only. It attacks exact replay/idempotency, canonical-equivalent
snapshot ordering, stale or digest-tampered snapshots, revoked/superseded exact-time
control witnesses, and replay-identity changes under snapshot, control-revision, or
selector-implementation changes. No selector behavior or live path is changed.

Exact F1C source head `2ac11f579e9862c0d1da74674b05decd7b658bb4` was protected by merge `c21aebe269a83fe729c226189f6643de7f6fc1da`. The next bounded
successor is F1D non-operative shadow integration beside the AETHER reference selector.
F1E differential equivalence and E3B live routing/cutover remain unauthorized.

## AETHER/FABRIC E2 executable conformance harness (protected, 2026-10-06)

Issue #92 / PR #93 delivered the E2 reference conformance harness authorized by
protected E1 merge `a5198dc1acb9b31508773ff1617127338677e0a5`. The protected
E2 merge is `fce5095cfd0db8766ae0c7d5e80c091b41284862`.

The protected E2 tranche provides:
- Draft 2020-12 validation for all six E1 schemas;
- executable replay of the declared valid/invalid E1 fixtures;
- a gap-free V01-V51 evidence registry;
- positive and hostile D1-D5 reference traces;
- fail-closed checks for exact-attempt hidden commit, half-binding, revocation,
  retry identity, envelope widening, exact-byte scope digests, version/capability
  incompatibility, telemetry admission causality, replica promotion validation,
  physical-locality collapse, GHOS admission, and identity-strata collapse.

This is harness evidence only. It does not activate FABRIC, extract runtime
responsibility, amend Article IX, change AETHER semantic authority, activate
POL/AETHER-Learn, change GHOS controller admission, deploy production state, or
promote claims.

## AETHER/Jev bounded reflex boundary (protected WP00, 2026-09-19)

Issue #89 delivered `AETHER-REFLEX-WP00` through PR #90 at protected-main
commit `6f5f598e761fa410571488debdb64a59273c33d5`. The non-authoritative
`aether_reflex` Rust crate binds every decision to an exact AETHER cut,
validates the complete probability distribution against a versioned decision
schema, and applies a digest-bound deterministic gate that keeps confidence
separate from authority. ADR 0024 records the accepted boundary.

The decisive invariant is:

```text
confidence != authority
```

A high-confidence result without explicit choice authority yields
`escalate`, not `act`. A low-confidence or low-margin result yields
`deliberate`. Decision receipts carry `authority_effect: none` by type.

This tranche is deliberately below the current remediation freeze. It does not
add a Jev network client, change service execution, append authoritative facts,
activate AETHER-POL/AETHER-Learn, grant capabilities, or widen the controlled
single-node alpha claim. Jev is the intended first provider adapter after a
separate integration tranche is admitted.

## Operator pilot executable correction

Operator-01 stopped during setup at protected revision `159cf930ae9130060f16d9fbc2608ad8a4069fae`: the pilot generated an inline empty schema rejected by the parser. No answers or timing were collected. Issue #81 tracks the correction; #79 retains the stopped attempt. The correction emits a multiline schema, executes all six frozen cases in a Rust example test included in workspace tests, and rejects checkout bytes that differ from their committed identities. Protection and a separately identified new session remain required before collecting operator evidence.

## GCL ecosystem admission (2026-08-08)

Repository custody moved from `fyremael/AETHER` to
`grandchallenge/AETHER` without changing repository ID `1184906615` or the
protected `main` candidate `62272646689b726bdb54bd94b86f42efc812f618`.
The recent Orbital work remains separately preserved in draft PR #53 at
`a4b513bdb63b65a29463656d56bfbec035882401`; it is not part of `main`.

The bounded admission profile is protected through `gcl-standards` PR #33 as
a high-risk provider with no claim-promotion authority and a fail-closed
`controlled_alpha` policy. Repository-controls PR #54 and release-identity PR
#57 are also protected. Live `main` remains under classic branch protection;
the provider ruleset, immutable release-tag ruleset, shared conformance checks,
and their exact post-migration readback are not yet effective.

The `GCL-AETHER-CONFORMANCE-001` migration adds CODEOWNERS, the shared policy
and action-security checks, an exact governed-profile source, and ruleset-aware
fail-closed verification. Classic protection remains required throughout the
transition and may be removed only after the replacement readback is complete
and equivalent or stricter. No prerelease or promotion record is authorized,
the live INTELLECT/GCL bridge remains on hold, and controlled alpha remains the
active label. The exact admission and AETHER #51 pilot evidence is recorded in
[`docs/evidence/AETHER_GCL_ECOSYSTEM_ADMISSION_2026-08-08.md`](evidence/AETHER_GCL_ECOSYSTEM_ADMISSION_2026-08-08.md).

## Release-control reset (2026-07-21)

Release control now separates immutable product/package identity from immutable
qualification-tooling identity. PR CI is cancelable and affected-scope.
Protected-main CI derives the exact push range and runs the full OS/MSRV,
Postgres, container, pilot package, and admin/operator product matrix unless
every changed path is an explicitly enumerated qualification-tooling file or
documentation path. Manual dispatch, missing/zero push ancestry, new paths,
and changes to the CI scoping architecture itself fail closed to the full
matrix. The protected check names remain `Required CI gate` and `Required
Supply Chain gate`.

Release Readiness starts with deterministic preflight for dependencies,
schemas, subject cardinality, prerequisite projections, package digest,
capacity acceptance, and synthetic assemble/verifier contracts. Generic
quality evidence is projected from exact-SHA prerequisite outcomes and
independently requeried; package-bound operational qualification still runs.
Hosted qualification run `30176613797` passed on its first attempt for product
`4e5dd1e0144299b356b6292f275f18f304f49f5f` using protected tooling
`b7a9daccd239b7c5a028f3f344309628a19bf54d`. The independent verifier
reported `passed` with no blockers, package digest
`075a019716ccc86f8829d1aec7a044d23ec6b479673ac5dc148711c30435f1ac`,
and evidence-bundle digest
`646da8acc671c30fecb04ed36b657b63e417876c9f2faa49e745147b1977c301`.
The fail-closed main-routing change was then validated by protected-main CI
run `30182860543`, Supply Chain run `30182860551`, and Pages run
`30182860552`, all green on attempt 1 at
`eec7236086d96766916b326359e76083c8338291`.

## Python alternate-runner lifecycle repair (2026-07-27)

The Python HTTP client integration fixture no longer starts the service through
`cargo run` with an unread output pipe. It performs a bounded build first,
launches the reported service executable directly, writes service output to a
file-backed temporary log, and guarantees terminate/kill/wait/close cleanup
from both failed class setup and normal teardown. This removes the path where a
Cargo lock could exhaust the 90-second readiness deadline and a live
`stdout.read()` could then wait indefinitely for EOF.

Lifecycle regression tests cover graceful termination and forced-kill cleanup.
The repaired fixture passed from a fresh Cargo target after 251.9 seconds,
crossing the former 90-second failure boundary without leaking a process or
file handle. The complete alternate runner passed 125 tests under Python
development warnings, and the pytest surface passed the same 125 tests.

## Current state

The repository has advanced from a pure specification bundle to a functioning
single-node semantic kernel. Its active claim is deliberately contained while
the July 2026 audit findings are remediated:

> Controlled single-node alpha with a real Rust semantic kernel, limited to one
> visibility domain, trusted appenders, and explicitly supported deployment
> boundaries.

In plain terms: AETHER can now journal facts, replay exact cuts, derive
recursive truths, explain them, and serve them through authenticated boundaries
without asking the user to imagine the kernel into existence.

The repository now also carries a governed incident blackboard demo pack that
repackages those existing proof surfaces in plain product language for
design-partner conversations. That packaging layer is documentation and demo
work, not a new kernel-semantic claim.

The commercialization layer now also carries an AI support resolution desk app
pack as the flagship ML-facing end-user application. That pack reuses the
current pilot, sidecar, replay, and explanation surfaces to make AETHER
legible in a buyer-relevant support workflow before broader platform language.

Post-v1 hardening work is now also underway as an internal-first QA program:
persona-based sweeps, disclosure guidance, stronger defect intake, and
scheduled non-blocking hardening automation now exist to hunt admin,
operator, boundary, and front-door failures before they are promoted into
blocking release gates.

That QA layer now also includes a repeatable perturbation-and-capacity sweep
that composes the persona pass, fresh performance bundles, drift checks, and
larger release-mode stress workloads into one saved planning artifact for
single-node scale discussions.

That scaling lane now also has a first-class live sizing system: typed
capacity curves, concrete `S`/`M`/`L`/`XL` node classes, a recurring capacity
bundle, and a scheduled GitHub tracker issue for headroom and ceiling drift.

The unrestricted kernel acceptance slice remains substantial, but the
policy-aware portion of v1 closure is reopened. The reproduced defects and
binding repair sequence are recorded in
`docs/COMPREHENSIVE_AUDIT_2026-07-09.md` and
`docs/REMEDIATION_PROGRAMME.md`. `docs/V1_CLOSEOUT.md` and the semantic
compliance matrix now carry that reopened boundary explicitly.

Remediation execution has completed the local R1 semantic repair, R2 proof
identity repair, and R3 transactional append-admission repair: normalized
`PolicyScope`, cut-then-project scoped replay, dependency-closure
certification, scoped program compilation, typed scoped runtime bundles, a
central service evaluation path, federated/sidecar projection, and
projection-local evaluation keys are implemented. The compatibility evaluator
now also accepts source datoms and a source rule program and scopes both before
replay, compilation, negation, aggregation, or closure; it no longer filters an
unrestricted result. Service evaluations emit deterministic execution receipts
and persisted opaque trace handles backed by bounded in-memory or SQLite
execution stores. Equivalent executions reuse the same tuple handle instead of
growing trace storage; execution and expired-handle retention are both bounded.
Resolution rechecks namespace
and current policy, supports digest-checked replay, survives restart and
backup/restore, and binds federated source cuts, epochs, prefix digests, and
source execution IDs. Rust, HTTP, reports, Go, Python, the TUI, demos, and
notebooks use handles; bare tuple explanation returns
`409 ambiguous_tuple_reference`. The external mixed-policy and durable-proof
claims remain contained until the later immutable-evidence and operational
qualification phases bind these local results to an exact candidate.

Namespace writes now pass one canonical active schema before journal commit.
In-memory, SQLite, and Postgres compare schema identity and exact journal cut
atomically with batch append and durable receipt creation. Existing prefixes
are sealed as certified baselines or visible quarantines; schema activation
contends with append on the same cut. Partition leaders issue the receipt and
followers preserve and verify its exact identity. Schema discovery/admin,
dry-run, receipt, structured-error, Go, and Python surfaces are implemented.

R4's immutable evidence layer is also implemented locally. Versioned envelope,
bundle, waiver, release-subject, promotion-record, and gate-policy contracts now separate release requirements
from observations. A standard-library runner captures clean commit/tree/ref,
workflow/run/job, exact commands, inputs, attempts, outputs, and expiry; the
verifier re-hashes every byte and recomputes a deterministic verdict.
The commercial ledger is policy-only and rejects authored outcomes. A reusable
exact-candidate workflow now consumes the successful exact-SHA Supply Chain
package after Release Readiness has downloaded, digest-checked, and tested
those exact bytes. Eighteen candidate-bound subjects are assembled only after
operational readiness, including customer-workflow evidence. The workflow
emits a SHA/run/attempt-named bundle and delegates verification to a dependent
job. Official verification now requires signed package provenance plus live
producer and prerequisite run/job outcomes and redownloaded artifact bytes; a
numeric run declaration, declared host, or correctly named file is
insufficient. The qualification and generated promotion-record path are
implemented locally. A prior independent adversarial review found no remaining
P0/P1 defects in the then-visible evidence path, but hosted qualification later
exposed that the capacity producer measured one service per worker and capped
node-class recommendations with an unscaled calibration-host plateau. Local
validation was green before hosted qualification. PR #28 has since merged and
protected candidate `11380eed81d0690717637a6926ae0087547205c2` passed exact-SHA
CI, Supply Chain, Pages, and Capacity Planning. Release Readiness run
`29625522886` failed the unchanged service performance gate because its first
durable coordination restart stalled while subsequent passes remained stable.
No official bundle or passed verdict was emitted. Phase-level, all-pass restart
instrumentation and ten fresh native Windows processes localized `99.67%` of
first-observed restart time to separately committed execution-trace
persistence; replay and recursive execution remained millisecond-scale. The
hash-bound diagnostic record and bounded batch-persistence follow-up are in
`docs/RESTART_LATENCY_INVESTIGATION.md`. Atomic SQLite batch persistence is now
implemented with rollback and restart coverage; ten fresh local processes cut
first-observed mean restart latency from `3,347.816 ms` to `30.579 ms`.
The derived execution catalog now uses the established journal WAL and
`synchronous=NORMAL` posture plus derived-store-specific suppression of
last-connection checkpointing. The latest ten-process run bounded first
persistence to `7.239 ms` and service close to `1.198 ms`; five local exact
baseline/current comparisons passed the unchanged gate. Backup/restore coverage
now proves the database/WAL/SHM snapshot boundary. PR #29 merged, and protected
candidate `083833634c174ce04f4a7329b78bcdcdb241024d` passed exact-SHA CI,
Supply Chain, Pages, and Capacity Planning. Release Readiness run `29642281070`
then exposed an in-repo host-policy mismatch: every latency and drift threshold
passed, but the beta gate rejected its pinned `github-windows-latest` evidence
because the policy named only `dev-chad-windows-native`. No official bundle or
passed verdict was emitted. The policy now explicitly permits those two
Windows evidence hosts while continuing to reject every other host and
preserving same-host drift comparisons. A policy-integrity gate pins every
required drift and latency surface and rejects missing, duplicate, malformed,
non-finite, or status-weakened entries; failed readiness runs also retain their
primary failure in a partial immutable manifest. A new protected candidate must
pass the complete sequence. This does not widen the controlled-alpha claim.

Protected successor `d0bb67d0388db6305865f83648e766e3786e0f69`
passed exact-SHA CI, Supply Chain, Pages, the repaired shared-service Capacity
Planning gate, protected approval, and complete Windows operational readiness.
Release Readiness run `29863838006` then failed closed before bundle assembly
because the non-waivable Python boundary invokes pytest while the reusable
evidence workflow had not declared pytest as a release dependency. No official
bundle or dependent verdict exists. The immutable coordinates and disposition
are in `docs/evidence/RELEASE_READINESS_D0BB67D.md`. The focused repair pins
the test runner and retains exact gate diagnostics before an explicit fail
barrier; a new protected candidate is required. The external claim remains
controlled alpha.

Protected successor `7c9a0763627e9c11f88ad72520116ddd8e15ac71`
then passed exact-SHA CI, Supply Chain, Pages, the shared-service Capacity
gate, protected approval, complete Windows operational readiness, exact gate
capture and all 18-subject bundle assembly. Release Readiness run
`29881660086` failed in its dependent verifier because it compared the
readiness caller's exact run/attempt binding to the reusable producer's full
workflow envelope. No dependent verdict was uploaded, so the producer's
internal `computed_verdict: passed` is diagnostic only and cannot promote.
The immutable coordinates and disposition are in
`docs/evidence/RELEASE_READINESS_7C9A076.md`. The focused repair preserves full
producer validation while comparing the readiness binding to the exact
run/attempt projection; a new protected candidate is required. The external
claim remains controlled alpha.

R5.1-R5.6 are now implemented locally. The service has strict dependency and
package gates, verified transport modes, independent namespace admission,
capability-negotiated clients, exact operational verdict automation, and
fail-closed resource controls. Request/document/rule/runtime/result/rate limits,
queue timeout semantics, finite execution retention, audit backpressure, and
typed no-partial-mutation failures are published in
`docs/RESOURCE_CONTROL_CONTRACT.md`. Hosted exact-candidate runs, ingress
isolation evidence, real TLS-Postgres evidence, and independent bundle
verification remain required; the public claim therefore remains controlled
alpha.

R6 responsibility recovery is also implemented locally. Service semantics,
HTTP/deployment, sidecars, partitions/federation, performance, and pilot proof
packs now live in dedicated crates; `aether_api` is a compatibility facade.
`aether_plan` owns a versioned executable schedule with delta, aggregate, and
provenance nodes, and runtime consumes it fail-closed. The ownership contract,
measurements, and dependency gate are in `docs/ARCHITECTURE_BOUNDARIES.md`.

R7 hosting controls are now explicit rather than assumed. CI and Supply Chain
publish stable aggregate check names, Actions is constrained to full-SHA
GitHub/allowlisted actions (including nested composite dependencies), and a
read-only verifier compares the live branch, Actions, security, and environment
settings with `.github/repository-controls.json`. Commercial beta remains
blocked until protected `main`, protected release approval, every required
bundle subject, exact-SHA Pages, and independent bundle verification all pass.

Completed:

- Rust workspace root created
- canonical Rust crates added under `crates/`
- Go and Python boundary directories created
- schema, storage, resolver, compiler, and runtime substrate implemented as an initial vertical slice
- durable SQLite journal implemented behind the `Journal` boundary with restart-safe replay coverage
- source datom provenance threaded through resolution and derivation
- first recursive tuple explainer implemented
- execution-scoped proof manifests, receipts, opaque trace handles, durable
  SQLite resolution, authorization re-checks, and optional replay verification implemented
- canonical namespace schema revisions, cut-bound activation, whole-batch
  admission, durable append receipts, idempotent retries, history baseline
  certification/quarantine, and leader/follower receipt verification implemented
- immutable candidate evidence schemas, deterministic gate capture/bundling,
  fail-closed offline verification, negative tamper/drift coverage, a policy-only
  commercial ledger, and reusable exact-candidate workflow implemented locally
- bounded request bodies, documents, rules, runtime iterations, derived tuples,
  pages, rates, global workers, per-namespace queues, audit writes, and execution
  retention implemented with structured audited failures and explicit
  cancel-before-start/complete-after-start semantics
- responsibility crates for service core, HTTP, sidecars, partitions, pilot
  proof packs, and performance, with compatibility re-exports and a versioned
  executable-plan/runtime boundary
- whole-document DSL parser implemented for the current canonical v1 surface: schema, attribute classes, facts, repeated queries, explain directives, temporal views, and policy annotations
- `Current` and `AsOf` query execution implemented
- policy annotations wired through state, document, explanation, report, federation, and sidecar paths as pre-replay/pre-compilation semantic scope; immutable release qualification remains pending
- authenticated HTTP tokens now bind maximum semantic policy visibility, with request policy contexts only allowed to narrow that bound
- policy context is carried through explain, history, audit, and report surfaces; local projection-equivalence, hidden retract, negation, recursion, aggregation, metadata, sequence, and SQLite parity tests now pass, with Postgres/performance/exact-candidate evidence still pending
- strict v1 operation/class validation implemented across scalar, set, and sequence attributes, with anchored `InsertAfter` semantics and deterministic replay for `SequenceRGA`
- semi-naive delta execution implemented for recursive SCC evaluation
- executable stratified negation implemented for stratified programs
- bounded aggregation implemented for non-recursive grouped head-term `count`, `sum`, `min`, and `max` rules, including multiple aggregate terms per head; this now covers the v1 bounded-aggregation requirement
- first coordination acceptance slice implemented for readiness, claims, leases, lease heartbeats, execution outcomes, and stale-result rejection
- in-memory kernel service implemented in `aether_api`
- minimal HTTP JSON kernel service implemented over `aether_api`
- kernel service generalized over in-memory and durable journal backends
- coordination pilot contract frozen in restart-safe service and HTTP tests
- bearer-token authentication and endpoint scope enforcement implemented on the pilot HTTP path
- auditable request logging implemented on the pilot HTTP path, including semantic cut/query/tuple context and persisted JSONL output
- operator-grade coordination report artifacts implemented in markdown and JSON for the pilot workload
- release-mode performance report example, Criterion benchmarks, and ignored stress workloads added for early performance tracking
- live console dashboard added for real-time and collected instrument views over the performance suite
- machine-readable performance baseline capture and point-in-time drift reporting implemented for the pilot path
- host-aware benchmark catalog implemented with typed host snapshots, tracked host manifests, suite-specific accepted baselines, timestamped run bundles, and matrix summaries across the native dev host, WSL, and GitHub runner surfaces
- release and launch validation now resolve baselines by suite plus host id, with `core_kernel` and `service_in_process` remaining the accepted regression gates on the canonical Windows dev host while HTTP and replicated-partition suites remain measured but observational
- authenticated HTTP restart-cycle drills added to preserve semantic answers and persisted audit context across repeated service restarts
- ignored release-mode soak and misuse drills added for the authenticated pilot HTTP path
- a one-command pilot launch validation pack added to produce the current report, drift, soak, and stress evidence set
- artifact and vector sidecar federation implemented in `aether_api`, including journal-tail-anchored registration, journal-exact `AsOf` visibility, external artifact references, vector search, semantic fact projection with provenance, and SQLite-backed durability for the durable kernel service
- scheduled/manual GitHub Actions automation added for the pilot launch-validation and drift artifact pack
- launch validation and drift promotion completed into a required mainline CI gate
- packaged durable pilot-service bundles implemented with config-backed startup, package-local rotation tooling, restart/replay benchmark coverage, and secret-file/env/command token resolution
- service-status, auth-reload, and config-backed token/principal identity surfaces implemented for the hardened pilot boundary
- packaged backup and restore helpers implemented for the Windows pilot bundle,
  with fail-closed quiescence confirmation and endpoint checks, clean-target
  enforcement, a validated versioned snapshot contract, IPv4/IPv6 wildcard
  probes, snapshot/export of journal, WAL/SHM companions, sidecar catalog,
  execution metadata, audit log, config, and token files, and a restored-handle
  replay check in the hardening drill
- scheduled/manual extended-operability workflow added for soak, package build, and launch-validation evidence beyond the standard release gate
- first real Go operator shell implemented against the HTTP API with typed client coverage
- pilot-focused Go operator TUI implemented as the live cockpit for health, coordination state, audit entries, history, tuple proof traces, service status, and coordination diffs
- broader typed Python SDK surface implemented against the HTTP API with fixture builders and live integration coverage
- Colab notebook lane now boots the authenticated pilot boundary with notebook-local token, namespace, SQLite storage, service status, and audit context instead of the older unauthenticated in-memory HTTP example
- A Colab CLI runtime lane now executes exact detached candidates in disposable CPU sessions, retrieves hash-bound diagnostic artifacts, and explicitly releases the VM. Its outputs remain diagnostic-only and subordinate to protected Windows qualification.
- semantic compliance matrix added to map `SPEC.md` sections `1-11` to implementation and acceptance evidence, with policy-aware closure now explicitly reopened
- formal v1 closeout record retained as the historical acceptance record, with its policy-aware and release-claim portions reopened pending the remediation gates
- partition IDs, partition-qualified cuts, and federated-cut types implemented in the semantic model
- single-process partition-aware in-memory service implemented for exact per-partition append/history/state reads plus explicit federated-history reads
- imported-fact federation implemented over explicit partition cuts, including provenance-bearing extensional facts that carry source partition/cut context into derived tuples
- federated document execution, explain traces, and markdown report generation implemented on top of the partition-aware in-memory service
- SQLite-backed partition-aware service implemented for durable per-partition replay and restart-safe federated imported-fact / explain / report execution
- single-host leader/follower replicated authority partitions implemented as an operable manual-failover prototype with leader epochs, follower replay, restart-safe metadata reload, stale-epoch fencing, explicit leader/lag/degraded replica status, divergent-prefix rejection, HTTP status surfaces, and federated HTTP routes
- AETHER Service v2 groundwork implemented as a service-plane widening over the Rust kernel: `X-Aether-Namespace` request isolation, namespace-bound bearer tokens, namespace-bearing audit/status surfaces, legacy pilot config compatibility, tagged v2 SQLite/Postgres storage config, and a Postgres journal backend behind the existing `Journal` contract
- coordination delta reports implemented in JSON and markdown for cut-to-cut operator comparisons, including policy-related trace-metadata redaction instead of hard failure; these are not yet execution-scoped proof handles
- federated run/report HTTP surfaces implemented for the replicated prototype, with imported-cut provenance carried into explain and report artifacts
- lightweight exact-response reuse implemented for repeated replicated federated run/report requests, invalidated on append and promotion
- structured release-readiness QA suite implemented with a dedicated runner, Pages preview build, package build, and uploaded workflow artifacts for manual/tagged release preparation
- documentation portal, architecture guide, developer workflow guide, operator guide, glossary, and documentation standards now exist
- GitHub Pages publishing pipeline added for the documentation portal and generated Rust API reference
- unit tests added across the Rust core crates
- `cargo fmt --all --check`, `cargo clippy --workspace --all-targets -- -D warnings`, and `cargo test` verified on Windows and WSL
- GitHub CI added for Ubuntu and Windows
- repository front-door docs, contribution guidance, and worked examples now exist
- a governed incident blackboard commercialization document, runnable demo, and front-door docs/site packaging now exist as the canonical adjacent-next design-partner exemplar over the current pilot proof
- an AI support resolution desk commercialization document, runnable demo, site page, and Colab notebook now exist as the flagship ML-facing working app pack over the current pilot proof
- an M6 operating-proof Colab notebook now exists for status, coordination reports, cut diffs, tuple proof traces, audit intent, and benchmark trend artifacts
- a post-v1 QA hardening program now exists with a governing rubric, responsible-disclosure policy, stronger issue templates, a repeatable persona sweep runner, and a scheduled/manual non-blocking hardening workflow
- the scheduled hardening workflow now also publishes promotion metrics, updates a standing GitHub tracker issue, and can open a promotion PR when the next pack satisfies the documented streak threshold
- release-readiness now emits an explicit hardening gate-state summary that separates blocking packs from diagnostic packs and reports the latest pass/fail/skipped evidence
- admin and operator hardening packs are now promoted into blocking CI/release-readiness gates after five downloaded scheduled QA Hardening metrics artifacts showed consecutive `passed` statuses, exceeding the configured three-run threshold
- a tracked commercial release readiness ledger separates design-partner alpha, commercial beta, and GA; its active target is now controlled design-partner alpha, and authored ledger state is not accepted as proof of beta readiness
- release-readiness now also emits a Service v2 operability proof artifact with a direct SQLite namespace restart/replay drill, Postgres availability status, CI container-smoke coverage, current-run package backup/restore-through-restart proof, and admin/operator promotion status
- release-readiness now emits a versioned rollback record that ties the packaged bundle, package-local backup/restore proof, restart/replay evidence, packaged upgrade/rollback playbook, and Postgres export/restore boundary into one release artifact
- release-readiness now emits a customer workflow acceptance artifact that runs the AI support resolution desk demo and checks the buyer-facing workflow markers
- release-readiness now emits a performance beta gate artifact that enforces
  explicit approved-Windows-host thresholds for gated same-host drift,
  restart/replay, in-process report latency, and pilot HTTP read paths
- release-readiness emits a security/key lifecycle artifact that verifies package token rotation, token-command/auth-reload tests, secret-manager documentation, and an honestly named package file/checksum manifest
- strict CycloneDX 1.5 Rust, Go, and assembled-package SBOM generation now
  covers lockfiles, package URLs, hashes, licenses, dependency graphs, and every
  packaged file; pinned cargo-audit, govulncheck, Trivy, Gitleaks, CodeQL,
  provenance/SBOM attestations, immutable Actions/images, and Dependabot are
  wired into the Supply Chain workflow, pending a successful hosted exact-SHA run
- Postgres now defaults to forced `verify_full` TLS, supports explicit
  `verify_ca`, CA bundles and optional mTLS identity, and permits plaintext only
  through an explicit literal-loopback development mode; the HTTP config rejects
  non-loopback plaintext unless it declares a trusted `https://` ingress boundary
- non-secret service status exposes transport mode, trust-root posture, CA count,
  and client-certificate presence without database URLs, certificate/key paths,
  or key material; the exact-digest local Postgres fixtures pass trusted CA,
  hostname mismatch, explicit `verify_ca`, untrusted/expired certificate, no-
  downgrade, mTLS, and two-CA rotation tests, while the hosted exact-SHA run is
  still pending
- namespace services now live behind independent per-namespace handles and all
  synchronous kernel/storage work uses a bounded blocking executor; saturation
  returns structured `503 namespace_busy` with `Retry-After`, same-namespace
  order remains deterministic, and initialization is single-handle
- replicated authority partitions now lock independently, while audit uses a
  bounded in-memory FIFO plus a bounded single-writer queue with visible
  backpressure instead of holding the in-memory audit lock across slow I/O
- the HTTP boundary now publishes capability-negotiated trace-handle, schema-ref,
  append-receipt, and structured-error contracts; typed Rust helpers plus Go,
  Python, TUI, CLI report commands, and notebook preflights prevent silent
  fallback, while audit telemetry makes legacy tuple endpoints and omitted
  schema refs visible
- Capacity Planning now downloads matrix artifacts into their declared root,
  asserts the complete input layout, and always uploads a hashed inventory;
  Pages embeds and verifies the exact deployed source SHA/version; performance
  drift retains all five predeclared samples and no longer retries red into green
- the existing beta-candidate runner remains available for diagnostics, but it does not qualify a commercial beta until R4 replaces authored/path-based readiness with exact-candidate immutable evidence
- the commercial readiness ledger now targets controlled design-partner alpha; commercial beta is blocked by six non-waivable remediation gates, and GA remains blocked by its separate release, support/security, distribution, and distributed-truth gates
- a repeatable perturbation sweep now exists to run the persona pass, full-stack benchmark snapshot, host-aware drift checks, deeper ignored stress workloads, and single-node capacity projections in one artifact pack
- a typed capacity-planning layer now exists over perturbation and matrix evidence, with measured board/closure/replay/concurrency ladders, concrete hardware-class guidance, explicit scale-out triggers, and a scheduled GitHub tracker workflow
- a lightweight performance trend index now exists over saved run bundles and tracked accepted baselines so latest/prior/baseline context is visible without manually opening every benchmark artifact

Still open:

- protected candidate `5e4f95a50792a7a301598abc34f6fd23e32bb91d`
  passed exact-SHA CI, Supply Chain, Pages, and Capacity Planning, but Release
  Readiness run `29678877127` failed because the canonical-package staging
  parent directory did not exist. The immutable blocker is recorded in
  `docs/evidence/RELEASE_READINESS_5E4F95A.md`; this candidate cannot promote.
  Its focused staging repair merged before candidate `2a26228a3b134f12c6be0f0405def043caca4a55`
  was selected
- official exact-candidate qualification of the locally green policy-scoped semantics
- official exact-candidate qualification of durable, non-aliasing trace identity
- a successful official exact-candidate workflow bundle and independently
  downloaded verification; local tooling no longer trusts authored status,
  path existence, declared hosts, or numeric run IDs without GitHub outcomes
- hosted confirmation that the new dependency/package supply-chain workflow,
  CodeQL, secret scanning, attestations, and protected repository controls pass
  for the exact candidate SHA
- hosted confirmation that the verified-TLS Postgres matrix passes for the exact
  candidate and that the supported ingress prevents direct backend reachability
- a new protected candidate whose exact-SHA CI, Supply Chain, Pages, Capacity
  Planning, and Release Readiness runs all pass; candidate
  `5e4f95a50792a7a301598abc34f6fd23e32bb91d` passed the hosted performance-beta
  and restart/replay latency gates but remains permanently failed because its
  readiness run could not stage the canonical package; candidate
  `2a26228a3b134f12c6be0f0405def043caca4a55` passed CI, Supply Chain, Pages,
  Capacity Planning, canonical-package staging, and the performance-beta gate
  but remains permanently failed because its packaged backup/restore harness
  omitted the required quiesced-service acknowledgement and its Service v2
  collector still checked an obsolete Postgres CI marker set
- candidate `64797af68261bc72618487e47f8f44fae3a11d28` passed exact-SHA CI,
  Supply Chain, Pages, Capacity Planning, canonical-package staging and the
  complete Windows operational-readiness suite. Release Readiness run
  `29691266971` then failed closed before bundle assembly because the M-class
  capacity envelope recommended 16 mixed operators against the unchanged
  minimum of 32. The old raw 32-worker point used 32 separate services and
  therefore could not qualify the supported one-service boundary. The
  immutable coordinates and disposition are recorded in
  `docs/evidence/RELEASE_READINESS_64797AF.md`; this candidate cannot promote
- candidate `d0bb67d0388db6305865f83648e766e3786e0f69` passed exact-SHA CI,
  Supply Chain, Pages, the repaired shared-service Capacity gate, protected
  approval and complete Windows operational readiness. Release Readiness run
  `29863838006` then failed the non-waivable Python boundary before bundle
  assembly because the evidence workflow did not declare its pytest runner.
  No official bundle or dependent verdict exists; the immutable coordinates
  and disposition are in `docs/evidence/RELEASE_READINESS_D0BB67D.md`
- candidate `7c9a0763627e9c11f88ad72520116ddd8e15ac71` passed exact-SHA CI,
  Supply Chain, Pages, Capacity, protected approval, complete operational
  readiness and 18-subject bundle production. Release Readiness run
  `29881660086` failed in the dependent verifier because caller run/attempt
  identity was incorrectly compared with the producer's full workflow
  envelope. No dependent verdict exists; the immutable coordinates and
  disposition are in `docs/evidence/RELEASE_READINESS_7C9A076.md`
- post-v1 DSL ergonomics and document modularity beyond the current canonical surface
- production hardening for the optional Postgres journal deployment path beyond current parity/concurrency coverage
- production-hardened kernel service integrations beyond the current minimal HTTP boundary
- mature Go/Python client ecosystems beyond the current first real boundary clients
- persistent benchmark dashboards and long-lived trend storage beyond the current run bundles, matrix summaries, trend index, perturbation artifacts, and uploaded workflow artifacts

## AETHER/FABRIC E3B live-control readiness protected

Issue #110 governs the separate E3B live-control boundary. E3B-R was reviewed
on exact source head `209ec0cbfa49af8bb3827650f2c1f2b7640253d1` and protected
as `04659f96b0010e7d88e13fb6c8c26c6e8654f0ac`.

The protected readiness implementation adds:

- a pure `PlacementSelected -> RouteRealized` bridge that mints
  `mechanical_attempt_id` only at realization;
- a mandatory fresh realization-time control-state/resource recheck, so
  revocation, supersession, expiry, stale snapshots, unavailable selected
  resources, and forged placement bindings fail before realization;
- deterministic realization-request idempotency and distinct retry identities;
- `FabricRoutingMode::ReferenceOnly` as the default;
- an explicit `CandidateReadiness` mode that produces realization evidence
  without acquiring a blocking permit, queueing work, or changing semantic
  state;
- no live-FABRIC routing mode.

The protected HTTP execution path still does not carry runtime
`MechanicalEnvelopeAuthorized`, `PlacementConstraintSet`,
`ControlStateWitness`, or `PlacementSelected` records. A safe live cutover
therefore cannot be activated by FABRIC itself: a governed upstream producer of
those control records is an explicit activation dependency.

E3B readiness is not production activation. Article IX/AETHER semantic authority
remains unchanged; a future activation candidate that changes effective
authority would additionally require effective Article XI completion.

## Immediate focus

The pytest dependency and gate-diagnostic repair passed on protected candidate
`7c9a0763627e9c11f88ad72520116ddd8e15ac71`, as did CI, Supply Chain, Pages,
Capacity, operational readiness, exact gate capture and 18-subject bundle
production. Its dependent verifier exposed a caller/producer workflow-binding
type mismatch and uploaded no verdict. The immediate work is the focused
run/attempt projection repair plus cross-run/attempt regression coverage.
After independent review and merge, qualification must restart from a new
protected SHA/tree under `docs/REMEDIATION_PROGRAMME.md`; C5 remains
permanently failed.
Feature broadening across policy, service execution, append, proof identity, or
release claims stays frozen until the relevant repaired contract is green:

- keep the temporary controlled-alpha claim identical across status, roadmap, limitations, commercialization, and site source
- preserve the now-green local R1-R3 semantic, proof-identity, and append-admission contracts while qualifying them through immutable exact-candidate evidence
- run and independently verify the new official exact-candidate bundle; keep its
  beta verdict blocked until every R5 subject is present and verified
- replace self-authored readiness with immutable exact-candidate evidence before restoring any beta language
- keep admin and operator hardening gates blocking, and do not promote user or exec checks until their release-blocking criteria are explicitly accepted
- keep commercial beta and GA blocked until their separate programme gates are backed by current evidence
- continue hardening the single-host replicated authority-partition prototype with longer recovery drills, clearer operator presets, and measured promotion/follower-replay evidence without pretending it is a generalized cluster manager
- continue Service v2 hardening around namespace isolation, Postgres journal parity, container smoke, and design-partner deployment docs while keeping SQLite the package default and sidecars local/journal-subordinated
- add longer-duration scheduled operability evidence beyond the current release and launch gates
- decide how far to widen audit context from the current semantic cut/query/tuple/diff fields into fuller operator intent
- decide which post-v1 ergonomic DSL extensions matter beyond the now-implemented canonical surface
- continue runtime optimization now that the current bounded-aggregation requirement is covered and the replicated federated read path has its first cache
- decide how far to widen imported-fact federation beyond the current provenance-exact single-goal query shape
- let the new perturbation sweep accumulate repeated host evidence so scaling projections become a trend rather than a single run
- use the new capacity tracker to watch for meaningful headroom drift and keep single-node guidance current as the benchmark matrix evolves
- continue building compelling working applications on top of the pilot, starting with ML-relevant support operations and then widening only where the live proof remains honest


## AETHER/FABRIC E3B-C0 authority issuance protected

Issue #113 C0-A through C0-F is protected at `4eb776748b3c70829bd8dca0c1bc48cb6210776f`.

The protected contract:
- inventories all 30 production HTTP operations crossing the bounded blocking
  executor;
- admits 23 read/evaluate/explain operation classes to the first shadow lane;
- excludes seven authoritative mutation classes;
- introduces an AETHER-owned operation-admission/mechanical-authorization
  boundary;
- keeps FABRIC unable to issue/revoke upstream authority;
- defines the envelope-control registry, fresh-witness, replay and TOCTOU laws;
- selects the in-process-only `aether-control-bridge-inproc/1` integrity
  profile for C1/C2;
- records `NO_ARTICLE_IX_AUTHORITY_CHANGE` for the exact C0 design;
- specifies an off-path `aether_control_bridge` C1 implementation handoff.

C0 exact-head review/check/merge/readback is complete. C1 off-path implementation
is protected at `2e959418f8a27dfb72beb8502e2b3ecdf82c6f65`. Ordinary HTTP
shadow integration is now the next eligible C2 tranche but has not started, and
live FABRIC routing remains inactive.

## AETHER/FABRIC E3B-C1 off-path control bridge protected

Issue #117 implements the protected C0 authority-issuance contract in the new
AETHER-owned `aether_control_bridge` crate.

Exact implementation code commit:
`8df42c6cd3afa09df8f99c2b0a55a97d11aa5423`.

The crate contains the closed 23-operation first-lane registry, exact
operation-admission and mechanical-authorization records, canonical
operation/mechanical profile identities, bounded in-memory envelope-control
registry, current-state witness projection, revocation/supersession/expiry
controls, and same-process non-serializable issuer capability.

C1 remains off-path. There is no ordinary HTTP integration, no public production
issuer constructor, no live FABRIC routing switch, no cross-process authority
transport, and no expansion to the seven excluded mutation endpoints.

Local exact-code validation:
- C1 tests: 29/29 plus compile-fail authority doctest;
- E2/F1A Python replay: 16/16;
- full Rust workspace: PASS;
- full workspace clippy with warnings denied: PASS.

C1 exact-head review/check/merge/readback is complete on source head `97c0878d067fcd7cdde978c2d3967c08ead5d006`, protected merge `2e959418f8a27dfb72beb8502e2b3ecdf82c6f65`.

## AETHER/FABRIC E3B-C2 real-HTTP shadow integration â€” protected complete

Issue #120 implements the separately authorized C2 shadow tranche from protected
C1. PR #121 was validly protected at merge `212abc8774f9c9c7e0ce4bea26ebcd4c0dca8c2c`
and supplies ordinary-request C1 issuance plus non-authoritative selector comparison.
Post-merge readback against the pre-existing #120 scope clarification showed that
C2 also requires pure, non-operative realization validation. The bounded repair
adds a fresh control/resource recheck and candidate `RouteRealized` / candidate
mechanical-attempt evidence with `authority_effect = none`, while actual execution
continues exclusively through the existing reference path.

The default remains `FabricRoutingMode::ReferenceOnly`. C2 acquires no
production permit, queue slot, reservation or dispatch; cannot change an HTTP
result; does not widen the seven excluded mutation endpoints; does not define
cross-process authority; and does not authorize `live_fabric` or E3B-A.

Focused local C2 validation is green:
- modified C1/C2 crates type-check;
- golden admitted-history handler evidence passes;
- actual excluded append bypass passes;
- forced excluded-operation rejection passes;
- exact replay idempotency passes.

The #121 protected merge remains valid as the first C2 transition. The bounded
realization repair was reviewed on exact head `a41043c9ee21de725cc841ba3122e931906da6b6`
and protected by PR #122 at merge `6caa2d634bcc6c0592728895334268db77ae2c31`.
Formalist, Adversary and Referee exact-head reviews passed; CI, Supply Chain,
GCL conformance, policy, security and routing checks passed. C2 is therefore
protected complete. The reference path remains authoritative and E3B-A/live
FABRIC routing remain blocked.


## AETHER/FABRIC E3B-C3 differential closure - protected complete

Issue #124 is protected complete from exact source head `adc96dc70fde82e2e108aa2cab9f29d68a516bc5`, merged by PR #125 as `3a1798baeba0e5bc05ab46fde8a2c9d12c48d8ee`. Formalist, Adversary and Referee exact-head reviews passed; CI, Supply Chain and GCL conformance passed; no inline review threads remained. The protected C3 ledger closes exact 23-operation first-lane differential coverage while `ReferenceOnly` remains authoritative and C3 remains non-operative. C4 activation-readiness requires separate governance; E3B-A remains blocked.


## C3-R1 follow-up: evidentiary correction (issue #127)

The earlier C3 23-profile controller closure must NOT be interpreted as
23 successful real HTTP requests. C3-R1 introduces paired reference
outcomes, provenance and loss-aware replay, plus a 23-route authenticated
HTTP matrix. Full all-23 positive-case equivalence remains unproved
pending seeded fixtures for twelve failing domain requests. Do not
advance to C4 on the original C3 receipt alone.

C3-R1 additionally rejects individual equivalence verdicts unless a successful
reference HTTP result and digest are paired; stored labels are independently
recomputed by the coverage checker. Untrusted JSON is not signed authority.


## C3-R2 positive evidence candidate (issue #127)

A seeded positive-case HTTP matrix now exercises all 23 authenticated
handlers against independently initialized reference-only controls.
Twenty-two produce successful HTTP 200 results with paired C3 evidence.
The legacy explain_tuple endpoint returns 409 ambiguous_tuple_reference
on BOTH paths, by an unconditional primary source implementation.
The aggregate deliberately remains NOT CERTIFIED: 23 positive cases
cannot be proved without changing the semantic API or revising the
protected first-lane acceptance definition. C4/E3B-A remain blocked.


## C3-R2 protected terminal readback

PR #129 has been protected merged/read back at
c299e91d08e6dc9ff53afa2241977b6cbd8c3cce from exact head
83fc9b42da2bc60e06e29ebd70c5058d4465e615.
The 23 real authenticated HTTP lane runs 22 successful
reference/shadow pairs and one intentional, exactly matched
legacy explain_tuple 409 denial. The strict all-23-positive
C3 certificate is WITHHELD, not promoted by synthetic equivalence.
Governance issue #130 controls the next legitimate classification
decision; #127 remains open. C4/E3B-A/live FABRIC blocked.


## E3B source-bound observational implementation â€” protected readback

PR #138 was protected merged/read back to main at
`aae5322ec53cc9dd27f3c4025a89ccf2265d29ea` from candidate
`7e5b251dafcf527134787a56e5b8ac278ad29591`, based on
`efe54fbfaf604402a1232f7a85e3f1477264a39c`. The exact candidate's
required CI (including Rust formatting, clippy and full workspace tests),
GCL conformance, Supply Chain and GH-OS routing enforcement passed.
Opt-in `run_document` preview observes actual successful post-policy
reference work with source identity and request, policy and result digests.
The default remains ReferenceOnly. ADR 0025 classifies observations as
NON-OPERATIVE and identifies the missing fresh AETHER control-state witness.
No FABRIC mechanical permit, new routing mode, resource expansion or E3B-A
activation was admitted. Fresh revocation/expiry/reload and cancellation
races and C3 #130 / practical acceptance #133 remain unresolved.

## E3B #140 â€” in-process source-auth epoch diagnostic candidate

Source-owned `HttpAuth::generation` is captured under the actual auth mutex at
real token admission and advanced atomically by the existing validated reload
replacement primitive. An opt-in historical `run_document` observation reports
its admission generation and supports a **read-only non-authorizing** source
snapshot comparison. ADR 0026 documents the scope and TOCTOU limit. This
non-operative subset passed required exact-head CI, GCL, Supply Chain and
GH-OS checks, and PR #141 merged/read back as
`3bbe48d7c361dd7a740def1da4ce56497a2d24ae` from
`1e6f3085f2855ce56694ed5d66a2eaff16af2145`.
The precise verification and withheld authority are recorded in
`handoffs/AETHER-FABRIC/E3B_SOURCE_CURRENT_CONTROL_140_RECEIPT.md`.
`source_revision` remains None: no durable revocable C1/source control-state
witness or consumptive authorization exists. C3 #130, practical #133, and
E3B-A production activation remain separately blocked.

## E3B #143 â€” non-operative atomic-attempt hostile model candidate

The protected #140 HTTP-auth generation diagnostic still confers **no**
mechanical execution authority. A new `#[cfg(test)]` AETHER Rust module models
one-attempt start as an idealized atomic source+control decision, with hostile
revoke/supersede/expiry, auth/policy/control revision, replay, cross-identity,
cancellation and loss cases. A separate real `BoundedBlockingExecutor` test
checks cancellation before worker start and completion after actual start.
ADR 0028 documents explicitly which properties are only simulated and the
unresolved real source/C1 permit issuance and lock-order proof. The exact-head Rust/GCL/Supply Chain/GH-OS checks passed and test-only
implementation PR #144 was protected at `566e7f4743a64d33e4a9ef378f4fa6f66466efc9`.
Receipt: `handoffs/AETHER-FABRIC/E3B_ONE_ATTEMPT_START_143_RECEIPT.md`.
No live FABRIC, C3 #130, #133 or E3B-A change is authorized.

## E3B #146 â€” source-owner lock-order prototype candidate (NOT certified)

ADR 0029 records the actual HTTP auth, status reload, namespace/rate, C1
registry and executor ownership edges. The new test-only
source_owner_prototype module places an actual C1 issuer/registry under a
harness mutex together with explicitly SIMULATED policy, namespace and auth
revisions. C1 revocation/expiry are checked during model start, with
one-attempt, cancellation, restart and poison failure cases. This cannot
authorize or trigger FABRIC work and is awaiting exact-head protected checks.
Live HttpAuth, effective policy, namespace and worker-start locks remain
separate. No #130/#133/E3B-A disposition is modified.

## E3B #148 — real source and worker barrier candidate

C3 #130 is closed through PRs #165/#167. ADR 0033 and cfg(test)
source_owner_actual replace simulated token-default policy and namespace
grant revisions with real HttpAuth, validated reload and actual worker
permits, combining real fixture C1 transitions and pure RouteRealized
identity at deterministic barriers. No semantic work is dispatched.
Full atomic start, namespace lifecycle revision, durable ledger and
trusted clock remain open.

## E3B #148 Tranche 2 — non-operative namespace lifecycle and consumptive transaction contract

ADR 0034 and `#[cfg(test)]` `crates/aether_http/src/source_owner_transaction.rs`
extend `#148` preparation without modifying production routing or authority
(`NO_ARTICLE_IX_AUTHORITY_CHANGE`, `FabricRoutingMode::ReferenceOnly` unchanged).
The suite exercises real `HttpAuth`, `reload_auth_from_config`, request-specific
`bound_policy_context(&principal, requested)`, non-blocking `NamespaceServiceDirectory`
state observation (including real `NamespaceServiceState::Failed`), `RateLimiter`,
`admit_namespace`, `BoundedBlockingExecutor`, fixture `AetherMechanicalAuthorityIssuer`,
and pure `RouteRealizedEvidence` alongside contract fixtures for
`AuthoritativeNamespaceLifecycle`, 3-step RAM-only owner / out-of-lock durable
hash-chained JSONL consumption ledger (Mode A ephemeral + Mode B durable restart),
dual-clock rollback/expiry checks, cancellation vs. post-start completion
linearization, and multi-threaded reload/lifecycle/worker stress. Production
lifecycle APIs, three-phase reload lock migration, unified owner integration,
external signing/time trust, `#133`, and `E3B-A` activation remain withheld.

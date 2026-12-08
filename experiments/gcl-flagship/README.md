# GCL as AETHER's institutional reference user

**AETHER-GCL-FLAGSHIP-001 / issue #176.** Non-operative research shadow. Founder direction 2026-12-05: GCL itself is AETHER's next flagship. GitHub retains actual workflow authority; INTELLECT retains constitutional policy; AETHER owns semantic evaluation in this bounded experiment. No production route, queue, lease, permission, service, or semantic authority changes.

## First real research slice

CSM G2 WP47 and WP48 each produced a research PR and a public exposition PR. Both exposition PRs opened before their source research PR merged. The four records are public MATH-PROGRAMME [#4066](https://github.com/grandchallenge/MATH-PROGRAMME/pull/4066), [#4067](https://github.com/grandchallenge/MATH-PROGRAMME/pull/4067), [#4084](https://github.com/grandchallenge/MATH-PROGRAMME/pull/4084), [#4085](https://github.com/grandchallenge/MATH-PROGRAMME/pull/4085).

The retained JSON contains the public PR body as observed on December 5, creation/merge timestamps, final candidate head and merge identities, and four explicitly selected reference edges. The projection is retrospective: PR bodies and final heads were observed after merging, not at creation. Reference edges are assigned to creation for this modeled replay, not asserted to have been historically observed at those times. The records do not prove original body/head at each earlier timestamp, comprehensive dependency capture, publication availability, custody, eligibility, or certification. References are not normative dependencies. A closed or merged PR is not a certified mathematical result.

The Rust example uses the existing DSL parser, compiler, resolver, recursive fixed-point runtime and explainer. A separate direct graph traversal over the same observed input provides a comparator. Every prefix is checked for exact set equality, including empty sets and removal of pending references after observed merge. Every prefix is also replayed against the full final journal. Positive pending-source derivations must have nonempty, in-cut datom provenance. Source datoms bind the public PR URL and canonical captured-record SHA-256; this is provenance of the retained projection, not a signed GitHub event.

## Reproduce

From repository root:

```sh
python3 experiments/gcl-flagship/verify_capture.py
cargo run --locked -p aether_explain --example gcl_research_shadow
```

Expected result: 12 event cuts, 32 positive derived-row comparisons, 12 historical replays. Two pending-source proofs (4067 -> 4066 and 4085 -> 4084) vanish at their source merge events. The latest cut has six transitive references and no explicitly open referenced source. See replay.log. Local execution on base 4cffcb78d066536970ab36d33771e8dd26b2ef0d plus experiment sources, Rust 1.94.0; initial offline dependency miss recovered using unchanged lockfile. No independent execution attestation.

## Next discriminating test (superseding migration-oriented framing)

The Founder approved [Federated Institutional Intelligence](../../docs/ADR/0035-federated-institutional-intelligence.md) on December 5. Compare GitHub + CONTROL + existing agent procedures against the same infrastructure augmented by AETHER. Prioritize matched context-acquisition and evidence-invalidation questions, not workflow reproduction. Freeze real workload, common evidence cut, rubric, repetitions and total-cost accounting before the cohort. Preserve native authority and keep experimental projection disposable; no new service or scheduler. The evidence below establishes feasibility, not superiority.

## Second tranche: contemporaneous observation through INTELLECT

At 12:51:41.989073–12:51:46.176045 UTC on December 5, the public HC-001 publication candidate MATH-PROGRAMME #4082 (head 980989a3164e6226682615fe0b81f01ac6609ef6) remained open in bookended observations. Its body referenced the actual MATHSOLVE #1456 merge 1cdcfd52339282913b7572faa7a9e42d6ef4e695. The capture contains 27 exact-head checks (19 successful, 8 skipped). This is an observed interval, not an atomic snapshot or an admission or certification decision. Source bodies and checks are public. Capture SHA-256: 62f7b3f9853f6766c19398a52bc3e58673d7362cf87ab7179d76629a848d8404.

Protected INTELLECT 0a8fef7455382585bd6ba20e25e1e5771aca8c2b rejected its first real append against protected AETHER 1415d5f4a326011dea4fd219bc873a456dc122eb: HTTP 400 append_validation_failed (schema provenance intellect-v0 differs from registered intellect_v0); zero journal datoms. Source inspection also found stale receipt/replay decoding. INTELLECT #143 tracks repair; PR #144 exact candidate cc10041a105a8d37db315bff154e863e49564977 repairs the contract, passes 498 tests, and passes the actual service probe. This is candidate evidence, not protected INTELLECT integration or production admission. Local captures f8b4bcf437f2433da6b5416a192f3d43 (failure) and afda28353ae14357acd70b80adf210cb (exact candidate replay), not independently attested.

Reproduce with a clean checkout of that exact INTELLECT candidate, Python >=3.11, and AETHER service built from protected 1415d5f4a326011dea4fd219bc873a456dc122eb:

```sh
cargo build --locked -p aether_api --bin aether_pilot_service
python3.11 experiments/gcl-flagship/intellect_shadow.py /path/to/intellect
```

The probe creates an isolated loopback process, temporary SQLite storage and ephemeral credential; appends three observation-only events; verifies 24 datoms, identical native prefix on idempotent replay, exact history, three derived rows and their three proof handles; restarts the process and resolves the original handles again with digest and replay verification. All data and process state are disposed afterward. No operational writer, persistent service, scheduler, production credential or authority change. See intellect-shadow-replay.log. Next: protected INTELLECT admission, repeat at protected head, then compare actual decision/explanation and operator cost against the existing native workflow. No claim of operational superiority.

## First matched exact-evidence comparison (EB01)

[EB01 and same-language diagnostic](evidence-binding/README.md): 174/174 exact answer/support rows across six HC-001 snapshots. Primary Python comparison showed a 29.2% local reduction, but the optimized same-language control reversed it (9.4% slower AETHER full local path). Native identity checking should remain native; evaluate typed multi-hop dependency impact and amortized reuse next. No institutional adoption or protected INTELLECT claim.

## Recursive knowledge reuse (KR01)

[KR01](knowledge-reuse/README.md) uses six protected HC-001 proof-obligation DAG snapshots, 240 queries per arm and 21 rotating triples. All three arms produce identical source-linked outputs, including 2,720 downstream rows. Retained direct lookup saves 16.3% full local cost versus cold reconstruction; AETHER is 51.9% slower than cold and 79.1% slower than retained direct. The present runtime rematerializes closure each cut. Keep ordinary graph queries native where adequate; profile semantic reuse across multiple query families before extending infrastructure. No institutional adoption claim.

## Demand-scoped reasoning reuse (KR02)

[KR02](incremental-knowledge/README.md) verifies native demand-root reuse across six protected HC-001 cuts and five counterfactual cuts with alternate routes, withdrawals, restorations and unknown status. All 11,570 output rows agree across three modes; demand scope reduces paired full-local cost by 52.5% versus full native, but is 24.0% more costly than direct retained computation. No architectural adoption gate passes. Next test materially distinct rule families and cross-source semantic joins with visibility and exact provenance boundaries.

## Federated reasoning (FR01)

[FR01](federated-reasoning/README.md) combines actual proof, publication and exact-head CI data with native scoped recursive joins. All 15,350 rows agree across three modes; public/omitted control and witness sufficiency pass. Combined native evaluation reduces local cost 6.7% versus separate native, but remains 175.9% costlier than direct shared computation; neither cost gate passes. Next test real reasoning-contract acquisition and maintenance costs rather than another small query benchmark.

## Semantic rendezvous (SR01)

[SR01](semantic-rendezvous/README.md) freezes five actual open GCL requests and five candidate findings, projected manually into role/capability/kind/availability facts. Native AETHER and direct indexed matching agree on 15 candidate rows and exact visible support across six cases. Actual projection contains two known links, one unadjudicated methodological lead (DUG async stale-version fixtures for AETHER #140), and two unmatched needs. No novel productive collaboration or cost advantage demonstrated. Next: independent agent publication and matched lifecycle evaluation, not another curated join or operative writer.

# KR02 — Demand-scoped reasoning and active provenance

**Finding:** The experimental demand-scoped native path passes the internal optimization gate, reducing paired median local cost by 52.5% relative to full native materialization. It remains 24.0% more costly than a strong direct retained comparator. No architectural adoption gate passes.

## Method

[Protocol](PROTOCOL.md) frozen at f86e0c6 before implementation and timing. Reuse the six protected HC-001 snapshots and verified acquisition receipt from [KR01](../knowledge-reuse/README.md). Add five explicitly hypothetical cuts, never mutate the underlying research. Compare three modes in one optimized Rust binary, with identical inputs, full outputs, and source-validation requirements: native full closure, native demand-root evaluation with retained witnesses, and direct retained adjacency/BFS with the same invalidation criterion. Eight roots, three query families (all, open, unknown status), five repeats per root/family/cut. These families select metadata from a common reachability relation, not independently expressive rule programmes. The relation means declared obligation reachability, not logically indispensable proof premises.

A root is dirty if newly present or a changed edge tail belongs to its prior reachable region (including itself). The first changed edge on any newly created or lost path must have an unchanged prefix, hence a previously reachable tail. If no such tail changes, its reachable set and previous witness paths remain valid. This suffices for the positive finite graph here. Dirty roots are seeded in the native DSL; only their recursive rows are materialized. Native Remove/Add operations retain active source identities; query seeds are experimental input rather than source observations. Retained paths are checked against active edges, not represented as newly issued exact-cut native tuple handles. Metadata is always read at the current observation cut. This is conservative root-level invalidation, not general incremental Datalog or production cache admission.

## Correctness

All modes returned byte-identical 11,570 output rows, including 8,930 downstream answers across 1,320 queries, 225 absent-root unknown queries, 80 unknown-status answers, 42,385 witness-edge occurrences, maximum path length 11. Independently implemented fixed-point closure and active-path checks validate all answers in every trial.

The actual ledger contains L030 -> L033 and L030 -> L031 -> L033. The hypothetical cuts give:
- C1 withdraws the direct edge: L033 remains reachable through L031, citing #1453 and #1456.
- C2 withdraws L030 -> L031 too: L033 is no longer reachable from L030; L034 remains reachable through L032.
- C3 restores both: L033 returns with the new C3 assertion identity, not the withdrawn #1456 identity.
- C4 withholds L034 status: its relationship persists, its status is unknown.
- C5 repeats C4: no changed relationship; all known roots reuse the previous reachability paths.

An additional read-only hostile validation check rejected a substituted stale source identity and an unknown-status promotion. No real theorem or source status was withdrawn.

## Cost

21 rotating triples; common projection and complete output charged to every arm. Prior shared immutable acquisition cost is in KR01; no new source requests, no simulated network savings. Median milliseconds:

| Stage | Full native | Demand reuse | Direct reuse |
| --- | ---: | ---: | ---: |
| Cache/parse/compile maintenance | 1.097 | 0.930 | 0.746 |
| Native resolution and temporary seeds | 0.656 | 0.551 | — |
| Native rule evaluation | 119.951 | 13.027 | — |
| Native explanation or direct witness computation | 12.074 | 6.884 | 0.574 |
| Output | 15.929 | 15.087 | 15.893 |
| Entire subprocess | 154.941 | 38.698 | 18.692 |
| Full local including projection | 218.282 | 103.871 | 82.815 |

Stage medians are not additive; projection median 63.377 ms. Paired median ratios, not ratios of marginal medians: demand/full 0.474605; demand/direct 1.239883. All three modes see 88 edge assertions and 2 removals; 73 known root-cut pairs. Demand and direct each recompute 54 and reuse 19. Native evaluations 11 -> 9; materialized native rows 9,533 -> 992 (89.6% fewer). Native evaluation median decreases 89.1%. The optimization combines demand restriction and cross-cut reuse; it does not isolate their respective contributions. Example rebuild 1.999 s with cached dependencies; no clean-build comparison.

The evidence supports retaining justified query results and avoiding irrelevant materialization. Direct computation remains cheaper for this task. No production changes, cross-domain benefit, independent execution attestation, or operational adoption claim. Source snapshots are real; the removal/restoration/status-withholding cuts are counterfactual.

## Reproduce

From AETHER root:

```sh
cargo build --locked --release -p aether_explain --example gcl_incremental_knowledge
python3 experiments/gcl-flagship/incremental-knowledge/benchmark.py target/release/examples/gcl_incremental_knowledge --verify-only
set -o pipefail
for mode in full-native demand-reuse direct-reuse; do
  python3 experiments/gcl-flagship/incremental-knowledge/project.py | target/release/examples/gcl_incremental_knowledge "$mode" | sha256sum
done
```

Expected full output digest for all modes: 19e904aaa7a6d8f8c3b54b2c6e4d80c7e0b5de6e2c04a197630d0a6e4cbc5939. Profiling JSON goes to stderr. [Raw results](results.json) retain every timing and output identity. [Witnesses](witnesses.tsv) retain first round from each cut/root/family (all three modes identical). Run timing mode only in a disposable checkout; do not overwrite the frozen result.

## Next discriminating question

Avoid making a specialized reachability cache the core product. Test actual cross-source joins of mathematical obligations, exact evidence identity and public exposition, and materially distinct rule families sharing derived predicates; include policy/visibility boundaries before any operational reuse. First freeze same-language controls and full acquisition/maintenance costs. A cached consequence may be reused only with its applicable rule, source/support identities and visibility scope; negative dependencies and aggregates require additional invalidation contracts. Measure whether shared semantic computation reduces duplicated work beyond the strong direct alternative. INTELLECT #144 remains a separate native approval boundary.

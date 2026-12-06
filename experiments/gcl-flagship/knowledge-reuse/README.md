# FII-KR01: acquire once, retain justified relationships, reuse

**Finding:** The retained AETHER journal and recursive explanations reproduce the real campaign's evolving relationships exactly. Ordinary retained direct lookup reduces local cost; AETHER does not beat either direct control on this cohort. This is a negative architectural cost result, not a failed correctness experiment.

## Actual mathematical workload

HC-001 has an explicitly maintained research-authored proof-obligation DAG. Six protected versions are retained with exact merge identities in [sources.tsv](sources.tsv), immutable source bytes under sources/, and digest/readback evidence in [acquisition.json](acquisition.json). The latest is [MATHSOLVE #1456](https://github.com/grandchallenge/MATHSOLVE/pull/1456), whose [ledger](https://github.com/grandchallenge/MATHSOLVE/blob/1cdcfd52339282913b7572faa7a9e42d6ef4e695/campaign_ledgers/HC-001/post_wp00_proof_obligation_dag.json) declares 59 nodes and 86 edges.

These are actual mathematical research relationships, not links inferred from PR descriptions. Their semantics is explicitly limited to declared downstream obligations. For example, [L033/L034's source proof](https://github.com/grandchallenge/MATHSOLVE/blob/1cdcfd52339282913b7572faa7a9e42d6ef4e695/work_packages/HC_R021_P4_REVERSE_MORPHISM_TRACE_RADICAL.md) states that L030 provides the composition equations and L031 supplies independence of the two classes used in L033's trace-radical argument. L034 constructs an exact-character family and uses L033 to obstruct it. The ledger declares L030 -> L033 -> L034 as well as L030 -> L032 -> L034. The retained witness for L030 reaching L034 takes the latter route, first asserted in #1453 and #1456. This is a witness of recorded reachability, not a proof that each edge is a logically indispensable premise. L034 is not certified and the ultimate Hodge target remains open.

| Protected PR | Nodes | Edges | Recursive reachability pairs |
| --- | ---: | ---: | ---: |
| #1414 | 42 | 49 | 515 |
| #1422 | 44 | 52 | 560 |
| #1433 | 48 | 63 | 658 |
| #1441 | 52 | 72 | 776 |
| #1453 | 57 | 81 | 942 |
| #1456 | 59 | 86 | 1014 |

Edges grow additively; statuses/statements can change. No removal or contradictory evidence tested. Historical immutable snapshots were retrospectively acquired, not live observations at their merge times.

## Frozen comparison and results

The [protocol](PROTOCOL.md) was committed and published at 9450f72 before implementation or timing. Eight roots queried five times in each of six cuts; 240 queries per arm. Independent Python fixed-point closure verifies complete answer sets and source statuses; every path is checked against its in-cut edges and first asserting snapshot. All three same-binary optimized Rust arms returned byte-identical 3,200 rows, including 2,720 downstream answers, 165 known and 75 unknown queries, and 12,340 witness-edge occurrences, maximum path length 11. Each of 21 rotated triples repeats the entire workload and checks exact output and every path. AETHER uses its actual DSL compiler, resolver, recursive runtime and explainer; witness paths are selected only from the native trace's source datoms. The direct control uses BFS and retains current graph and witnesses; no native semantic fabric needed. All paths and status rows remain linked to the immutable source snapshots.

| Median milliseconds (240 queries) | Cold direct | Retained direct | Retained AETHER |
| --- | ---: | ---: | ---: |
| Processing including subprocess, output and explanations | 18.249 | 3.794 | 64.976 |
| Full local including shared projection | 85.146 | 71.851 | 133.317 |

Median paired ratios (not ratios of marginal medians): retained direct/cold 0.8373, AETHER/cold 1.5188, AETHER/retained direct 1.7908. The preregistered 20% AETHER reduction against both controls did not pass. Ordinary retention gives 16.3% lower total local cost than repeated reconstruction; AETHER is 51.9% slower than cold and 79.1% slower than retained direct. Common projection median 67.660 ms. The six fresh immutable reads cost 3.240 s and 143,915 response bytes, common to all arms, not part of repeated local timing; no measured network savings. Optimized example rebuild 1.496 s with cached dependencies; not a clean installation. [Raw timings, output digests and source bindings](results.json) retained. The first-round witnesses are identical in all modes; one canonical representative is retained rather than three copies.

## Interpretation and next discriminating question

Retention of justified relationships is useful. Retaining a journal alone is not equivalent to retaining the computation: the tested native runtime rematerializes recursive closure at each new cut, including pairs not queried. The retained direct control avoids global materialization and caches only the requested answers; its narrower specialization is legitimate. This comparison does not isolate which native stage dominates or establish a universal cost lower bound. It does not measure agent productivity, cross-programme semantics, real-time network savings, durable service overhead, or operational deployment.

**Do not replace a well-served graph query with AETHER merely because the query is recursive.** The next test should examine whether AETHER's general semantic composition, policy-scoped temporal reasoning and shared provenance produce savings across different query families or across changing evidence. Before any new core implementation, profile resolution, rule evaluation and proof extraction independently, distinguish eager closure from demand-driven computation, and compare incremental maintenance and witness reuse against an equally capable direct retained control. Include deletions, explicit missingness and multiple derivation routes; never infer logical invalidation from mere roadmap reachability. No new service, credential, queue or scheduler is justified by KR01. INTELLECT #144 remains a separate approval boundary.

## Reproduce

From AETHER root:

```sh
cargo build --locked --release -p aether_explain --example gcl_knowledge_reuse
python3 experiments/gcl-flagship/knowledge-reuse/benchmark.py target/release/examples/gcl_knowledge_reuse --verify-only
set -o pipefail
for mode in cold retained-direct retained-aether; do
  python3 experiments/gcl-flagship/knowledge-reuse/project.py | target/release/examples/gcl_knowledge_reuse "$mode" | sha256sum
done
```

All three full output digests must equal 659573a7d3960c7923f6e9587794869674c7e674d318304384c16598e2b56b1d. The benchmark timing mode writes new result records; use a disposable checkout to preserve the original measurements. Acquisition is optional immutable readback, not necessary for offline replay. Local execution is not independently attested.

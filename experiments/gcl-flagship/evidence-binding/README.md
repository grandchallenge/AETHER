# FII-EB01: exact evidence binding on real GCL research

**Finding:** Correctness and provenance equivalence passed. No demonstrated architectural cost advantage for simple identity binding. Prefer native identity comparison for this responsibility.

The real workload is HC-001 [public exposition #4082](https://github.com/grandchallenge/MATH-PROGRAMME/pull/4082), explicitly bound to [protected mathematical source #1456](https://github.com/grandchallenge/MATHSOLVE/pull/1456). The retained open observation was followed by actual merge at 2026-12-05T14:04:04Z with identical candidate head; source merge unchanged. Retained 27 checks (19 success, 8 skipped) are historical records, not a fresh check inventory or approval. The readback acquired the two public PR identities in two API calls (1.221 s); the previous observed interval was 4.187 s. Both arms share those acquisition costs. No new API requests in replay.

The frozen [protocol](PROTOCOL.md) at commit 667ccad778b4cb80f92f2024a0dea8dd2ccbd8a1 was published before implementation. There are two actual observations and four explicitly counterfactual snapshots; no hypothetical mutation happened on GitHub. All 174 answers and supporting input row IDs match between direct identity comparison and the actual AETHER parser, compiler, materialized resolver, rule runtime and explainer. Each support row resolves to one of 510 projected source rows with URI and digest. Counterfactual substitutions bind the frozen protocol, not a fabricated GitHub observation.

| Case | Retained checks | Source identity | Publication state |
| --- | --- | --- | --- |
| Actual open | 27 bound | Match | Open |
| Actual merged, same head | 27 bound | Match | Merged |
| Hypothetical different head | 27 stale | Match | Open |
| Hypothetical unknown head | 27 unknown | Match | Open |
| Hypothetical different source identity | 27 bound | Mismatch | Open |
| Hypothetical unknown source | 27 bound | Unknown | Open |

Every scenario retains 19 success/8 skipped conclusions; a bound historical skipped check is not a passed check. A source mismatch means review the declared source link, not invalidate mathematical results. Unknown is not mismatch. These are scoped identity questions, not a comprehensive context-acquisition workload.

## Timing and confound

21 alternating pairs per comparison, optimized Rust treatment, identical projection and outputs, cold subprocess including startup/parsing/evaluation/proof extraction/output. Common projection charged to both arms on every pair. Median milliseconds:

| Comparison | Direct control | AETHER | Median paired ratio | 20% local signal |
| --- | ---: | ---: | ---: | --- |
| Frozen primary: Python, processing only | 35.637 | 7.263 | — | — |
| Frozen primary: full local path | 95.315 | 67.943 | 0.7081 | Yes |
| Separate D1: Rust, processing only | 1.395 | 7.670 | — | — |
| Separate D1: full local path | 65.965 | 72.285 | 1.0939 | No |

Full local medians are not sums of separate medians; paired ratios are calculated per pair. The primary [raw results](results.json) remain unchanged. The separately [predeclared diagnostic](DIAGNOSTIC.md) at 11863458cd270574da32ac3e4a3cfdceb6ce4578 compares standalone optimized Rust with the original AETHER binary (identical SHA-256). Its [raw results](diagnostic-results.json) reverse the apparent speed advantage: approximately 9.4% slower full local path versus direct Rust. The Python comparison is confounded by language/startup; neither comparison measures agent productivity or GitHub/CONTROL system performance. AETHER optimized initial build was 11.116 s; direct Rust incremental build 0.547 s, not comparable clean builds. Shared projection dominates D1. Common acquisition costs are measured separately, not amortized into local ratios. No institutional adoption gate evaluated, no cost superiority claimed.

## Architectural consequence

Do not replace native exact-head checks with semantic machinery simply because the latter can reproduce them. AETHER should consume native identity assertions and derive higher-order consequences when necessary. The next discriminating workload should use explicitly justified typed dependencies across more than one hop and reuse over several real observation cuts, measuring incremental acquisition, explanation and maintenance against a comparably optimized direct comparator. Include unchanged and unknown cases. Do not construct dependency edges from PR references alone. Freeze that cohort separately; no new service or scheduler is justified.

## Reproduce without network

From repo root (Python 3.10+, existing Rust toolchain, locked dependencies):

```sh
cargo build --locked --release -p aether_explain --example gcl_evidence_binding --example gcl_evidence_binding_control
python3 experiments/gcl-flagship/evidence-binding/benchmark.py target/release/examples/gcl_evidence_binding --verify-only
set -o pipefail
python3 experiments/gcl-flagship/evidence-binding/project.py | target/release/examples/gcl_evidence_binding | diff -u experiments/gcl-flagship/evidence-binding/answers.tsv -
python3 experiments/gcl-flagship/evidence-binding/project.py | target/release/examples/gcl_evidence_binding_control | diff -u experiments/gcl-flagship/evidence-binding/answers.tsv -
```

The acquisition script is retained to document readback, not to overwrite the frozen capture during replay. Timing scripts write results; repeat in a disposable checkout with separately retained timing records. No new production authorization, service, queue or external write. Local execution is not independently attested. INTELLECT #144 remains outside this experiment; protected integration is not claimed.

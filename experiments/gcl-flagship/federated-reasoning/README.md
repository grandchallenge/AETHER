# FR01 — Federated proof, exposition and verification reasoning

**Finding:** Shared native composition is correct and preserves visibility and exact subject identity in this cohort. The internal cost gate and architectural cost gate both fail. Retain the result rather than equating declarative composition with economic superiority.

## Actual source relationships

Reuse the HC-001 final protected DAG from KR01, and [capture](capture.json) three explicit proof-to-publication bindings:

| Proof source (MATHSOLVE) | Public exposition (MATH-PROGRAMME) | Named results |
| --- | --- | --- |
| [#1441](https://github.com/grandchallenge/MATHSOLVE/pull/1441) | [#4040](https://github.com/grandchallenge/MATH-PROGRAMME/pull/4040) | L026–L027 |
| [#1453](https://github.com/grandchallenge/MATHSOLVE/pull/1453) | [#4076](https://github.com/grandchallenge/MATH-PROGRAMME/pull/4076) | L030–L032 |
| [#1456](https://github.com/grandchallenge/MATHSOLVE/pull/1456) | [#4082](https://github.com/grandchallenge/MATH-PROGRAMME/pull/4082) | L033–L034 |

Each publication names the exact source merge and its protected guide contains the named section. Capture retains immutable identities, PR body, exact heading and full guide digest (not a duplicate of each full guide), and 31 completed exact-head checks per publication (20 success and 11 skipped). Total 93 records, acquired retrospectively, not a reconstruction of what was visible at each historical merge. Membership and guide coverage are documentary assertions, not certification. The DAG edges express recorded obligation relationships, not necessarily logically indispensable proof premises.

## Shared semantics

Coverage joins lemma/source membership, publication/source link, exact source merge and named guide section. Impact composes that relation with recursive root reachability. Applicability joins impact with check ownership, exact candidate head and retained conclusion. Explicit unknown head gives unknown_evidence, never an inferred failed check. All three rule families have genuinely different joins, but share coverage and impact. See [frozen protocol](PROTOCOL.md), committed at 1887304 before implementation/timing.

Three optimized Rust modes: native separate family programs, native combined shared program, direct shared graph traversal and indexed joins. Native uses actual policy-scoped resolver, compiler, runtime and explainer. Independent Python fixed-point semantics checks every output set and sufficiency of every cited visible source subset. Five repeats of the full answers per scenario; 21 rotating triples byte-replay the independently validated outputs. No cache crosses visibility domains.

| Scenario | Coverage | Impact | Applicable root/check pairs | Explicit unknown evidence |
| --- | ---: | ---: | ---: | ---: |
| Actual public | 7 | 21 | 651 | 0 |
| Hypothetical restriction, public | 5 | 13 | 403 | 0 |
| Physically omitted control, public | 5 | 13 | 403 | 0 |
| Hypothetical restriction, permitted | 7 | 21 | 651 | 0 |
| Hypothetical #4082 head unknown | 7 | 21 | 403 | 8 |
| Hypothetical #4082 head mismatch | 7 | 21 | 403 | 0 |

Every arm produced byte-identical 15,350 rows (3,070 scenario-specific answers repeated five times), including exact support IDs. In the actual case, 651 root/check pairs are derived from 93 records; they are not 651 independent checks. Public restricted and physically omitted outputs, including supporting datom IDs, agree. All support is visible and sufficient; permitted output agrees with actual. Unknown and mismatched head each removes 248 applicable pairs without removing impact. The unknown case records eight explicit uncertainty rows; mismatch is not a CI failure. The policy restrictions are counterfactual labels on public data, not a live security test, nor proof of timing noninterference. No real publication or certification changed.

## Economics

Median milliseconds across 21 rotating triples:

| Measure | Native separate | Native shared | Direct shared |
| --- | ---: | ---: | ---: |
| Rule evaluation | 153.520 | 136.258 | — |
| Whole subprocess | 193.380 | 172.749 | 17.901 |
| Full local including projection | 261.093 | 242.869 | 88.021 |
| Native evaluations | 18 | 6 | 0 |
| Native derived rows | 5,248 | 4,066 | 0 |

Common projection median 68.303 ms. The 12 actual acquisition requests took 8.297 s; common to every arm, excluded from local paired ratios. Prior KR01 acquisition also common, no remote bandwidth savings claimed. Example rebuild 2.067 s with cached dependencies, not clean installation. Paired median native-shared/separate ratio 0.932723 (6.7% lower), native-shared/direct 2.759219 (175.9% higher). Both frozen 20% cost gates fail. Shared evaluation avoids 22.5% of derived row occurrences, but the evidence-applicability program remains the dominant shared work; evaluation count alone is not a cost model. No isolated profiling of join internals or generalized complexity claim. The direct comparator also shares intermediates; this is a fair and necessary control.

## Consequence

The experiments establish that the engine can represent and explain the selected institutional relationships, including scoped joins, but specialized retained direct computation remains cheaper. Do not commission a new generic runtime or operational deployment from these results. The next discriminating experiment should measure the cost of acquiring and changing reasoning contracts across real work, not repeat small graph benchmarks: freeze a matched agent/operator task cohort that asks for a new cross-source question or changes its policy/identity constraint, accounting for schema/rule authoring, specialized implementation maintenance, source acquisition, review, correctness and reuse. Use existing GitHub/CONTROL procedures and a strong retained direct baseline, no new operative writer. FR01 does not measure those costs, and no institutional adoption gate is evaluated. INTELLECT #144 remains a separate approval boundary.

## Reproduce

From AETHER root:

```sh
cargo build --locked --release -p aether_explain --example gcl_federated_reasoning
python3 experiments/gcl-flagship/federated-reasoning/benchmark.py target/release/examples/gcl_federated_reasoning --verify-only
set -o pipefail
for mode in native-separate native-shared direct-shared; do
  python3 experiments/gcl-flagship/federated-reasoning/project.py | target/release/examples/gcl_federated_reasoning "$mode" | sha256sum
done
```

All three output digests equal 4e8a6d39ae546ed1b4a89fbb92c5fbe507a69ff9a88054be92427c8fe2d00f9e. First-round [witnesses](witnesses.tsv) are identical; one canonical representative retained. [Results](results.json) bind exact inputs, outputs, raw timings and binary. Timing mode writes results; run in a disposable checkout. Local execution not independently attested.

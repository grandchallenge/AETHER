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

## Next discriminating test

Compare real timestamped current-state observations against existing GitHub/CONTROL reconstruction on a bounded live workload, with exact observed candidate identity and explicit missingness; then exercise INTELLECT's existing adapter and explain disagreement. Keep the projection disposable, read-only and off the operative path; no new persistent service or scheduler. Measure correctness, explanation quality, acquisition cost and operator burden before considering migration. This first result is feasibility, not superiority, production deployment or a release claim.

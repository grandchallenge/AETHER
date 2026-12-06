# FII-EB01: matched exact-evidence binding, frozen protocol

Scope: #176, ADR 0035, base 7c3189c9c9091ab315a4992e8a53289b73f108d3. First small deterministic subcohort of context acquisition and evidence invalidation, not a whole-agent or estate productivity study. No new operative infrastructure. The INTELLECT candidate is not used.

## Workload and rubric

Use the previously protected real HC-001 capture (../hc-4082-current-observation.json, SHA256 62f7b3f9853f6766c19398a52bc3e58673d7362cf87ab7179d76629a848d8404): MATH-PROGRAMME #4082, exact head 980989a3164e6226682615fe0b81f01ac6609ef6; explicitly named protected MATHSOLVE #1456 merge 1cdcfd52339282913b7572faa7a9e42d6ef4e695. The 27 historical check records have unique IDs, 19 success and 8 skipped. Re-read both PRs now, save public identity projections, verify same head and source merge and publication body binding. The actual later publication merge retains that candidate head. Preserve original observation and readback separately; neither represents atomic external state. Historical checks are not a fresh check census.

Questions: (1) what was the publication state at the observed cut? (2) which retained checks bind to the stated candidate, have a different known head, or cannot be classified because candidate head is unknown? Preserve the original conclusions including skipped. (3) does the explicitly declared source merge match the observed protected source identity, differ, or remain unknown? These are exact identity bindings, not mathematical dependency or certification decisions. A changed source binding requires review of the reference, not automatic theorem invalidation.

Frozen six scenarios, independently evaluated as separate snapshots:
- observed_open: original observation; open, 27 bound (19 success/8 skipped), source match.
- observed_merged: actual later PR readback with unchanged candidate; merged, 27 bound (same historical conclusions), source match.
- cf_head_changed: hypothetical candidate equal to publication's later merge SHA (not an actual changed PR head); open, 27 stale, source match.
- cf_head_unknown: hypothetical missing candidate head; open, 27 unknown, source match.
- cf_source_changed: hypothetical observed source identity equal to original source base SHA, not an actual replacement; open, 27 bound, source mismatch.
- cf_source_unknown: hypothetical missing source identity; open, 27 bound, source unknown.

Every scenario has exactly 29 answer rows (27 checks, 1 publication state, 1 source reference classification), each with explicit supporting input rows. No unsupported promotion of success, skipped, merge or inferred authority. All scenarios must match this predetermined rubric and independent direct identity comparisons exactly. Each trace must resolve to the supplied source URI/digest and supporting rows within its scenario, no cross-scenario leakage. Unknown is never stale or valid. The four counterfactuals are labeled and never appended to live systems.

## Measurement and stopping criteria

Both arms receive identical source projection, including exact native identities, public source references and historical conclusions. Control uses direct equality and dictionary lookup over the projection (a deliberately strong deterministic native-evidence comparator, not a measured GitHub/CONTROL agent session). Treatment uses existing AETHER Rust resolver, DSL, compiler, runtime and explainer, not host-language rule evaluation. Common source acquisition and projection are charged to both arms; record actual readback request count and duration, projection bytes and per-run projection cost. Compare same-machine cold subprocess end-to-end local execution (including parsing, materialization, proof extraction and output) for 21 alternating paired repetitions after one correctness warmup. Compile cost separately reported; no service, network or model calls inside repeated replay. Use optimized Rust build if available, no artificial baseline delay. Use median and range; retain per-run raw timings. Require exact answer and supporting-source agreement on all runs; local cost signal only if treatment median paired full local cost (common projection plus subprocess) at least 20% lower than control. No local timing can pass the ADR's institutional adoption gate without measured wider acquisition, maintenance, agent/operator cost and external workload validation. A negative local timing result is retained. No efficacy or productivity extrapolation from this one real workload and four counterfactuals.

No additional scenario, threshold or repetition changes after the freeze without documenting a new protocol version and restarting measurement. Stop if source identity has drifted or cannot be established; a compiler/tool fault triggers bounded repair and exact replay.

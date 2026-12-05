# ADR 0035: Federated Institutional Intelligence

**Decision:** Approved by the Founder on 2026-12-05 for AETHER-GCL-FLAGSHIP-001 ([#176](https://github.com/grandchallenge/AETHER/issues/176)). Protected admission of this record is the implementation checkpoint.
**Scope:** GCL reference institution; architectural direction and non-operative experimental programme.
**Authority effect:** NO_ARTICLE_IX_AUTHORITY_CHANGE. No production activation, constitutional amendment, commercial commitment, permission expansion, or change to FABRIC or operator-alpha gates.

## Motivation

The flagship shall demonstrate that an institution can become more intelligent without having to rebuild its existing machinery. GitHub provides mature artifact custody, collaboration, access control and execution integration. Reproducing these functions consumes engineering capacity without establishing AETHER's distinctive value.

Research information is distributed across repositories, proofs, computations, reviews and public exposition. An institution must also know what follows from that information, which conclusions depend on which premises, which evidence remains applicable and what needs attention when a premise or candidate changes. These are relational, temporal and provenance-bearing questions.

Data is local; algebra is global. Preserve native ownership of the artifacts and actions. Compute relationships across them using AETHER's existing semantic kernel.

## Decision and responsibility boundary

Adopt semantic federation, with selective thin wrapping only where it measurably reduces friction. Reject wholesale GitHub replacement and a GitHub-specific architecture as the default. GitHub is the first integration, not the organizing principle of the kernel.

| Responsibility | Owner |
| --- | --- |
| Source control, issues, projects, PRs, assignment/lease state, native checks, approvals and merge enforcement | GitHub and existing governed workflow |
| Execution, resource supervision, interruption recovery and native reconciliation | CONTROL and existing domain controllers |
| Semantic journal, cuts, visibility, resolved facts, recursive derivations and proof traces | AETHER, within its authorized semantic domain |
| Constitutional policy, research purpose, office obligations, work-package commands, gate reports and deliberation | INTELLECT |
| Mathematical certification | MATHCERT through its established authority |
| Original scientific artifacts and evidence | Their respective source systems and domain owners |

This preserves [Article IX and Article X](https://github.com/grandchallenge/INTELLECT/blob/0a8fef7455382585bd6ba20e25e1e5771aca8c2b/CONSTITUTION.md) and the existing CONTROL [estate continuity contract](https://github.com/grandchallenge/CONTROL/blob/main/docs/ESTATE_CONTINUITY_ENFORCEMENT.md). The flagship remains a read-only observer of native systems. Appending observations to an isolated experimental journal is not writing back to source systems. AETHER is authoritative about the meaning and replay of its own admitted observations under selected rules, not about unobserved external state or another institution's authorization decisions.

## Integration invariants

- Source systems own their native facts and effects. Link by immutable repository/commit/blob, candidate, check/run/job/artifact or other appropriate source identity. Retain only the minimum data necessary for lawful semantic replay, proof and audit; reference large artifacts rather than copying them.
- Keep observation time, source event time, source identity, acquisition completeness, policy and semantic cut distinct. Retrospective reconstruction is not contemporaneous capture; a stable bookended read is not an atomic cross-system snapshot.
- Represent missingness, ambiguity and contradictory observations explicitly. No absence-of-evidence inference unless completeness is established for the relevant predicate and cut. A PR reference is not a mathematical dependency without separately justified typed evidence.
- Native evidence remains native evidence. A passing check for one head does not qualify a different head; a merge is not certification; a stale observation is not a revocation. Derived obligations are advisory, never automatically operative.
- Reuse native GitHub/CONTROL observation, reconciliation and execution paths. Prefer existing authenticated event delivery and bounded reconciliation to repeated polling when available. Do not add subscriptions, credentials, services, queues, schedulers or CI jobs merely for architectural symmetry.
- Keep adapters thin and source-specific. Put general recursive semantics in the Rust kernel and canonical DSL, not bespoke graph traversal or integration-specific Python rule engines. Direct traversal is permitted as an independent comparator.
- Any proposed new component must state its distinct semantic contribution, measured need, owner, cost and removal path. Any operative action requires separately admitted authority, exact-head native preconditions and outcome readback.

## Scientific acceptance programme

The control is existing GitHub + CONTROL + agent procedures. The treatment is the same infrastructure augmented with AETHER. Test actual GCL research workloads under equivalent access, questions, evidence cut, acceptance rubric and execution budget. AETHER must not be credited for additional information withheld from the control. Count acquisition, maintenance and refresh work, not just warmed query latency. Preserve failures and inconclusive outcomes.

The first two priority questions are:

1. **Context acquisition:** Which protected results, source identities, limitations and unresolved obligations does an agent need to resume a real research assignment? Compare completeness, accuracy, source traceability, API requests, tokens, elapsed time and operator effort. Use independent cold sessions or deterministic matched harnesses as appropriate; do not claim agent productivity from kernel-only timing.
2. **Evidence invalidation:** When an exact candidate, assumption or evidence identity changes, which linked findings require revalidation and which remain applicable? Use typed, source-justified dependencies; separate observed changes from explicitly labeled counterfactual perturbations. Compare independently adjudicated expected affected and unaffected sets, false positives/negatives, unknowns and proof completeness. Never change real certifications or live assignments to create test cases.

Further questions (continuity, evidence reuse and research impact across programmes) follow only if the initial comparison warrants them. No queue-management replacement experiment is a priority.

Before running a matched cohort, freeze the selected real workloads, acquisition boundary, question set, answer rubric, cost-accounting method and acceptance criteria in a small experiment record. Every result must bind both arms to the same evidence cut and retain enough source identity for independent replay. Treat a missing or changed subject as unresolved, not a successful comparison. The provisional adoption gate is no material correctness or provenance regression, no authority widening, and a reproducible reduction in at least one meaningful total-cost measure without concealed transfer of cost or unacceptable deterioration elsewhere. Quantitative thresholds and repetitions must be fixed before the cohort, not after seeing results. A negative result is a valid finding.

## Consequences and reversal

The existing [flagship evidence](../../experiments/gcl-flagship/README.md) remains a feasibility result. Protected PRs #177 and #178 establish retrospective replay and retained live-adapter-candidate evidence, not institutional utility. INTELLECT PR #144 still requires native nonauthor approval; protected integration replay must follow admission before it is represented as protected integration.

No migration is presumed. If the treatment does not improve institutional coherence or total cost, remove or narrow the experimental projection. GitHub/CONTROL remains fully functional without AETHER. A future operational use must be independently justified and admitted under its own authority; no production or release claim follows from this ADR.

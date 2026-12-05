use aether_ast::{
    AttributeId, Datom, DatomProvenance, ElementId, EntityId, OperationKind, ReplicaId, SourceRef,
    Value,
};
use aether_explain::{Explainer, InMemoryExplainer};
use aether_resolver::{MaterializedResolver, Resolver};
use aether_rules::{DefaultDslParser, DefaultRuleCompiler, DslParser, RuleCompiler};
use aether_runtime::{RuleRuntime, SemiNaiveRuntime};
use std::collections::{BTreeMap, BTreeSet};
use std::error::Error;

const EVENTS: &str = include_str!("../../../experiments/gcl-flagship/csm-events.tsv");
const DSL: &str = r#"
schema v1 {
  attr pr.references: RefSet<Entity>
  attr pr.status: ScalarLWW<String>
}
predicates {
  pr_references(Entity, Entity)
  pr_status(Entity, String)
  ancestor(Entity, Entity)
  pending_source(Entity, Entity)
}
rules {
  ancestor(p, q) <- pr_references(p, q)
  ancestor(p, r) <- pr_references(p, q), ancestor(q, r)
  pending_source(p, q) <- ancestor(p, q), pr_status(q, "open")
}
materialize {
  ancestor
  pending_source
}
"#;

fn main() -> Result<(), Box<dyn Error>> {
    let document = DefaultDslParser.parse_document(DSL)?;
    let compiled = DefaultRuleCompiler.compile(&document.schema, &document.program)?;
    let ancestor = document
        .program
        .predicates
        .iter()
        .find(|p| p.name == "ancestor")
        .unwrap()
        .id;
    let pending = document
        .program
        .predicates
        .iter()
        .find(|p| p.name == "pending_source")
        .unwrap()
        .id;
    let mut journal = Vec::new();
    let mut references = BTreeSet::new();
    let mut statuses = BTreeMap::new();
    let mut cuts = 0;
    let mut rows = 0;
    for line in EVENTS.lines() {
        let fields: Vec<_> = line.split('\t').collect();
        assert_eq!(fields.len(), 5);
        let time = fields[0];
        let n: u64 = fields[1].parse()?;
        let kind = fields[2];
        let m: u64 = fields[3].parse()?;
        let (attribute, value, op) = match kind {
            "ref" => {
                assert!(references.insert((n, m)));
                (1, Value::Entity(EntityId::new(m)), OperationKind::Add)
            }
            "open" | "merged" => {
                statuses.insert(n, kind.to_owned());
                (2, Value::String(kind.into()), OperationKind::Assert)
            }
            _ => panic!("unknown event"),
        };
        let cut = ElementId::new(journal.len() as u64 + 1);
        journal.push(Datom {
            entity: EntityId::new(n),
            attribute: AttributeId::new(attribute),
            value,
            op,
            element: cut,
            replica: ReplicaId::new(1),
            causal_context: Default::default(),
            provenance: DatomProvenance {
                source_ref: SourceRef {
                    uri: format!("https://github.com/grandchallenge/MATH-PROGRAMME/pull/{n}"),
                    digest: Some(format!("sha256:{}", fields[4])),
                },
                ..Default::default()
            },
            policy: None,
        });
        // Independent graph traversal baseline, not a replacement kernel.
        let mut expected = BTreeSet::new();
        for &start in statuses.keys() {
            let mut stack = vec![start];
            let mut visited = BTreeSet::new();
            while let Some(node) = stack.pop() {
                for &(_, next) in references.iter().filter(|(from, _)| *from == node) {
                    if visited.insert(next) {
                        expected.insert((start, next));
                        stack.push(next);
                    }
                }
            }
        }
        let expected_pending: BTreeSet<_> = expected
            .iter()
            .copied()
            .filter(|(_, q)| statuses.get(q).is_some_and(|s| s == "open"))
            .collect();
        let state = MaterializedResolver.as_of(&document.schema, &journal, &cut)?;
        let derived = SemiNaiveRuntime.evaluate(&state, &compiled)?;
        let pairs = |predicate| -> BTreeSet<(u64, u64)> {
            derived
                .tuples
                .iter()
                .filter(|t| t.tuple.predicate == predicate)
                .map(|t| {
                    let [Value::Entity(a), Value::Entity(b)] = &t.tuple.values[..] else {
                        panic!("unexpected tuple");
                    };
                    (a.0, b.0)
                })
                .collect()
        };
        assert_eq!(pairs(ancestor), expected, "ancestor cut {cut}");
        assert_eq!(pairs(pending), expected_pending, "pending cut {cut}");
        let current = MaterializedResolver.current(&document.schema, &journal)?;
        assert_eq!(SemiNaiveRuntime.evaluate(&current, &compiled)?, derived);
        for tuple in derived
            .tuples
            .iter()
            .filter(|t| t.tuple.predicate == pending)
        {
            let trace =
                InMemoryExplainer::from_derived_set(&derived).explain_tuple(&tuple.tuple.id)?;
            assert!(!trace.tuples.is_empty());
            let ids: BTreeSet<_> = trace
                .tuples
                .iter()
                .flat_map(|t| t.metadata.source_datom_ids.iter().map(|e| e.0))
                .collect();
            assert!(!ids.is_empty());
            assert!(ids.iter().all(|&e| e > 0 && e <= cut.0));
            println!(
                "proof cut={cut} tuple={:?} datoms={ids:?}",
                tuple.tuple.values
            );
        }
        println!(
            "cut={cut} {time} #{n} {kind} {m}: ancestors={} pending={expected_pending:?}",
            expected.len()
        );
        cuts += 1;
        rows += expected.len() + expected_pending.len();
    }
    // Replay every historical prefix against the final journal to detect future leakage.
    for i in 1..=journal.len() {
        let cut = ElementId::new(i as u64);
        let prior = MaterializedResolver.current(&document.schema, &journal[..i])?;
        let replay = MaterializedResolver.as_of(&document.schema, &journal, &cut)?;
        assert_eq!(
            SemiNaiveRuntime.evaluate(&prior, &compiled)?,
            SemiNaiveRuntime.evaluate(&replay, &compiled)?
        );
    }
    println!(
        "PASS: {cuts} cuts, {rows} positive derived-row comparisons, {cuts} historical replays; no authority effect"
    );
    Ok(())
}

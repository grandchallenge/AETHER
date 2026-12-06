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
use std::io::{self, BufRead};

const DSL: &str = r#"
schema v1 {
  attr publication.head: ScalarLWW<String>
  attr publication.state: ScalarLWW<String>
  attr publication.expected: ScalarLWW<String>
  attr publication.observed: ScalarLWW<String>
  attr check.head: ScalarLWW<String>
  attr check.conclusion: ScalarLWW<String>
  attr check.publication: RefSet<Entity>
}
predicates {
  publication_head(Entity, String)
  publication_state(Entity, String)
  publication_expected(Entity, String)
  publication_observed(Entity, String)
  check_head(Entity, String)
  check_conclusion(Entity, String)
  check_publication(Entity, Entity)
  context_state(Entity, String)
  source_match(Entity, String)
  source_mismatch(Entity, String)
  source_unknown(Entity, String)
  check_bound(Entity, String)
  check_stale(Entity, String)
  check_unknown(Entity, String)
}
rules {
  context_state(p, s) <- publication_state(p, s)
  source_match(p, e) <- publication_expected(p, e), publication_observed(p, e)
  source_mismatch(p, e) <- publication_expected(p, e), publication_observed(p, o), not publication_observed(p, e), not publication_observed(p, "unknown")
  source_unknown(p, e) <- publication_expected(p, e), publication_observed(p, "unknown")
  check_bound(c, k) <- check_publication(c, p), check_head(c, h), publication_head(p, h), check_conclusion(c, k)
  check_stale(c, k) <- check_publication(c, p), check_head(c, old), publication_head(p, h), check_conclusion(c, k), not check_head(c, h), not publication_head(p, "unknown")
  check_unknown(c, k) <- check_publication(c, p), check_head(c, h), publication_head(p, "unknown"), check_conclusion(c, k)
}
materialize {
  context_state
  source_match
  source_mismatch
  source_unknown
  check_bound
  check_stale
  check_unknown
}
"#;

fn main() -> Result<(), Box<dyn Error>> {
    let mut scenarios: BTreeMap<String, Vec<Datom>> = BTreeMap::new();
    for line in io::stdin().lock().lines() {
        let line = line?;
        let f: Vec<_> = line.split('\t').collect();
        assert_eq!(f.len(), 7);
        let journal = scenarios.entry(f[0].to_owned()).or_default();
        let id: u64 = f[1].parse()?;
        assert_eq!(id, journal.len() as u64 + 1);
        let attr: u64 = f[3].parse()?;
        assert!((1..=7).contains(&attr));
        assert!(!f[5].is_empty() && f[6].len() == 64);
        journal.push(Datom {
            entity: EntityId::new(f[2].parse()?),
            attribute: AttributeId::new(attr),
            value: if attr == 7 {
                Value::Entity(EntityId::new(f[4].parse()?))
            } else {
                Value::String(f[4].into())
            },
            op: if attr == 7 {
                OperationKind::Add
            } else {
                OperationKind::Assert
            },
            element: ElementId::new(id),
            replica: ReplicaId::new(1),
            causal_context: Default::default(),
            provenance: DatomProvenance {
                source_ref: SourceRef {
                    uri: f[5].into(),
                    digest: Some(format!("sha256:{}", f[6])),
                },
                ..Default::default()
            },
            policy: None,
        });
    }
    let doc = DefaultDslParser.parse_document(DSL)?;
    let compiled = DefaultRuleCompiler.compile(&doc.schema, &doc.program)?;
    let names: BTreeMap<_, _> = doc
        .program
        .predicates
        .iter()
        .filter(|p| {
            p.name.starts_with("source_")
                || p.name == "context_state"
                || ["check_bound", "check_stale", "check_unknown"].contains(&p.name.as_str())
        })
        .map(|p| (p.id, p.name.as_str()))
        .collect();
    assert_eq!(names.len(), 7);
    let mut output = BTreeSet::new();
    for (scenario, journal) in scenarios {
        let state = MaterializedResolver.current(&doc.schema, &journal)?;
        let derived = SemiNaiveRuntime.evaluate(&state, &compiled)?;
        let explainer = InMemoryExplainer::from_derived_set(&derived);
        for row in &derived.tuples {
            let Some(name) = names.get(&row.tuple.predicate) else {
                continue;
            };
            let [Value::Entity(entity), Value::String(value)] = &row.tuple.values[..] else {
                panic!("unexpected output tuple")
            };
            let trace = explainer.explain_tuple(&row.tuple.id)?;
            let ids: BTreeSet<_> = trace
                .tuples
                .iter()
                .flat_map(|t| t.metadata.source_datom_ids.iter().map(|e| e.0))
                .collect();
            assert!(!ids.is_empty());
            assert!(ids.iter().all(|&i| i > 0 && i <= journal.len() as u64));
            let support = ids.iter().map(u64::to_string).collect::<Vec<_>>().join(",");
            assert!(output.insert(format!(
                "{scenario}\t{}\t{name}\t{value}\t{support}",
                entity.0
            )));
        }
    }
    for line in output {
        println!("{line}");
    }
    Ok(())
}

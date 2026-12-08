use aether_ast::{
    AttributeId, Datom, DatomProvenance, ElementId, EntityId, OperationKind, PolicyContext,
    PolicyEnvelope, PolicyScope, ReplicaId, SourceRef, TemporalView, Value,
};
use aether_explain::{Explainer, InMemoryExplainer};
use aether_resolver::{MaterializedResolver, Resolver};
use aether_rules::{DefaultDslParser, DefaultRuleCompiler, DslParser, ScopedRuleCompiler};
use aether_runtime::{ScopedRuleRuntime, SemiNaiveRuntime};
use std::{
    collections::{BTreeMap, BTreeSet},
    error::Error,
    io::{self, Read, Write},
};

const HEADER: &str = r#"
schema v1 {
 attr request.role: ScalarLWW<String>
 attr request.capability: ScalarLWW<String>
 attr request.kind: ScalarLWW<String>
 attr request.available: ScalarLWW<String>
}
predicates {
 request_role(Entity,String)
 request_capability(Entity,String)
 request_kind(Entity,String)
 request_available(Entity,String)
 rendezvous_candidate(Entity,Entity)
}
rules {
 rendezvous_candidate(n,o) <- request_role(n,"NEED"), request_role(o,"OFFER"), request_capability(n,c), request_capability(o,c), request_kind(n,k), request_kind(o,k), request_available(n,"yes"), request_available(o,"yes")
}
materialize {
 rendezvous_candidate
}
"#;
type Proof = BTreeSet<u64>;
type Answers = BTreeMap<Vec<String>, Proof>;
#[derive(Clone)]
struct Fact {
    id: u64,
    e: u64,
    a: u64,
    v: String,
    uri: String,
    digest: String,
    restricted: bool,
}
fn is_ref(_: u64) -> bool {
    false
}
fn parse(s: &str) -> Fact {
    let f: Vec<_> = s.split('\t').collect();
    assert_eq!(f.len(), 7);
    Fact {
        id: f[0].parse().unwrap(),
        e: f[1].parse().unwrap(),
        a: f[2].parse().unwrap(),
        v: f[3].into(),
        uri: f[4].into(),
        digest: f[5].into(),
        restricted: f[6] == "1",
    }
}
fn datom(f: &Fact) -> Datom {
    Datom {
        entity: EntityId::new(f.e),
        attribute: AttributeId::new(f.a),
        value: if is_ref(f.a) {
            Value::Entity(EntityId::new(f.v.parse().unwrap()))
        } else {
            Value::String(f.v.clone())
        },
        op: if is_ref(f.a) {
            OperationKind::Add
        } else {
            OperationKind::Assert
        },
        element: ElementId::new(f.id),
        replica: ReplicaId::new(1),
        causal_context: Default::default(),
        provenance: DatomProvenance {
            source_ref: SourceRef {
                uri: f.uri.clone(),
                digest: Some(format!("sha256:{}", f.digest)),
            },
            ..Default::default()
        },
        policy: f.restricted.then(|| PolicyEnvelope {
            capabilities: vec!["sr01-permitted".into()],
            visibilities: vec![],
        }),
    }
}
fn key(name: &str, entities: &[u64], extra: Option<&str>) -> Vec<String> {
    let mut k = vec![name.into()];
    k.extend(entities.iter().map(u64::to_string));
    if let Some(s) = extra {
        k.push(s.into())
    }
    k
}

fn native(facts: &[Fact], permit: bool) -> Result<Answers, Box<dyn Error>> {
    let scope = if permit {
        PolicyScope::new(PolicyContext {
            capabilities: vec!["sr01-permitted".into()],
            visibilities: vec![],
        })
    } else {
        PolicyScope::public()
    };
    let journal: Vec<_> = facts.iter().map(datom).collect();
    let visible: Proof = facts
        .iter()
        .filter(|f| permit || !f.restricted)
        .map(|f| f.id)
        .collect();
    let doc = DefaultDslParser.parse_document(HEADER)?;
    let program = DefaultRuleCompiler.compile_scoped(&doc.schema, &doc.program, scope.clone())?;
    let snap =
        MaterializedResolver.replay_scoped(&doc.schema, &journal, TemporalView::Current, scope)?;
    let bundle = SemiNaiveRuntime.evaluate_scoped(snap, program)?;
    let explainer = InMemoryExplainer::from_derived_set(bundle.derived());
    let names: BTreeMap<_, _> = doc
        .program
        .predicates
        .iter()
        .map(|p| (p.id, p.name.as_str()))
        .collect();
    let mut out = Answers::new();
    for t in &bundle.derived().tuples {
        if names[&t.tuple.predicate] != "rendezvous_candidate" {
            continue;
        }
        let entities: Vec<_> = t
            .tuple
            .values
            .iter()
            .map(|v| match v {
                Value::Entity(e) => e.0,
                _ => panic!("unexpected value"),
            })
            .collect();
        let trace = explainer.explain_tuple(&t.tuple.id)?;
        let proof: Proof = trace
            .tuples
            .iter()
            .flat_map(|t| t.metadata.source_datom_ids.iter().map(|e| e.0))
            .collect();
        assert!(!proof.is_empty() && proof.is_subset(&visible));
        assert!(out
            .insert(key("rendezvous_candidate", &entities, None), proof)
            .is_none());
    }
    Ok(out)
}
fn direct(facts: &[Fact], permit: bool) -> Answers {
    let mut by_entity = BTreeMap::<u64, BTreeMap<u64, &Fact>>::new();
    for f in facts.iter().filter(|f| permit || !f.restricted) {
        assert!(by_entity.entry(f.e).or_default().insert(f.a, f).is_none());
    }
    let mut offers = BTreeMap::<(&str, &str), Vec<(u64, &BTreeMap<u64, &Fact>)>>::new();
    for (&id, row) in &by_entity {
        if row.len() == 4 && row[&1].v == "OFFER" && row[&4].v == "yes" {
            offers
                .entry((&row[&2].v, &row[&3].v))
                .or_default()
                .push((id, row));
        }
    }
    let mut out = Answers::new();
    for (&id, row) in &by_entity {
        if row.len() != 4 || row[&1].v != "NEED" || row[&4].v != "yes" {
            continue;
        }
        if let Some(matches) = offers.get(&(row[&2].v.as_str(), row[&3].v.as_str())) {
            for &(oid, offer) in matches {
                let p = row.values().chain(offer.values()).map(|f| f.id).collect();
                out.insert(key("rendezvous_candidate", &[id, oid], None), p);
            }
        }
    }
    out
}
fn main() -> Result<(), Box<dyn Error>> {
    let mode = std::env::args().nth(1).expect("native or direct");
    assert!(mode == "native" || mode == "direct");
    let mut input = String::new();
    io::stdin().read_to_string(&mut input)?;
    let mut out = io::BufWriter::new(io::stdout().lock());
    for block in input.split("end\n").filter(|b| !b.is_empty()) {
        let (h, body) = block.split_once('\n').unwrap();
        let f: Vec<_> = h.split('\t').collect();
        assert_eq!(f[0], "case");
        let facts: Vec<_> = body.lines().map(parse).collect();
        let permit = f[2] == "1";
        let answers = if mode == "native" {
            native(&facts, permit)?
        } else {
            direct(&facts, permit)
        };
        for (k, p) in answers {
            writeln!(
                out,
                "{}\t{}\t{}",
                f[1],
                k.join("\t"),
                p.iter().map(u64::to_string).collect::<Vec<_>>().join(",")
            )?;
        }
    }
    out.flush()?;
    Ok(())
}

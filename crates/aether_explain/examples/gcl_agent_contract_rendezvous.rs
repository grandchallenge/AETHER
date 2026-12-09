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
 attr contract.role: ScalarLWW<String>
 attr contract.method: RefSet<Entity>
 attr contract.domain: ScalarLWW<String>
 attr contract.evidence: ScalarLWW<String>
 attr contract.bridge: ScalarLWW<String>
 attr contract.identity: ScalarLWW<String>
}
predicates {
 contract_role(Entity,String)
 contract_method(Entity,Entity)
 contract_domain(Entity,String)
 contract_evidence(Entity,String)
 contract_bridge(Entity,String)
 contract_identity(Entity,String)
 pair(Entity,Entity)
 method_lead(Entity,Entity,Entity)
 unresolved_bridge(Entity,Entity)
 unresolved_evidence(Entity,Entity)
 full_candidate(Entity,Entity)
}
rules {
 pair(n,o) <- contract_role(n,"NEED"), contract_role(o,"OFFER"), contract_identity(n,"bound"), contract_identity(o,"bound")
 method_lead(n,o,m) <- pair(n,o), contract_method(n,m), contract_method(o,m)
 unresolved_bridge(n,o) <- pair(n,o), contract_bridge(o,"unknown")
 unresolved_evidence(n,o) <- pair(n,o), contract_evidence(o,"unknown")
 full_candidate(n,o) <- pair(n,o), contract_domain(n,d), contract_domain(o,d), contract_bridge(o,"verified"), contract_evidence(o,"complete"), contract_evidence(n,"complete")
}
materialize {
 method_lead
 unresolved_bridge
 unresolved_evidence
 full_candidate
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
fn is_ref(a: u64) -> bool {
    a == 2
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
        let name = names[&t.tuple.predicate];
        if ![
            "method_lead",
            "unresolved_bridge",
            "unresolved_evidence",
            "full_candidate",
        ]
        .contains(&name)
        {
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
        assert!(out.insert(key(name, &entities, None), proof).is_none());
    }
    Ok(out)
}
fn direct(facts: &[Fact], permit: bool) -> Answers {
    let mut by_entity = BTreeMap::<u64, BTreeMap<u64, &Fact>>::new();
    let mut methods = BTreeMap::<u64, BTreeMap<u64, &Fact>>::new();
    for f in facts.iter().filter(|f| permit || !f.restricted) {
        if f.a == 2 {
            assert!(methods
                .entry(f.e)
                .or_default()
                .insert(f.v.parse().unwrap(), f)
                .is_none());
        } else {
            assert!(by_entity.entry(f.e).or_default().insert(f.a, f).is_none());
        }
    }
    let mut out = Answers::new();
    for (&n, nr) in &by_entity {
        if nr[&1].v != "NEED" || nr[&6].v != "bound" {
            continue;
        }
        for (&o, or) in &by_entity {
            if or[&1].v != "OFFER" || or[&6].v != "bound" {
                continue;
            }
            let base = Proof::from([nr[&1].id, or[&1].id, nr[&6].id, or[&6].id]);
            for (m, f) in methods.get(&n).into_iter().flatten() {
                if let Some(g) = methods.get(&o).and_then(|x| x.get(m)) {
                    let mut p = base.clone();
                    p.extend([f.id, g.id]);
                    out.insert(key("method_lead", &[n, o, *m], None), p);
                }
            }
            for (a, label) in [(4, "unresolved_evidence"), (5, "unresolved_bridge")] {
                if or[&a].v == "unknown" {
                    let mut p = base.clone();
                    p.insert(or[&a].id);
                    out.insert(key(label, &[n, o], None), p);
                }
            }
            if nr[&3].v == or[&3].v
                && or[&5].v == "verified"
                && or[&4].v == "complete"
                && nr[&4].v == "complete"
            {
                let mut p = base.clone();
                p.extend([nr[&3].id, or[&3].id, or[&5].id, or[&4].id, nr[&4].id]);
                out.insert(key("full_candidate", &[n, o], None), p);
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

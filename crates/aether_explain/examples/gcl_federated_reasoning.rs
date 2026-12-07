use aether_ast::{
    AttributeId, Datom, DatomProvenance, ElementId, EntityId, OperationKind, PolicyContext,
    PolicyEnvelope, PolicyScope, ReplicaId, SourceRef, TemporalView, Value,
};
use aether_explain::{Explainer, InMemoryExplainer};
use aether_resolver::{MaterializedResolver, Resolver};
use aether_rules::{DefaultDslParser, DefaultRuleCompiler, DslParser, ScopedRuleCompiler};
use aether_runtime::{ScopedRuleRuntime, SemiNaiveRuntime};
use std::{
    collections::{BTreeMap, BTreeSet, VecDeque},
    error::Error,
    io::{self, Read, Write},
    time::Instant,
};
const HEADER: &str = r#"
schema v1 {
 attr lemma.next: RefSet<Entity>
 attr lemma.seed: ScalarLWW<String>
 attr lemma.source: RefSet<Entity>
 attr source.merge: ScalarLWW<String>
 attr publication.source: RefSet<Entity>
 attr publication.expected: ScalarLWW<String>
 attr publication.head: ScalarLWW<String>
 attr check.publication: RefSet<Entity>
 attr check.head: ScalarLWW<String>
 attr check.conclusion: ScalarLWW<String>
 attr publication.covers: RefSet<Entity>
}
predicates {
 lemma_next(Entity,Entity)
 lemma_seed(Entity,String)
 lemma_source(Entity,Entity)
 source_merge(Entity,String)
 publication_source(Entity,Entity)
 publication_expected(Entity,String)
 publication_head(Entity,String)
 check_publication(Entity,Entity)
 check_head(Entity,String)
 check_conclusion(Entity,String)
 publication_covers(Entity,Entity)
 reach(Entity,Entity)
 coverage(Entity,Entity)
 impact(Entity,Entity)
 applicable(Entity,Entity,String)
 unknown_evidence(Entity,Entity)
}
"#;
const COVER:&str="coverage(l,p) <- lemma_source(l,s), publication_source(p,s), source_merge(s,m), publication_expected(p,m), publication_covers(p,l)\n";
const IMPACT:&str="reach(r,r) <- lemma_seed(r,\"root\")\nreach(r,b) <- reach(r,a), lemma_next(a,b)\nimpact(r,p) <- reach(r,l), coverage(l,p)\n";
const EVIDENCE:&str="applicable(r,c,k) <- impact(r,p), check_publication(c,p), check_head(c,h), publication_head(p,h), check_conclusion(c,k)\nunknown_evidence(r,p) <- impact(r,p), publication_head(p,\"unknown\")\n";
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
    [1, 3, 5, 8, 11].contains(&a)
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
            capabilities: vec!["fr01-permitted".into()],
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
fn union(a: &Proof, b: &Proof) -> Proof {
    a.union(b).copied().collect()
}
#[derive(Default)]
struct Profile {
    eval_ns: u128,
    rows: usize,
    evals: usize,
}
fn native(
    facts: &[Fact],
    permit: bool,
    shared: bool,
    pr: &mut Profile,
) -> Result<Answers, Box<dyn Error>> {
    let scope = if permit {
        PolicyScope::new(PolicyContext {
            capabilities: vec!["fr01-permitted".into()],
            visibilities: vec![],
        })
    } else {
        PolicyScope::public()
    };
    let journal: Vec<_> = facts.iter().map(datom).collect();
    let visible: BTreeSet<_> = facts
        .iter()
        .filter(|f| permit || !f.restricted)
        .map(|f| f.id)
        .collect();
    let groups: Vec<(&str, &str, &str)> = if shared {
        vec![(
            IMPACT,
            EVIDENCE,
            "coverage\n impact\n applicable\n unknown_evidence",
        )]
    } else {
        vec![
            ("", "", "coverage"),
            (IMPACT, "", "impact"),
            (IMPACT, EVIDENCE, "applicable\n unknown_evidence"),
        ]
    };
    let mut out = Answers::new();
    for (impact, evidence, outputs) in groups {
        let dsl = format!(
            "{HEADER}\nrules {{\n{COVER}{impact}{evidence}}}\nmaterialize {{\n{outputs}\n}}"
        );
        let doc = DefaultDslParser.parse_document(&dsl)?;
        let program =
            DefaultRuleCompiler.compile_scoped(&doc.schema, &doc.program, scope.clone())?;
        let snap = MaterializedResolver.replay_scoped(
            &doc.schema,
            &journal,
            TemporalView::Current,
            scope.clone(),
        )?;
        let start = Instant::now();
        let bundle = SemiNaiveRuntime.evaluate_scoped(snap, program)?;
        pr.eval_ns += start.elapsed().as_nanos();
        pr.evals += 1;
        pr.rows += bundle.derived().tuples.len();
        let explainer = InMemoryExplainer::from_derived_set(bundle.derived());
        let names: BTreeMap<_, _> = doc
            .program
            .predicates
            .iter()
            .map(|p| (p.id, p.name.as_str()))
            .collect();
        for t in &bundle.derived().tuples {
            let name = names[&t.tuple.predicate];
            if !outputs.split_whitespace().any(|n| n == name) {
                continue;
            }
            let mut k = vec![name.into()];
            for v in &t.tuple.values {
                k.push(match v {
                    Value::Entity(e) => e.0.to_string(),
                    Value::String(s) => s.clone(),
                    _ => panic!("value"),
                });
            }
            let trace = explainer.explain_tuple(&t.tuple.id)?;
            let proof: Proof = trace
                .tuples
                .iter()
                .flat_map(|t| t.metadata.source_datom_ids.iter().map(|e| e.0))
                .collect();
            assert!(
                !proof.is_empty() && proof.is_subset(&visible),
                "hidden support"
            );
            assert!(out.insert(k, proof).is_none());
        }
    }
    Ok(out)
}
fn direct(facts: &[Fact], permit: bool) -> Answers {
    let mut by_attr: BTreeMap<u64, Vec<&Fact>> = BTreeMap::new();
    let mut index = BTreeMap::new();
    for f in facts.iter().filter(|f| permit || !f.restricted) {
        by_attr.entry(f.a).or_default().push(f);
        assert!(index.insert((f.e, f.a, f.v.as_str()), f.id).is_none());
    }
    let rows = |a| by_attr.get(&a).into_iter().flatten().copied();
    let mut cover = BTreeMap::<u64, Vec<(u64, Proof)>>::new();
    let mut out = Answers::new();
    let merge: BTreeMap<_, _> = rows(4).map(|f| (f.e, f)).collect();
    let expected: BTreeMap<_, _> = rows(6).map(|f| (f.e, f)).collect();
    let heads: BTreeMap<_, _> = rows(7).map(|f| (f.e, f)).collect();
    let check_heads: BTreeMap<_, _> = rows(9).map(|f| (f.e, f)).collect();
    let conclusions: BTreeMap<_, _> = rows(10).map(|f| (f.e, f)).collect();
    for l in rows(3) {
        let sid = l.v.parse::<u64>().unwrap();
        for p in rows(5).filter(|p| p.v == l.v) {
            if let (Some(m), Some(x), Some(g)) = (
                merge.get(&sid),
                expected.get(&p.e),
                index.get(&(p.e, 11, l.e.to_string().as_str())),
            ) {
                if m.v == x.v {
                    let proof = Proof::from([l.id, p.id, m.id, x.id, *g]);
                    cover.entry(l.e).or_default().push((p.e, proof.clone()));
                    out.insert(key("coverage", &[l.e, p.e], None), proof);
                }
            }
        }
    }
    let mut adj: BTreeMap<u64, Vec<(u64, u64)>> = BTreeMap::new();
    for e in rows(1) {
        adj.entry(e.e)
            .or_default()
            .push((e.v.parse().unwrap(), e.id));
    }
    let mut impact = BTreeMap::<u64, Vec<(u64, Proof)>>::new();
    for root in rows(2) {
        let r = root.e;
        let mut visited = BTreeMap::from([(r, Proof::from([root.id]))]);
        let mut todo = VecDeque::from([r]);
        let mut publications = BTreeMap::new();
        while let Some(a) = todo.pop_front() {
            let proof = visited[&a].clone();
            for (p, c) in cover.get(&a).into_iter().flatten() {
                publications.entry(*p).or_insert_with(|| union(&proof, c));
            }
            for (b, id) in adj.get(&a).into_iter().flatten() {
                if !visited.contains_key(b) {
                    let mut path = proof.clone();
                    path.insert(*id);
                    visited.insert(*b, path);
                    todo.push_back(*b);
                }
            }
        }
        for (p, proof) in publications {
            out.insert(key("impact", &[r, p], None), proof.clone());
            impact.entry(p).or_default().push((r, proof));
        }
    }
    for (p, rs) in impact {
        let Some(head) = heads.get(&p) else { continue };
        for (r, proof) in rs {
            if head.v == "unknown" {
                let mut support = proof.clone();
                support.insert(head.id);
                out.insert(key("unknown_evidence", &[r, p], None), support);
            }
            for c in rows(8).filter(|c| c.v == p.to_string()) {
                if let (Some(h), Some(k)) = (check_heads.get(&c.e), conclusions.get(&c.e)) {
                    if h.v == head.v {
                        let mut support = proof.clone();
                        support.extend([head.id, c.id, h.id, k.id]);
                        out.insert(key("applicable", &[r, c.e], Some(&k.v)), support);
                    }
                }
            }
        }
    }
    out
}
fn main() -> Result<(), Box<dyn Error>> {
    let mode = std::env::args().nth(1).expect("mode");
    assert!(["native-separate", "native-shared", "direct-shared"].contains(&mode.as_str()));
    let mut input = String::new();
    io::stdin().read_to_string(&mut input)?;
    let mut out = io::BufWriter::new(io::stdout().lock());
    let mut profile = Profile::default();
    for block in input.split("end\n").filter(|b| !b.is_empty()) {
        let (h, body) = block.split_once('\n').unwrap();
        let f: Vec<_> = h.split('\t').collect();
        assert_eq!(f[0], "case");
        let facts: Vec<_> = body.lines().map(parse).collect();
        let permit = f[2] == "1";
        let answers = if mode == "direct-shared" {
            direct(&facts, permit)
        } else {
            native(&facts, permit, mode == "native-shared", &mut profile)?
        };
        for i in 0..5 {
            for (k, p) in &answers {
                writeln!(
                    out,
                    "{}\t{}\t{}\t{}",
                    f[1],
                    i,
                    k.join("\t"),
                    p.iter().map(u64::to_string).collect::<Vec<_>>().join(",")
                )?;
            }
        }
    }
    out.flush()?;
    eprintln!(
        "{{\"eval_ns\":{},\"rows\":{},\"evals\":{}}}",
        profile.eval_ns, profile.rows, profile.evals
    );
    Ok(())
}

use aether_ast::{
    AttributeId, Datom, DatomProvenance, ElementId, EntityId, OperationKind, ReplicaId, SourceRef,
    Value,
};
use aether_explain::{Explainer, InMemoryExplainer};
use aether_resolver::{MaterializedResolver, Resolver};
use aether_rules::{DefaultDslParser, DefaultRuleCompiler, DslParser, RuleCompiler};
use aether_runtime::{RuleRuntime, SemiNaiveRuntime};
use std::{
    collections::{BTreeMap, BTreeSet, VecDeque},
    error::Error,
    io::{self, Read, Write},
    time::Instant,
};

const ROOTS: [&str; 8] = [
    "L006", "L016", "L017", "L019", "L023", "L027", "L030", "L033",
];
const FULL: &str = r#"
schema v1 {
  attr obligation.next: RefSet<Entity>
  attr obligation.seed: ScalarLWW<String>
}
predicates {
  obligation_next(Entity, Entity)
  obligation_seed(Entity, String)
  downstream(Entity, Entity)
}
rules {
  downstream(a,b) <- obligation_next(a,b)
  downstream(a,c) <- downstream(a,b), obligation_next(b,c)
}
materialize {
  downstream
}
"#;
const DEMAND: &str = r#"
schema v1 {
  attr obligation.next: RefSet<Entity>
  attr obligation.seed: ScalarLWW<String>
}
predicates {
  obligation_next(Entity, Entity)
  obligation_seed(Entity, String)
  downstream(Entity, Entity)
}
rules {
  downstream(a,b) <- obligation_seed(a,"query"), obligation_next(a,b)
  downstream(a,c) <- downstream(a,b), obligation_next(b,c)
}
materialize {
  downstream
}
"#;
type Edge = (String, String);
type Adj = BTreeMap<String, BTreeSet<String>>;
type Paths = BTreeMap<String, Vec<Edge>>;
type Cache = BTreeMap<String, Paths>;
type Active = BTreeMap<Edge, (String, u64)>;
#[derive(Default)]
struct Profile {
    maintenance: u128,
    resolve: u128,
    eval: u128,
    explain: u128,
    output: u128,
    dirty: usize,
    reused: usize,
    adds: usize,
    removes: usize,
    rows: usize,
    evaluations: usize,
}
fn paths(a: &Adj, root: &str) -> Paths {
    let mut todo = VecDeque::from([root.to_owned()]);
    let mut paths = Paths::from([(root.to_owned(), Vec::new())]);
    while let Some(u) = todo.pop_front() {
        for v in a.get(&u).into_iter().flatten() {
            if !paths.contains_key(v) {
                let mut p = paths[&u].clone();
                p.push((u.clone(), v.clone()));
                paths.insert(v.clone(), p);
                todo.push_back(v.clone());
            }
        }
    }
    paths.remove(root);
    paths
}
fn adjacency(edges: &BTreeSet<Edge>) -> Adj {
    let mut a = Adj::new();
    for (u, v) in edges {
        a.entry(u.clone()).or_default().insert(v.clone());
    }
    a
}
fn intern(ids: &mut BTreeMap<String, u64>, key: &str) -> u64 {
    let next = ids.len() as u64 + 1;
    *ids.entry(key.into()).or_insert(next)
}
fn datom(
    entity: u64,
    attribute: u64,
    value: Value,
    op: OperationKind,
    id: u64,
    uri: &str,
    digest: &str,
) -> Datom {
    Datom {
        entity: EntityId::new(entity),
        attribute: AttributeId::new(attribute),
        value,
        op,
        element: ElementId::new(id),
        replica: ReplicaId::new(1),
        causal_context: Default::default(),
        provenance: DatomProvenance {
            source_ref: SourceRef {
                uri: uri.into(),
                digest: Some(format!("sha256:{digest}")),
            },
            ..Default::default()
        },
        policy: None,
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let mode = std::env::args().nth(1).expect("mode");
    assert!(["full-native", "demand-reuse", "direct-reuse"].contains(&mode.as_str()));
    let native = mode != "direct-reuse";
    let demand = mode == "demand-reuse";
    let mut input = String::new();
    io::stdin().read_to_string(&mut input)?;
    let mut out = io::BufWriter::new(io::stdout().lock());
    let started = Instant::now();
    let program = if native {
        Some(DefaultDslParser.parse_document(if demand { DEMAND } else { FULL })?)
    } else {
        None
    };
    let compiled = program
        .as_ref()
        .map(|p| DefaultRuleCompiler.compile(&p.schema, &p.program))
        .transpose()?;
    let mut profile = Profile {
        maintenance: started.elapsed().as_nanos(),
        ..Default::default()
    };
    let mut active = Active::new();
    let mut prev = BTreeSet::<Edge>::new();
    let mut ids = BTreeMap::<String, u64>::new();
    let mut journal = Vec::<Datom>::new();
    let mut cache = Cache::new();
    let mut adj = Adj::new();
    for block in input.split("end\n").filter(|x| !x.is_empty()) {
        let t = Instant::now();
        let (header, body) = block.split_once('\n').unwrap();
        let h: Vec<_> = header.split('\t').collect();
        assert_eq!(h[0], "cut");
        let mut nodes = BTreeMap::<String, String>::new();
        let mut edges = BTreeSet::<Edge>::new();
        for line in body.lines() {
            let f: Vec<_> = line.split('\t').collect();
            match f[0] {
                "node" => assert!(nodes.insert(f[1].into(), f[2].into()).is_none()),
                "edge" => assert!(edges.insert((f[1].into(), f[2].into()))),
                _ => panic!("row"),
            }
        }
        let changed: BTreeSet<_> = prev.symmetric_difference(&edges).cloned().collect();
        let roots: Vec<_> = ROOTS
            .iter()
            .map(|r| format!("HC-R021-{r}"))
            .filter(|r| nodes.contains_key(r))
            .collect();
        let dirty: BTreeSet<_> = roots
            .iter()
            .filter(|r| {
                mode == "full-native"
                    || !cache.contains_key(*r)
                    || changed
                        .iter()
                        .any(|(a, _)| a == *r || cache[*r].contains_key(a))
            })
            .cloned()
            .collect();
        profile.dirty += dirty.len();
        profile.reused += roots.len() - dirty.len();
        cache.retain(|r, _| nodes.contains_key(r) && !dirty.contains(r));
        for edge in prev.difference(&edges) {
            profile.removes += 1;
            active.remove(edge).expect("remove active edge");
            if native {
                let a = ids[&edge.0];
                let b = ids[&edge.1];
                journal.push(datom(
                    a,
                    1,
                    Value::Entity(EntityId::new(b)),
                    OperationKind::Remove,
                    journal.len() as u64 + 1,
                    h[2],
                    h[3],
                ));
            } else {
                assert!(adj.get_mut(&edge.0).unwrap().remove(&edge.1));
            }
        }
        for edge in edges.difference(&prev) {
            profile.adds += 1;
            let id = if native { journal.len() as u64 + 1 } else { 0 };
            assert!(active.insert(edge.clone(), (h[1].into(), id)).is_none());
            if native {
                let a = intern(&mut ids, &edge.0);
                let b = intern(&mut ids, &edge.1);
                journal.push(datom(
                    a,
                    1,
                    Value::Entity(EntityId::new(b)),
                    OperationKind::Add,
                    id,
                    h[2],
                    h[3],
                ));
            } else {
                assert!(adj
                    .entry(edge.0.clone())
                    .or_default()
                    .insert(edge.1.clone()));
            }
        }
        assert_eq!(active.len(), edges.len());
        // Verify every reused witness against active edge identity. All changed
        // edge tails in a root's prior reachable region invalidate that root.
        for p in cache.values() {
            for path in p.values() {
                assert!(path
                    .iter()
                    .all(|e| active.contains_key(e) && !changed.contains(e)));
            }
        }
        profile.maintenance += t.elapsed().as_nanos();
        if !dirty.is_empty() {
            if let (Some(doc), Some(comp)) = (&program, &compiled) {
                let t = Instant::now();
                let mut temporary = journal.clone();
                if demand {
                    for root in &dirty {
                        let a = intern(&mut ids, root);
                        temporary.push(datom(
                            a,
                            2,
                            Value::String("query".into()),
                            OperationKind::Assert,
                            temporary.len() as u64 + 1,
                            "urn:gcl:fii-kr02:query-seed",
                            h[3],
                        ));
                    }
                }
                let state = MaterializedResolver.current(&doc.schema, &temporary)?;
                profile.resolve += t.elapsed().as_nanos();
                let t = Instant::now();
                let derived = SemiNaiveRuntime.evaluate(&state, comp)?;
                profile.eval += t.elapsed().as_nanos();
                profile.evaluations += 1;
                profile.rows += derived.tuples.len();
                let t = Instant::now();
                let explainer = InMemoryExplainer::from_derived_set(&derived);
                let predicate = doc
                    .program
                    .predicates
                    .iter()
                    .find(|p| p.name == "downstream")
                    .unwrap()
                    .id;
                let reverse: BTreeMap<_, _> = ids.iter().map(|(k, v)| (*v, k.clone())).collect();
                let active_ids: BTreeMap<_, _> =
                    active.iter().map(|(e, (_, id))| (*id, e.clone())).collect();
                for root in &dirty {
                    cache.insert(root.clone(), Paths::new());
                }
                for row in derived
                    .tuples
                    .iter()
                    .filter(|t| t.tuple.predicate == predicate)
                {
                    let [Value::Entity(a), Value::Entity(b)] = &row.tuple.values[..] else {
                        panic!("tuple")
                    };
                    let root = &reverse[&a.0];
                    if !dirty.contains(root) {
                        continue;
                    }
                    let target = &reverse[&b.0];
                    let trace = explainer.explain_tuple(&row.tuple.id)?;
                    let mut support = BTreeSet::new();
                    for id in trace
                        .tuples
                        .iter()
                        .flat_map(|t| t.metadata.source_datom_ids.iter().map(|e| e.0))
                    {
                        if id > journal.len() as u64 {
                            let seed = &temporary[(id - 1) as usize];
                            assert!(
                                demand
                                    && seed.attribute == AttributeId::new(2)
                                    && seed.entity == *a
                            );
                        } else {
                            support.insert(
                                active_ids
                                    .get(&id)
                                    .expect("native proof cited inactive evidence")
                                    .clone(),
                            );
                        }
                    }
                    assert!(!support.is_empty() && support.is_subset(&edges));
                    let mut p = paths(&adjacency(&support), root);
                    assert!(cache
                        .get_mut(root)
                        .unwrap()
                        .insert(
                            target.clone(),
                            p.remove(target).expect("native support path")
                        )
                        .is_none());
                }
                profile.explain += t.elapsed().as_nanos();
            } else {
                let t = Instant::now();
                for root in &dirty {
                    cache.insert(root.clone(), paths(&adj, root));
                }
                profile.explain += t.elapsed().as_nanos();
            }
        }
        let t = Instant::now();
        for round in 0..5 {
            for r in ROOTS {
                let root = format!("HC-R021-{r}");
                for family in ["all", "open", "unknown"] {
                    if let Some(status) = nodes.get(&root) {
                        writeln!(out, "{}\t{round}\t{root}\t{family}\troot\t{status}", h[1])?;
                        for (target, path) in &cache[&root] {
                            let s = &nodes[target];
                            if family != "all" && family != s {
                                continue;
                            }
                            let witness = path
                                .iter()
                                .map(|e| format!("{}>{}@{}", e.0, e.1, active[e].0))
                                .collect::<Vec<_>>()
                                .join(",");
                            writeln!(
                                out,
                                "{}\t{round}\t{root}\t{family}\t{target}\t{s}\t{witness}",
                                h[1]
                            )?;
                        }
                    } else {
                        writeln!(out, "{}\t{round}\t{root}\t{family}\tunknown", h[1])?;
                    }
                    writeln!(out, "{}\t{round}\t{root}\t{family}\tend", h[1])?;
                }
            }
        }
        profile.output += t.elapsed().as_nanos();
        prev = edges;
    }
    out.flush()?;
    eprintln!("{{\"maintenance_ns\":{},\"resolve_ns\":{},\"eval_ns\":{},\"explain_ns\":{},\"output_ns\":{},\"dirty\":{},\"reused\":{},\"adds\":{},\"removes\":{},\"rows\":{},\"evaluations\":{}}}",profile.maintenance,profile.resolve,profile.eval,profile.explain,profile.output,profile.dirty,profile.reused,profile.adds,profile.removes,profile.rows,profile.evaluations);
    Ok(())
}

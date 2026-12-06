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
};
const ROOTS: [&str; 8] = [
    "L006", "L016", "L017", "L019", "L023", "L027", "L030", "L033",
];
const DSL: &str = r#"
schema v1 {
  attr obligation.next: RefSet<Entity>
}
predicates {
  obligation_next(Entity, Entity)
  downstream(Entity, Entity)
}
rules {
  downstream(a,b) <- obligation_next(a,b)
  downstream(a,c) <- obligation_next(a,b), downstream(b,c)
}
materialize {
  downstream
}
"#;
type Edge = (String, String);
type Adj = BTreeMap<String, Vec<String>>;
struct Snapshot {
    nodes: BTreeMap<String, String>,
    edges: BTreeSet<Edge>,
}
fn parse(lines: &str) -> Snapshot {
    let mut nodes = BTreeMap::new();
    let mut edges = BTreeSet::new();
    for l in lines.lines() {
        let f: Vec<_> = l.split('\t').collect();
        match f[0] {
            "node" => assert!(nodes.insert(f[1].into(), f[2].into()).is_none()),
            "edge" => assert!(edges.insert((f[1].into(), f[2].into()))),
            _ => panic!("invalid row"),
        }
    }
    Snapshot { nodes, edges }
}
fn adjacency(edges: &BTreeSet<Edge>) -> Adj {
    let mut a = Adj::new();
    for (u, v) in edges {
        a.entry(u.clone()).or_default().push(v.clone())
    }
    a
}
fn paths(a: &Adj, root: &str) -> BTreeMap<String, Vec<Edge>> {
    let mut todo = VecDeque::from([root.to_owned()]);
    let mut paths = BTreeMap::from([(root.to_owned(), Vec::<Edge>::new())]);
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
fn answer(
    snapshot: &Snapshot,
    root: &str,
    p: BTreeMap<String, Vec<Edge>>,
    first: &BTreeMap<Edge, String>,
) -> Vec<String> {
    let Some(status) = snapshot.nodes.get(root) else {
        assert!(p.is_empty());
        return vec!["unknown".into()];
    };
    let mut rows = vec![format!("root\t{status}")];
    for (target, path) in p {
        let witness = path
            .iter()
            .map(|e| format!("{}>{}@{}", e.0, e.1, first[e]))
            .collect::<Vec<_>>()
            .join(",");
        rows.push(format!("{target}\t{}\t{witness}", snapshot.nodes[&target]));
    }
    rows
}
fn main() -> Result<(), Box<dyn Error>> {
    let mode = std::env::args().nth(1).expect("mode");
    assert!(["cold", "retained-direct", "retained-aether"].contains(&mode.as_str()));
    let mut input = String::new();
    io::stdin().read_to_string(&mut input)?;
    let mut out = io::BufWriter::new(io::stdout().lock());
    let program = if mode == "retained-aether" {
        Some(DefaultDslParser.parse_document(DSL)?)
    } else {
        None
    };
    let compiled = program
        .as_ref()
        .map(|p| DefaultRuleCompiler.compile(&p.schema, &p.program))
        .transpose()?;
    let mut first = BTreeMap::<Edge, String>::new();
    let mut ids = BTreeMap::<String, u64>::new();
    let mut journal = Vec::<Datom>::new();
    let mut edge_by_id = Vec::<Edge>::new();
    for block in input.split("end\n").filter(|x| !x.is_empty()) {
        let (header, body) = block.split_once('\n').unwrap();
        let h: Vec<_> = header.split('\t').collect();
        assert_eq!(h[0], "cut");
        // All modes account for first observed edge identity; cold reconstructs
        // its query graph every time rather than retaining adjacency or answers.
        let snap = parse(body);
        for edge in &snap.edges {
            if first.contains_key(edge) {
                continue;
            }
            first.insert(edge.clone(), h[1].into());
            if program.is_some() {
                let next = ids.len() as u64 + 1;
                let a = *ids.entry(edge.0.clone()).or_insert(next);
                let next = ids.len() as u64 + 1;
                let b = *ids.entry(edge.1.clone()).or_insert(next);
                journal.push(Datom {
                    entity: EntityId::new(a),
                    attribute: AttributeId::new(1),
                    value: Value::Entity(EntityId::new(b)),
                    op: OperationKind::Add,
                    element: ElementId::new(journal.len() as u64 + 1),
                    replica: ReplicaId::new(1),
                    causal_context: Default::default(),
                    provenance: DatomProvenance {
                        source_ref: SourceRef {
                            uri: h[2].into(),
                            digest: Some(format!("sha256:{}", h[3])),
                        },
                        ..Default::default()
                    },
                    policy: None,
                });
                edge_by_id.push(edge.clone());
            }
        }
        assert_eq!(first.len(), snap.edges.len());
        let direct = if mode == "retained-direct" {
            Some(adjacency(&snap.edges))
        } else {
            None
        };
        let mut cache = BTreeMap::<String, Vec<String>>::new();
        if let (Some(doc), Some(comp)) = (&program, &compiled) {
            let state = MaterializedResolver.current(&doc.schema, &journal)?;
            let derived = SemiNaiveRuntime.evaluate(&state, comp)?;
            let explainer = InMemoryExplainer::from_derived_set(&derived);
            let predicate = doc
                .program
                .predicates
                .iter()
                .find(|p| p.name == "downstream")
                .unwrap()
                .id;
            let reverse: BTreeMap<_, _> = ids.iter().map(|(k, v)| (*v, k.clone())).collect();
            for r in ROOTS {
                let root = format!("HC-R021-{r}");
                let mut result = BTreeMap::new();
                if let Some(id) = ids.get(&root) {
                    for row in derived
                        .tuples
                        .iter()
                        .filter(|t| t.tuple.predicate == predicate)
                    {
                        let [Value::Entity(a), Value::Entity(b)] = &row.tuple.values[..] else {
                            panic!("unexpected tuple")
                        };
                        if a.0 != *id {
                            continue;
                        }
                        let target = &reverse[&b.0];
                        let trace = explainer.explain_tuple(&row.tuple.id)?;
                        let support: BTreeSet<_> = trace
                            .tuples
                            .iter()
                            .flat_map(|t| {
                                t.metadata
                                    .source_datom_ids
                                    .iter()
                                    .map(|e| edge_by_id[(e.0 - 1) as usize].clone())
                            })
                            .collect();
                        assert!(!support.is_empty() && support.is_subset(&snap.edges));
                        let mut path = paths(&adjacency(&support), &root);
                        let witness = path
                            .remove(target)
                            .expect("native explanation must contain path");
                        assert!(result.insert(target.clone(), witness).is_none());
                    }
                }
                cache.insert(root.clone(), answer(&snap, &root, result, &first));
            }
        }
        for round in 0..5 {
            for r in ROOTS {
                let root = format!("HC-R021-{r}");
                let rows = if mode == "cold" {
                    let local = parse(body);
                    answer(
                        &local,
                        &root,
                        paths(&adjacency(&local.edges), &root),
                        &first,
                    )
                } else {
                    if let Some(a) = &direct {
                        cache
                            .entry(root.clone())
                            .or_insert_with(|| answer(&snap, &root, paths(a, &root), &first));
                    }
                    cache[&root].clone()
                };
                for row in rows {
                    writeln!(out, "{}\t{round}\t{root}\t{row}", h[1])?;
                }
                writeln!(out, "{}\t{round}\t{root}\tend", h[1])?;
            }
        }
    }
    out.flush()?;
    Ok(())
}

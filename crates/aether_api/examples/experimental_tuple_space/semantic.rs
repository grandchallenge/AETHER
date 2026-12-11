//! Bounded opt-in WP02 experiment. All compositional inference is native DSL.
use super::*;

const ATTRS: &str = r#"
  attr semantic.kind: ScalarLWW<String>
  attr semantic.scope: ScalarLWW<String>
  attr semantic.output: ScalarLWW<String>
  attr semantic.left: ScalarLWW<String>
  attr semantic.right: ScalarLWW<String>
  attr semantic.identity: ScalarLWW<String>
  attr semantic.target: ScalarLWW<String>
  attr semantic.publisher: ScalarLWW<String>
  attr semantic.source: ScalarLWW<String>
"#;
const PREDS: &str = r#"
  semantic_kind(Entity,String)
  semantic_scope(Entity,String)
  semantic_output(Entity,String)
  semantic_left(Entity,String)
  semantic_right(Entity,String)
  semantic_identity(Entity,String)
  semantic_target(Entity,String)
  semantic_publisher(Entity,String)
  semantic_source(Entity,String)
  withdrawn(Entity)
  live(Entity)
  need(Entity,String,String)
  evidence(Entity,String,String)
  contract(Entity,String,String,String,String)
  demand(String,String)
  present(String,String)
  possible(String,String)
  route(Entity,String,String)
  unresolved(String,String)
  unknown(String,String)
  actionable(Entity,String,String)
"#;
const RULES: &str = r#"
  withdrawn(t) <- semantic_target(w,i), semantic_kind(w,"WITHDRAW"), semantic_identity(t,i)
  live(t) <- semantic_identity(t,i), semantic_publisher(t,p), semantic_source(t,r), not withdrawn(t)
  need(t,s,o) <- live(t), semantic_kind(t,"NEED"), semantic_scope(t,s), semantic_output(t,o)
  evidence(t,s,o) <- live(t), semantic_kind(t,"EVIDENCE"), semantic_scope(t,s), semantic_output(t,o)
  contract(t,s,o,a,b) <- live(t), semantic_kind(t,"CONTRACT"), semantic_scope(t,s), semantic_output(t,o), semantic_left(t,a), semantic_right(t,b)
  demand(s,o) <- need(t,s,o)
  demand(s,a) <- demand(s,o), contract(t,s,o,a,b)
  demand(s,b) <- demand(s,o), contract(t,s,o,a,b)
  present(s,o) <- evidence(t,s,o)
  possible(s,o) <- present(s,o)
  possible(s,o) <- contract(t,s,o,a,b), possible(s,a), possible(s,b)
  route(t,s,o) <- demand(s,o), contract(t,s,o,a,b), possible(s,a), possible(s,b)
  unresolved(s,o) <- demand(s,o), not present(s,o)
  unknown(s,o) <- demand(s,o), not possible(s,o)
  actionable(t,s,o) <- unresolved(s,o), contract(t,s,o,a,b), present(s,a), present(s,b)
"#;
const MATS: &str = r#"
  demand
  present
  possible
  route
  unresolved
  unknown
  actionable
"#;

pub fn document() -> String {
    DSL.replace(
        "  attr request.receipt: ScalarLWW<String>",
        &format!("  attr request.receipt: ScalarLWW<String>\n{ATTRS}"),
    )
    .replace("predicates {", &format!("predicates {{\n{PREDS}"))
    .replace("rules {", &format!("rules {{\n{RULES}"))
    .replace("materialize {", &format!("materialize {{\n{MATS}"))
}

fn token(v: &J) -> R<&str> {
    v.as_str()
        .filter(|s| !s.trim().is_empty() && s.len() <= 512)
        .ok_or_else(|| "semantic fields must be nonblank strings of at most 512 bytes".into())
}

pub fn project(batch: &mut Batch<'_>, e: u64, r: &J, rr: &[Row]) -> R<()> {
    let fs = r["fields"].as_array().ok_or("no fields")?;
    let kind = match fs.first().and_then(J::as_str) {
        Some(k @ ("NEED" | "EVIDENCE" | "CONTRACT" | "WITHDRAW")) => k,
        _ => return Ok(()),
    };
    let expected = match kind {
        "WITHDRAW" => 2,
        "CONTRACT" => 5,
        _ => 3,
    };
    if fs.len() != expected {
        return Err("invalid semantic tuple arity".into());
    }
    let publisher = token(&r["metadata"]["publisher"])?;
    let source = token(&r["metadata"]["source"])?;
    let identity = token(&r["tuple_id"])?;
    if kind == "WITHDRAW" {
        let target = token(&fs[1])?;
        let prior = rr
            .iter()
            .find(|row| row.record["tuple_id"] == target)
            .ok_or("unknown withdrawal target")?;
        if !matches!(
            prior.record["fields"][0].as_str(),
            Some("NEED" | "EVIDENCE" | "CONTRACT")
        ) {
            return Err("withdrawal requires exact prior semantic publication".into());
        }
        batch.add_text(e, 11, target);
    } else {
        batch.add_text(e, 6, token(&fs[1])?);
        batch.add_text(e, 7, token(&fs[2])?);
        if kind == "CONTRACT" {
            batch.add_text(e, 8, token(&fs[3])?);
            batch.add_text(e, 9, token(&fs[4])?);
        }
    }
    batch.add_text(e, 5, kind);
    batch.add_text(e, 10, identity);
    batch.add_text(e, 12, publisher);
    batch.add_text(e, 13, source);
    Ok(())
}

pub fn report(
    svc: &mut SqliteKernelService,
    doc: &str,
    view: &str,
    space: &str,
    cut: Option<u64>,
) -> R<J> {
    let mut relations = serde_json::Map::new();
    for (name, params) in [
        ("demand", "s,o"),
        ("present", "s,o"),
        ("possible", "s,o"),
        ("route", "t,s,o"),
        ("unresolved", "s,o"),
        ("unknown", "s,o"),
        ("actionable", "t,s,o"),
    ] {
        let q = svc.run_document(RunDocumentRequest {
            dsl: format!("{doc}\nquery {{\n {view}\n goal {name}({params})\n keep {params}\n}}"),
            policy_context: None,
        })?;
        let explainer = InMemoryExplainer::from_derived_set(&q.derived);
        let mut result = vec![];
        for row in q.query.ok_or("missing native query")?.rows {
            let values = row
                .values
                .iter()
                .map(|v| match v {
                    Value::Entity(e) => Ok(json!(format!("{space}:{}", e.0))),
                    Value::String(s) => Ok(json!(s)),
                    _ => Err("unexpected semantic value"),
                })
                .collect::<Result<Vec<_>, _>>()?;
            let proof = explainer.explain_tuple(&row.tuple_id.ok_or("missing native witness")?)?;
            result.push(json!({"values":values,"proof":proof}));
        }
        result.sort_by_key(|r| r["values"].to_string());
        relations.insert(name.into(), json!(result));
    }
    Ok(
        json!({"cut":cut,"relations":relations,"boundary":"asserted evidence and potential plans; not certification or authority"}),
    )
}

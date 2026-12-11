//! WP01 isolated process adapter; no production endpoint or authority.
use aether_api::{
    ActivateSchemaRequest, AppendAdmissionRequest, HistoryRequest, KernelService,
    ParseDocumentRequest, RegisterSchemaRequest, RunDocumentRequest, SqliteKernelService,
};
use aether_ast::{
    AttributeId, Datom, DatomProvenance, ElementId, EntityId, OperationKind, ReplicaId, SourceRef,
    Value,
};
use aether_explain::{Explainer, InMemoryExplainer};
use aether_storage::{Journal, SqliteJournal};
use serde_json::{json, Value as J};
use sha2::{Digest, Sha256};
use std::{
    error::Error,
    fs::{self, OpenOptions},
    io::{self, Read},
    path::Path,
    time::{SystemTime, UNIX_EPOCH},
};

#[path = "experimental_tuple_space/semantic.rs"]
mod semantic;

type R<T> = Result<T, Box<dyn Error>>;
const MAX_REQUEST: u64 = 65_536;
const MAX_DATOMS: usize = 16_384;
const DSL: &str = r#"
schema v1 {
  attr tuple.record: ScalarLWW<String>
  attr tuple.status: ScalarLWW<String>
  attr tuple.claim: ScalarLWW<String>
  attr request.receipt: ScalarLWW<String>
}
predicates {
  tuple_record(Entity,String)
  tuple_status(Entity,String)
  tuple_claim(Entity,String)
  request_receipt(Entity,String)
  current_tuple(Entity,String,String,String)
}
rules {
  current_tuple(t,r,s,c) <- tuple_record(t,r), tuple_status(t,s), tuple_claim(t,c)
}
materialize {
  current_tuple
}
"#;

fn sha(s: &str) -> String {
    Sha256::digest(s.as_bytes())
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}
fn str_at<'a>(j: &'a J, k: &str) -> R<&'a str> {
    j.get(k)
        .and_then(J::as_str)
        .filter(|s| !s.is_empty())
        .ok_or_else(|| format!("missing {k}").into())
}
fn as_text(v: &Value) -> R<&str> {
    if let Value::String(s) = v {
        Ok(s)
    } else {
        Err("expected string".into())
    }
}
fn valid_id(s: &str) -> bool {
    s.len() == 32
        && s.bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}
fn obj(j: &J, key: &str) -> R<J> {
    match j.get(key) {
        None => Ok(json!({})),
        Some(v) if v.is_object() => Ok(v.clone()),
        _ => Err(format!("{key} must be object").into()),
    }
}
fn fields(j: &J, key: &str) -> R<Vec<J>> {
    let a = j.get(key).and_then(J::as_array).ok_or("expected array")?;
    if a.is_empty() || a.len() > 16 {
        return Err("tuple arity 1..16".into());
    }
    Ok(a.clone())
}
fn matches_pattern(record: &J, pat: &[J]) -> bool {
    record["fields"].as_array().is_some_and(|a| {
        a.len() == pat.len() && a.iter().zip(pat).all(|(v, p)| p.is_null() || v == p)
    })
}
struct Row {
    entity: u64,
    record: J,
    status: String,
    claim: J,
    proof: J,
}
fn rows(svc: &mut SqliteKernelService, doc: &str, at: Option<u64>) -> R<Vec<Row>> {
    let view = at.map_or_else(|| "current".into(), |n| format!("as_of e{n}"));
    let q = svc.run_document(RunDocumentRequest {
        dsl: format!("{doc}\nquery {{\n {view}\n goal current_tuple(t,r,s,c)\n keep t,r,s,c\n}}"),
        policy_context: None,
    })?;
    let explainer = InMemoryExplainer::from_derived_set(&q.derived);
    let mut result = vec![];
    for row in q.query.ok_or("no query")?.rows {
        let Value::Entity(e) = row.values[0] else {
            return Err("expected entity".into());
        };
        let proof = explainer.explain_tuple(&row.tuple_id.ok_or("missing native proof")?)?;
        result.push(Row {
            entity: e.0,
            record: serde_json::from_str(as_text(&row.values[1])?)?,
            status: serde_json::from_str(as_text(&row.values[2])?)?,
            claim: serde_json::from_str(as_text(&row.values[3])?)?,
            proof: serde_json::to_value(proof)?,
        });
    }
    result.sort_by_key(|r| r.entity);
    Ok(result)
}
fn active(r: &Row, now: u64) -> bool {
    r.status == "claimed"
        && r.claim["expires_at"]
            .as_f64()
            .is_some_and(|t| (now as f64) / 1000.0 < t)
}
fn available(r: &Row, now: u64) -> bool {
    r.status == "open" || (r.status == "claimed" && !active(r, now))
}
fn make_record(space: &str, e: u64, fs: Vec<J>, payload: J, metadata: J, now: u64) -> J {
    json!({"tuple_id":format!("{space}:{e}"),"fields":fs,"payload":payload,"metadata":metadata,
           "created_at":now as f64/1000.0})
}
struct Batch<'a> {
    next: u64,
    datoms: Vec<Datom>,
    history: &'a [Datom],
    id: &'a str,
    req_digest: String,
}
impl Batch<'_> {
    fn add(&mut self, e: u64, a: u64, value: J) {
        self.add_text(e, a, &value.to_string());
    }
    fn add_text(&mut self, e: u64, a: u64, value: &str) {
        let n = self.next;
        self.next += 1;
        let parent = self
            .history
            .iter()
            .rev()
            .find(|d| d.entity.0 == e && d.attribute.0 == a)
            .map(|d| d.element);
        let frontier = parent.into_iter().collect::<Vec<_>>();
        self.datoms.push(Datom {
            entity: EntityId::new(e),
            attribute: AttributeId::new(a),
            value: Value::String(value.to_owned()),
            op: OperationKind::Assert,
            element: ElementId::new(n),
            replica: ReplicaId::new(1),
            causal_context: aether_ast::CausalContext {
                frontier: frontier.clone(),
            },
            provenance: DatomProvenance {
                source_ref: SourceRef {
                    uri: format!("wp01://request/{}", self.id),
                    digest: Some(format!("sha256:{}", self.req_digest)),
                },
                parent_datom_ids: frontier,
                trust_domain: "isolated-experiment".into(),
                author_principal: "wp01-local-experiment".into(),
                tool_id: "experimental_tuple_space".into(),
                session_id: self.id.into(),
                schema_version: "v1".into(),
                ..Default::default()
            },
            policy: None,
        });
    }
    fn record(&mut self, e: u64, r: J) {
        self.add(e, 1, r);
        self.add(e, 2, json!("open"));
        self.add(e, 3, J::Null);
    }
}

fn run(dir: &Path, req: J) -> R<J> {
    let dir = dir.canonicalize()?;
    let space = fs::read_to_string(dir.join("space-id"))?;
    let space = space.trim();
    if !valid_id(space) {
        return Err("invalid experimental space marker".into());
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        if fs::metadata(&dir)?.permissions().mode() & 0o077 != 0 {
            return Err("experimental directory must be private".into());
        }
    }
    let lock = OpenOptions::new()
        .read(true)
        .write(true)
        .create(true)
        .truncate(false)
        .open(dir.join("space.lock"))?;
    lock.lock()?;
    let mode = match fs::read_to_string(dir.join("semantic-mode")) {
        Ok(marker) if marker == "wp02-v1\n" => true,
        Ok(_) => return Err("invalid semantic mode marker".into()),
        Err(e) if e.kind() == io::ErrorKind::NotFound => false,
        Err(e) => return Err(e.into()),
    };
    let doc = if mode {
        semantic::document()
    } else {
        DSL.into()
    };
    let path = dir.join("journal.sqlite");
    let mut svc = SqliteKernelService::open(&path)?;
    let schema = svc
        .parse_document(ParseDocumentRequest { dsl: doc.clone() })?
        .schema;
    // Numeric attribute positions are part of the experimental wire contract.
    let base = [
        "tuple.record",
        "tuple.status",
        "tuple.claim",
        "request.receipt",
    ];
    let extra = [
        "semantic.kind",
        "semantic.scope",
        "semantic.output",
        "semantic.left",
        "semantic.right",
        "semantic.identity",
        "semantic.target",
        "semantic.publisher",
        "semantic.source",
    ];
    let names = base
        .iter()
        .chain(extra.iter().take(if mode { extra.len() } else { 0 }));
    for (i, name) in names.enumerate() {
        if schema
            .attributes
            .get(&AttributeId::new(i as u64 + 1))
            .map(|a| a.name.as_str())
            != Some(*name)
        {
            return Err("experimental attribute mapping mismatch".into());
        }
    }
    let catalog = svc.schema_catalog()?;
    let schema_ref = match catalog.active {
        Some(a) if a.schema == schema => a.schema_ref,
        Some(_) => return Err("incompatible active schema".into()),
        None => {
            let a = svc.register_schema(RegisterSchemaRequest {
                schema,
                ..Default::default()
            })?;
            svc.activate_schema(ActivateSchemaRequest {
                schema_ref: a.schema_ref,
                expected_active: None,
            })?
            .schema_ref
        }
    };
    let history = svc
        .history(HistoryRequest {
            policy_context: None,
        })?
        .datoms;
    let op = str_at(&req, "op")?;
    let now = u64::try_from(SystemTime::now().duration_since(UNIX_EPOCH)?.as_millis())?;
    let mut watermark = 0;
    let id = if matches!(op, "out" | "claim" | "release" | "complete") {
        let v = str_at(&req, "request_id")?;
        if !valid_id(v) {
            return Err("invalid request id".into());
        }
        v
    } else {
        ""
    };
    for d in history.iter().filter(|d| d.attribute.0 == 4) {
        let receipt: J = serde_json::from_str(as_text(&d.value)?)?;
        watermark = watermark.max(receipt["at_ms"].as_u64().ok_or("bad receipt time")?);
        if !id.is_empty() && receipt["request"]["request_id"] == id {
            if receipt["request"] != req {
                return Err("request id reused with different body".into());
            }
            return Ok(json!({"result":receipt["result"],"replayed":true,"historical":true}));
        }
    }
    if now < watermark {
        return Err("clock rollback relative to journal".into());
    }
    let cut = SqliteJournal::open(&path)?.cut()?;
    if op == "explain" || op == "semantic" {
        let at = match req.get("at") {
            None | Some(J::Null) => None,
            Some(v) => Some(v.as_u64().ok_or("invalid cut")?),
        };
        if let Some(n) = at {
            if !svc
                .append_receipts()?
                .iter()
                .any(|r| r.committed_cut.last_element == Some(ElementId::new(n)))
            {
                return Err("not a committed batch end".into());
            }
        }
        if op == "semantic" {
            if !mode {
                return Err("semantic mode not enabled".into());
            }
            let view = at.map_or_else(|| "current".into(), |n| format!("as_of e{n}"));
            return Ok(
                json!({"result":semantic::report(&mut svc,&doc,&view,space,at.or(cut.last_element.map(|e|e.0)))?,"replayed":false}),
            );
        }
        let tid = str_at(&req, "tuple_id")?;
        let rr = rows(&mut svc, &doc, at)?;
        let Some(r) = rr.iter().find(|r| r.record["tuple_id"] == tid) else {
            return Ok(json!({"result":{"status":"unknown","tuple_id":tid},"replayed":false}));
        };
        let events: Vec<_> = history
            .iter()
            .filter(|d| d.entity.0 == r.entity && at.is_none_or(|n| d.element.0 <= n))
            .collect();
        return Ok(
            json!({"result":{"status":r.status,"record":r.record,"claim":r.claim,
            "proof":r.proof,"events":events,"cut":at.or(cut.last_element.map(|e|e.0))},
            "replayed":false}),
        );
    }
    let rr = rows(&mut svc, &doc, None)?;
    if op == "read" {
        let pat = fields(&req, "pattern")?;
        let limit = match req.get("limit") {
            None | Some(J::Null) => usize::MAX,
            Some(v) => usize::try_from(v.as_u64().ok_or("invalid limit")?)?,
        };
        let result: Vec<_> = rr
            .iter()
            .filter(|r| available(r, now) && matches_pattern(&r.record, &pat))
            .take(limit)
            .map(|r| r.record.clone())
            .collect();
        return Ok(json!({"result":result,"replayed":false}));
    }
    if id.is_empty() {
        return Err("unknown op".into());
    }
    let next = history
        .iter()
        .map(|d| d.element.0.max(d.entity.0))
        .max()
        .unwrap_or(0)
        + 1;
    let mut batch = Batch {
        next,
        datoms: vec![],
        history: &history,
        id,
        req_digest: sha(&req.to_string()),
    };
    let result = match op {
        "out" => {
            let e = batch.next;
            let r = make_record(
                space,
                e,
                fields(&req, "fields")?,
                obj(&req, "payload")?,
                obj(&req, "metadata")?,
                now,
            );
            batch.record(e, r.clone());
            if mode {
                semantic::project(&mut batch, e, &r, &rr)?;
            }
            r
        }
        "claim" => {
            let pat = fields(&req, "pattern")?;
            let owner = str_at(&req, "owner")?;
            let ttl = req
                .get("ttl_seconds")
                .and_then(J::as_f64)
                .ok_or("finite ttl required")?;
            if !(0.001..=3600.0).contains(&ttl) {
                return Err("ttl must be 0.001..3600 seconds".into());
            }
            if let Some(r) = rr
                .iter()
                .find(|r| available(r, now) && matches_pattern(&r.record, &pat))
            {
                let c = json!({"claim_id":format!("{space}:{id}"),"tuple_id":r.record["tuple_id"],
                    "owner":owner,"lease_epoch":batch.next,"expires_at":now as f64/1000.0+ttl});
                batch.add(r.entity, 2, json!("claimed"));
                batch.add(r.entity, 3, c.clone());
                c
            } else {
                J::Null
            }
        }
        "release" | "complete" => {
            let c = req.get("claim").ok_or("missing claim")?;
            let tid = str_at(c, "tuple_id")?;
            let r = rr
                .iter()
                .find(|r| r.record["tuple_id"] == tid)
                .ok_or("unknown tuple")?;
            if !active(r, now) || r.claim != *c {
                return Err("claim expired, superseded, or not current".into());
            }
            batch.add(
                r.entity,
                2,
                json!(if op == "release" { "open" } else { "complete" }),
            );
            batch.add(r.entity, 3, J::Null);
            if op == "complete" {
                let e = batch.next;
                let result = make_record(
                    space,
                    e,
                    vec![
                        json!("completion"),
                        json!(tid),
                        c["owner"].clone(),
                        c["lease_epoch"].clone(),
                    ],
                    obj(&req, "result")?,
                    json!({"source_tuple_id":tid,"claim_id":c["claim_id"]}),
                    now,
                );
                batch.record(e, result.clone());
                result
            } else {
                J::Null
            }
        }
        _ => return Err("unknown op".into()),
    };
    let e = batch.next;
    batch.add(e, 4, json!({"request":req,"result":result,"at_ms":now}));
    if history.len() + batch.datoms.len() > MAX_DATOMS
        || serde_json::to_vec(&history)?.len() + serde_json::to_vec(&batch.datoms)?.len()
            > 16 * 1024 * 1024
    {
        return Err("experimental journal ceiling".into());
    }
    svc.admit_append(AppendAdmissionRequest {
        schema_ref: Some(schema_ref),
        expected_cut: Some(cut),
        idempotency_key: Some(id.into()),
        datoms: batch.datoms,
        principal: Some("wp01-local-experiment".into()),
    })?;
    Ok(json!({"result":result,"replayed":false}))
}

fn main() {
    let result = (|| -> R<J> {
        let dir = std::env::args()
            .nth(1)
            .ok_or("usage: experimental_tuple_space SPACE_DIR")?;
        let mut raw = String::new();
        io::stdin().take(MAX_REQUEST + 1).read_to_string(&mut raw)?;
        if raw.len() as u64 > MAX_REQUEST {
            return Err("request ceiling".into());
        }
        run(Path::new(&dir), serde_json::from_str(&raw)?)
    })();
    match result {
        Ok(r) => println!("{}", r),
        Err(e) => {
            println!("{}", json!({"error":e.to_string()}));
            std::process::exit(1);
        }
    }
}

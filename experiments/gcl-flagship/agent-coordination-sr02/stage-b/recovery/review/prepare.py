import pathlib,json,random,hashlib
R=pathlib.Path(__file__).resolve().parent; P=R.parent
A=P.parent.parent
coll=json.loads((A/'attempt-4/collection.json').read_text())
needs={}
for r in coll:
 if r['slot'].startswith('N'):
  c=json.loads((A/f"attempt-{r['attempt']}"/r['slot']/'return.json').read_text())
  needs[r['slot']]={k:c[k] for k in ('source_identity','acceptance_test','claim_boundary','available_evidence','limitations')}
rows=json.loads((P/'collection.json').read_text())['receipts']
random.Random(20261209).shuffle(rows)
replay={x['session']:x for x in json.loads((R/'replay.json').read_text())}
mapping={};payload=[]
for i,row in enumerate(rows,1):
 id=f'R{i:02d}';s=row['session'];mapping[id]=s
 b=(P/'returns'/s/'return.json').read_bytes();assert hashlib.sha256(b).hexdigest()==row['return_sha256'];x=json.loads(b)
 q=dict(review_id=id,need=row['need'],submission=x)
 if s in replay:
  a=replay[s];q['observed_replay']={k:v for k,v in a.items() if k not in ('session','elapsed_ns')}
 payload.append(q)
prompt="""You are a fresh read-only GCL referee. This is an arm-blind evaluation: you are not told which implementation generated each artifact, nor the session costs. No tools, other sessions, external sources or live writes. Judge ONLY the supplied actual submissions, original acceptance tests, frozen source boundaries and observed replay. The original full acceptance tests are strict; a plan, handoff, negative insufficiency argument repeating an existing documented boundary, code syntax pass, match or plausible analogy does NOT meet them. A full accepted advance requires a new substantive source-applicable result satisfying the frozen acceptance predicate. A useful partial artifact may be recorded separately, but never as full. A useful counterpart contribution must be a demonstrably used specific reusable result with exact identity, not merely adopting generic hashing/replay or timing concepts. Flag unsupported claims, defective algorithms, invented inputs, duplicate known work, and unknowns. Distinguish valid bounded reasoning from a theorem about the actual system. No certification or operative approval. Return only JSON object {"reviews":[{"review_id":"R01","full_acceptance":false,"verified_substantive_advance":false,"verified_novel_counterpart":false,"partial_value":"...","correctness_or_limitations":"...","reason":"..."} ... eight rows]}. Evaluate all eight; do not infer arm labels.\n"""
prompt+=json.dumps(dict(needs=needs,artifacts=payload),ensure_ascii=False,separators=(',',':'))
(R/'blind-prompt.txt').write_text(prompt)
(R/'blind-map.json').write_text(json.dumps(mapping,indent=2)+'\n')
print('Blind input bytes',len(prompt.encode()),'sha256',hashlib.sha256(prompt.encode()).hexdigest())

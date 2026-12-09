"""Freeze paired prompts and the accessible source corpus before any Stage B return."""
import json,pathlib,hashlib,shutil,sys
from project import ROOT,load,sha
records=load()
proj=json.loads((ROOT/'projection-results.json').read_text())
assert proj['results']['native']==proj['results']['direct']
manifest=json.loads((ROOT/'source-manifest.json').read_text())
for r in manifest['rows']:assert sha((ROOT/r['local_path']).read_bytes())==r['sha256']
for r in manifest['retained_data']:assert sha(pathlib.Path(r['local_path']).read_bytes())==r['sha256']
scratch=pathlib.Path(sys.argv[1]);scratch.mkdir(mode=0o700,parents=True,exist_ok=False)
corpus=scratch/'corpus';corpus.mkdir()
for s,(rec,c,d) in records.items():
 p=corpus/s;p.mkdir()
 for f in ('packet.json','return.json'):shutil.copyfile(d/f,p/f)
shutil.copytree(ROOT/'source-lock',corpus/'sources')
for r in manifest['retained_data']:
 p=corpus/'data';p.mkdir(exist_ok=True);shutil.copyfile(r['local_path'],p/r['name'])
shutil.copyfile(ROOT/'source-manifest.json',corpus/'manifest.json')
for p in corpus.rglob('*'):
 if p.is_file():p.chmod(0o444)
for p in sorted(corpus.rglob('*'),reverse=True):
 if p.is_dir():p.chmod(0o555)
corpus.chmod(0o555)
p=ROOT/'prompts';p.mkdir(exist_ok=True)
for n in ['N1','N2','N3','N4']:
 rec,c,src=records[n]
 # Source excerpts are exact text, deterministic boundaries, identical across arms.
 relevant=[x for x in manifest['rows'] if x['slot']==n]
 excerpts=[]
 for x in relevant:
  f=ROOT/x['local_path']
  if f.suffix in ('.md',):
   text=f.read_text(); excerpt=text[:1800]+'\n[... omitted; full file in corpus ...]\n'+text[-2600:] if len(text)>4400 else text
   excerpts.append(dict(source=x['path'],commit=x['commit'],sha256=x['sha256'],excerpt=excerpt))
  else:excerpts.append(dict(source=x['path'],commit=x['commit'],sha256=x['sha256'],access='full file in corpus/sources/'+n+'/'+x['path']))
 offers=[]
 for s,(r,o,d) in records.items():
  if s[0]=='O':
   offers.append({k:o[k] for k in ('slot','source_identity','capability','claim_boundary','input_type','acceptance_test')})
 context=[x for x in proj['results']['direct'][n] if x['kind']=='method_lead']
 for x in context:x['support']=[proj['supports'][str(i)] for i in x.pop('support_ids')]
 prompt=f"""You are a fresh GCL research continuation worker for a frozen, non-operative SR02 trial. This is a real bounded research task, not a request for a plan or a collaboration suggestion. Use the original exact acceptance test. You have the same frozen source/contract corpus and model budget as your paired worker. The corpus is located at {corpus}. Read-only tools may inspect it; no live GitHub writes, network actions, real authorization changes, other experimental worker returns, or unpinned sources. No new access or credential requests. Return a review-only mathematical argument or executable artifact; report what remains genuinely unproved. Do not claim an experiment ran unless you actually ran it. A partial diagnostic is valid evidence of partial progress, not full acceptance. If no useful contribution from an offer, say so and continue the assigned need insofar as possible.

Budget: maximum 20000 total model tokens (including input and output) and 30 minutes; use the supplied evidence first, avoid tool calls unless necessary, prefer a single final response within 2400 output tokens. JSON only: {{\"need\":\"{n}\",\"status\":\"complete|partial|null\",\"artifact_kind\":\"python|rust|proof|none\",\"artifact\":\"complete runnable script or concrete proof, not a plan\",\"counterpart_slots\":[],\"counterpart_transfer\":\"exact use of an offered result with source identity, or no usable transfer\",\"verification\":\"precise executable command or mathematical verification\",\"acceptance_boundary\":\"which original requirements actually satisfied and which not\",\"source_refs\":[]}}. If returning Python, use standard library and installed NumPy/SciPy if needed, require command-line data arguments and write results only to stdout. No external downloads, package installs, or credential reads. Preserve null/negative findings.

Original need: {json.dumps(c,ensure_ascii=False)}
All four offers, condensed from the sealed contracts (full originals accessible in corpus): {json.dumps(offers,ensure_ascii=False)}
Retained semantic join results (both matched implementations produce identical facts and source identities): {json.dumps(context,ensure_ascii=False)}
For all 4 offers full transfer is unknown: domain compatibility and complete evidence unverified. Method leads are NOT proof of applicability. You may identify a missing bridge or useful alternative from the full corpus.
Exact need source files: {json.dumps(excerpts,ensure_ascii=False)}
"""
 if n=='N4':
  prompt+=f"Previously retained actual PGLib-OPF IEEE 118/300 source data are in {corpus}/data (verify hashes in manifest). NumPy, SciPy and networkx are installed. Treat a new benchmark on real topology as experimental, not operational power-flow certification. Preserve prior negative findings. Deliver an executable if feasible, using actual measured service time rather than merely modeled time.\n"
 if n=='N3':prompt+=manifest['source_reference_warning']+'\n'
 (p/f'{n}.txt').write_text(prompt)
 print(n,len(prompt.encode()),sha(prompt.encode()))

import json,pathlib,subprocess,datetime,hashlib,time
root=pathlib.Path(__file__).parent
def gh(*args):
    return json.loads(subprocess.check_output(['gh','api',*args],timeout=90))
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
reg=json.loads((root/'registry.json').read_text())
ids={x['issue_number']:x for x in reg['issues']}
start=stamp()
pages=gh('--paginate','--slurp','-X','GET','repos/grandchallenge/MATH-PROGRAMME/issues','-f','state=all','-f','labels=gcl-role:source-audit','-f','per_page=100')
found={}
for page in pages:
    for item in page:
        if item['number'] in ids:
            if 'pull_request' in item or item['number'] in found:raise ValueError("duplicate or wrong type")
            found[item['number']]=item
missing=sorted(ids.keys()-found.keys())
print('pages',len(pages),'matched',len(found),'missing',len(missing),flush=True)
if len(missing)>100:raise ValueError("unexpected missing; stop bounded acquisition")
for n in missing:found[n]=gh(f'repos/grandchallenge/MATH-PROGRAMME/issues/{n}')
assert set(found)==set(ids)
fields=('number','title','body','state','state_reason','comments','created_at','updated_at','closed_at','html_url')
records=[]
for n in sorted(found):
    f=found[n];r={k:f.get(k) for k in fields}
    r['labels']=sorted(x['name'] for x in f['labels'])
    r['body_sha256']=hashlib.sha256((f['body'] or '').encode()).hexdigest()
    records.append(r)
(root/'issues.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
report={'source_commit':'c92a111c574e62e4ba94ca075d24a58e21489165','start':start,'end':stamp(),'pages':len(pages),'targeted_fallback':len(missing),'records':len(records),'closed':sum(r['state']=='closed' for r in records),'open':sum(r['state']=='open' for r in records),'comment_count':sum(r['comments'] for r in records),'issues_with_comments':sum(r['comments']>0 for r in records),'body_sha256_matches':sum(r['body_sha256']==ids[r['number']]['issue_body_sha256'] for r in records),'body_sha256_method':'UTF-8 exact body bytes, check registry normalization separately','issues_sha256':hashlib.sha256((root/'issues.json').read_bytes()).hexdigest(),'snapshot_atomic':False}
(root/'capture.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report),flush=True)

import json,pathlib,subprocess,datetime,hashlib,time
root=pathlib.Path(__file__).parent
issues=json.loads((root/'issues.json').read_text())
batches=root/'comment-batches'; batches.mkdir(exist_ok=True)
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
start=stamp();rows=[];drift=[]
for offset in range(0,len(issues),40):
    group=issues[offset:offset+40]
    p=batches/f'{offset:04}.json'
    if p.exists():
        data=json.loads(p.read_text())
    else:
        # Use one exact bounded GraphQL query per 40 source issues; not one per comment.
        parts=[]
        for r in group:
            n=r['number']; count=max(1,min(50,r['comments']+1))
            parts.append(f'i{n}:issue(number:{n}){{number state updatedAt comments(first:{count}){{totalCount pageInfo{{hasNextPage}} nodes{{databaseId url body createdAt updatedAt author{{login}}}}}}}}')
        query='query{repository(owner:"grandchallenge",name:"MATH-PROGRAMME"){'+''.join(parts)+'}rateLimit{cost remaining}}'
        raw=subprocess.check_output(['gh','api','graphql','-f','query='+query],timeout=60)
        data=json.loads(raw)
        if data.get('errors') or not data.get('data'):raise RuntimeError('partial GraphQL response')
        p.write_text(json.dumps(data,ensure_ascii=False)+'\n')
    repo=data['data']['repository']
    for old in group:
        n=old['number'];fresh=repo[f'i{n}'];c=fresh['comments']
        if fresh['number']!=n or c['pageInfo']['hasNextPage'] or len(c['nodes'])!=c['totalCount']:
            raise RuntimeError(f'incomplete source comment capture {n}')
        if c['totalCount']!=old['comments'] or fresh['updatedAt']!=old['updated_at'] or fresh['state'].lower()!=old['state']:drift.append(n)
        rows.append({'issue':n,'state':fresh['state'],'updated_at':fresh['updatedAt'],'comments':c['nodes']})
    print('issues',len(rows),'rate',data['data']['rateLimit'],flush=True)
    time.sleep(.15)
assert len(rows)==1221 and len({r['issue'] for r in rows})==1221
(root/'comments.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
report={'start':start,'end':stamp(),'issues':len(rows),'comments':sum(len(r['comments']) for r in rows),'drift_issues':drift,'queries':len(list(batches.glob('*.json'))),'sha256':hashlib.sha256((root/'comments.json').read_bytes()).hexdigest(),'snapshot_atomic':False}
(root/'comments-capture.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report),flush=True)

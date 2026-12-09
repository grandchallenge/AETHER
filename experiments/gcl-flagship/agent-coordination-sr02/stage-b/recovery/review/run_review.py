import pathlib,json,subprocess,hashlib,time,datetime
R=pathlib.Path(__file__).resolve().parent
p=pathlib.Path('/tmp/gcl-sr02-stageb-review-20261209')
p.mkdir(mode=0o700,exist_ok=False)
prompt=(R/'blind-prompt.txt').read_bytes()
out=p/'return.json'; events=p/'events.jsonl';err=p/'stderr.log'
args=['/mnt/c/Users/jamie/.codex/bin/wsl/3ac368078cf7546b/codex','exec','--ignore-user-config','--disable','shell_tool','--disable','unified_exec','-m','gpt-5.6-luna','-c','model_reasoning_effort="medium"','-c','approval_policy="never"','--sandbox','read-only','--skip-git-repo-check','--ephemeral','--json','-o',str(out),'-']
start=datetime.datetime.now(datetime.timezone.utc).isoformat(); t=time.monotonic()
with events.open('wb') as ef,err.open('wb') as er:
 try:rc=subprocess.run(args,cwd=p,input=prompt,stdout=ef,stderr=er,timeout=110).returncode
 except subprocess.TimeoutExpired:rc=124
usage=[]; ids=[]; errors=[]; tools=[]
for line in events.read_text(errors='replace').splitlines():
 try:e=json.loads(line)
 except ValueError:continue
 if e.get('type')=='thread.started':ids.append(e.get('thread_id'))
 if e.get('type')=='turn.completed':usage.append(e.get('usage'))
 if e.get('type') in ('error','turn.failed'):errors.append(str(e.get('message',e.get('error','')))[:400])
 if e.get('type')=='item.completed' and e.get('item',{}).get('type') in ('command_execution','mcp_tool_call','web_search'):tools.append(e['item']['type'])
valid=False
if out.exists():
 try:
  r=json.loads(out.read_text()); rows=r['reviews']; valid=(len(rows)==8 and {x['review_id'] for x in rows}=={f'R{i:02d}' for i in range(1,9)} and all(type(x[k])==bool for x in rows for k in ('full_acceptance','verified_substantive_advance','verified_novel_counterpart')))
 except (ValueError,KeyError,TypeError):pass
rec=dict(started_utc=start,elapsed_s=round(time.monotonic()-t,3),exit=rc,thread_ids=ids,usage=usage,total_tokens=sum(u.get('input_tokens',0)+u.get('output_tokens',0) for u in usage if u),valid_return=valid,eligible=bool(rc==0 and valid and usage and not tools),prompt_sha256=hashlib.sha256(prompt).hexdigest(),return_sha256=hashlib.sha256(out.read_bytes()).hexdigest() if out.exists() else None,events_sha256=hashlib.sha256(events.read_bytes()).hexdigest(),tools=tools,errors=errors)
(R/'review-receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
if out.exists():(R/'blind-review.json').write_bytes(out.read_bytes())
print(json.dumps(rec,indent=2))
if valid:print(out.read_text())

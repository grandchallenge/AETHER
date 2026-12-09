"""One isolated continuation per invocation, bounded connector lease."""
import datetime,hashlib,json,pathlib,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
s=sys.argv[1];row=next(r for r in json.loads((ROOT.parent/'order.json').read_text()) if r['session']==s)
p=pathlib.Path('/tmp/gcl-sr02-stageb-recovery-20261209')/s
p.mkdir(mode=0o700,exist_ok=False)
prompt=(ROOT/'prompts'/f"{row['need']}.txt").read_bytes()
out=p/'return.json'; events=p/'events.jsonl'; err=p/'stderr.log'
args=['/mnt/c/Users/jamie/.codex/bin/wsl/3ac368078cf7546b/codex','exec','--ignore-user-config','--disable','shell_tool','--disable','unified_exec','-m','gpt-5.6-luna','-c','model_reasoning_effort="medium"','-c','approval_policy="never"','--sandbox','read-only','--skip-git-repo-check','--ephemeral','--json','-o',str(out),'-']
start=datetime.datetime.now(datetime.timezone.utc).isoformat();t=time.monotonic()
with events.open('wb') as ef,err.open('wb') as er:
 try:rc=subprocess.run(args,cwd=p,input=prompt,stdout=ef,stderr=er,timeout=110).returncode
 except subprocess.TimeoutExpired:rc=124
ids=[];usage=[];errors=[];tools=[]
for line in events.read_text(errors='replace').splitlines():
 try:e=json.loads(line)
 except ValueError:continue
 if e.get('type')=='thread.started':ids.append(e.get('thread_id'))
 if e.get('type')=='turn.completed':usage.append(e.get('usage'))
 if e.get('type') in ('error','turn.failed'):errors.append(str(e.get('message',e.get('error','')))[:400])
 if e.get('type')=='item.completed' and e.get('item',{}).get('type') in ('command_execution','mcp_tool_call','web_search'):tools.append(e['item']['type'])
valid=False;status=None;kind=None
if out.exists():
 try:
  r=json.loads(out.read_text());valid=isinstance(r,dict) and r.get('need')==row['need'] and r.get('status') in ('complete','partial','null') and isinstance(r.get('artifact'),str)
  if valid:status=r['status'];kind=r.get('artifact_kind')
 except ValueError:pass
tokens=sum(u.get('input_tokens',0)+u.get('output_tokens',0) for u in usage if u)
rec=dict(row,started_utc=start,elapsed_s=round(time.monotonic()-t,3),exit=rc,thread_ids=ids,usage=usage,total_tokens=tokens,valid_return=valid,reported_status=status,artifact_kind=kind,eligible_budget=bool(rc==0 and usage and tokens<=20000 and valid and not tools),prompt_sha256=sha(prompt),return_sha256=sha(out.read_bytes()) if out.exists() else None,events_sha256=sha(events.read_bytes()),tools=tools,errors=errors,connector_timeout_s=110,timeout_is_infrastructure_deficit=rc==124)
(p/'receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
print(json.dumps(rec,indent=2))

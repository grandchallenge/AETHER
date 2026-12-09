"""Read-only validation of exact returned scripts on available real evidence; no fabricated data."""
import pathlib,json,hashlib,subprocess,sys,time,ast,os
ROOT=pathlib.Path(__file__).resolve().parents[1]
p=pathlib.Path('/tmp/gcl-dug-wp04.first/wp04_cohort3_result.json')
s=pathlib.Path('/tmp/gcl-dug-wp04.first/wp04_cohort3_summary.json')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='ae86c66550b6bbfcf9b7974bf38acca481e89e070ea0b83a1bfccc494d6be960'
out=[]
for slot in ('B01','B02','B07'):
    x=json.loads((ROOT/'returns'/slot/'return.json').read_text()); code=x['artifact']; start=time.perf_counter_ns()
    compile(code,'<returned-script>','exec')
    r=dict(session=slot,compile_pass=True,artifact_sha256=hashlib.sha256(code.encode()).hexdigest(),input=None)
    # Actual earlier cohort result only, not a new N4 workload. Deliberate applicability check.
    if slot in ('B01','B02'):
        args=[str(p)] if slot=='B01' else [str(s),str(p)]
        proc=subprocess.run([sys.executable,'-c',code,*args],capture_output=True,text=True,timeout=15,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
        r.update(input=[dict(path=q,sha256=hashlib.sha256(pathlib.Path(q).read_bytes()).hexdigest()) for q in args],exit=proc.returncode,stdout=proc.stdout[:2000],stderr=proc.stderr[:2000],disposition='prior actual result is not the missing frozen N4 workload/manifest; no new optimization run')
    else:
        r.update(disposition='actual nonlinear shell-evolution input not supplied; compile only; do not invent shell values or claim PDE replay')
    r['elapsed_ns']=time.perf_counter_ns()-start
    out.append(r)
print(json.dumps(out,indent=2))
(ROOT/'review'/'replay.json').write_text(json.dumps(out,indent=2)+'\n')

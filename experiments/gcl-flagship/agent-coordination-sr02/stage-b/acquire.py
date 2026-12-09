import hashlib,json,pathlib,subprocess,time
ROOT=pathlib.Path(__file__).resolve().parent
t=time.perf_counter_ns()
targets=[
("N1","AETHER","1a07981188dd923da7471422f4a0a06cfeb48b06","handoffs/AETHER-FABRIC/E3B_SOURCE_CURRENT_CONTROL_140_RECEIPT.md"),
("N1","AETHER","1a07981188dd923da7471422f4a0a06cfeb48b06","crates/aether_http/src/http.rs"),
("N2","MATHSOLVE","2330a690bc0fcc90e49df0cfb3257ebe1f21187b","work_packages/NS_CI_R014_A2_L5_62_C2_COHERENT_SHELL_ACCUMULATION.md"),
("N3","MATHSOLVE","bba249212312bd952b2d178ad9c67ed97b2c0f5e","work_packages/BSD_R5_CW_P2_CURVE/22_53A1_DIRECT_HEIGHT_ONE_REPLAY_AND_R5_LIFT_CORRECTION.md"),
("N4","MATH-PROGRAMME","1354c0282623417d8be12f0f3ce8fb02b3669e05","research/dug/WP04_COHORT3_RESULT.md"),
("N4","MATH-PROGRAMME","1354c0282623417d8be12f0f3ce8fb02b3669e05","research/dug/wp04_cohort3.py"),
("N4","MATH-PROGRAMME","1354c0282623417d8be12f0f3ce8fb02b3669e05","research/dug/WP04_PROTOCOL.md"),
("O1","QUANTUM-TECHNOLOGIES","905487de779beec37391d15e4c16248d15fef019","evidence/c90-continuous-admissions/QTR-C90-CONTINUOUS-min_plus_hamming-CLASS074-ADMISSION.json"),
("O2","MATHSOLVE","021e606708b2978aa4f04fb6d7e898de4c0093de","research/SCC-001/hidden_product_incidence_replay.py"),
("O3","MATHFORGE","6f416b6bd0e9559b54d12fc60fc828aed4e5349a","docs/handoffs/RH_A26_D05_NONRELEVANT_ORBITAL_VANISHING_2026_12_08.md"),
("O4","MODULUS","808ceed91d75d9cb12ad9328fed91ea2d5362fbc","experiments/rct/projection_cost.py"),
]
rows=[]
for slot,repo,rev,path in targets:
    local=repo=="AETHER"
    cmd=(["git","show",rev+":"+path] if local else ["gh","api","-H","Accept: application/vnd.github.raw+json",f"repos/grandchallenge/{repo}/contents/{path}?ref={rev}"])
    p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=40)
    assert p.returncode==0,(slot,repo,path,p.stderr.decode()[:200])
    data=p.stdout
    name=slot+"/"+path
    f=ROOT/"source-lock"/name
    f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data)
    rows.append(dict(slot=slot,repo=repo,commit=rev,path=path,local_path="source-lock/"+name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),git_blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest(),remote_requests=int(not local)))
    print(slot,path,len(data),flush=True)
(ROOT/"source-manifest.json").write_text(json.dumps(dict(elapsed_ns=time.perf_counter_ns()-t,rows=rows),indent=2)+"\n")

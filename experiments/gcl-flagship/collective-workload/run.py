"""SR03: genuine joint numerical action, independent local workers, two coordinators."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import itertools
import json
import os
from pathlib import Path
import pickle
import statistics
import subprocess
import time

import numpy as np
from dug_source import data, FILES, phi

SEEDS=(901,902,903)
GROUPS={sum(1<<i for i in g):g for k in range(1,5) for g in itertools.combinations(range(4),k)}
TOL=1e-10

def digest(*xs):
    h=hashlib.sha256()
    for x in xs:
        b=np.ascontiguousarray(x,dtype='<f8').tobytes() if isinstance(x,np.ndarray) else str(x).encode()
        h.update(len(b).to_bytes(8,'little')); h.update(b)
    return h.hexdigest()

def propose(arg):
    i,A,x,f,alpha,noise=arg
    g=A.T@np.tanh(f); z=-g+.15*np.linalg.norm(g)*noise
    delta=A@z
    step=alpha*max(0.,-float(g@z))/max(float(delta@delta),1e-30)
    u=np.clip(x+step*z,-1,1)-x; delta=A@u
    for _ in range(11):
        if phi(f)-phi(f+delta)>1e-12: break
        u*=.5; delta=A@u
    if phi(f)-phi(f+delta)<=1e-12:
        u*=0; delta*=0
    return i,u,delta,os.getpid()

def validate(arg):
    j,f,cap,groups,epoch,rev=arg
    rows={}
    for gid,delta in groups.items():
        expected=digest(epoch,j,rev,gid,f,cap,delta)
        nxt=f+delta
        ok=bool(np.all(np.abs(nxt)<=cap+TOL))
        gain=phi(f)-phi(nxt)
        rows[gid]=(expected,ok,gain,digest(expected,ok,gain))
    return j,rows,os.getpid()

def encode(req,att,label):
    lines=[f'case\t{label}\t0\n']
    for gid in sorted(req):
        for j in range(4):
            v=req[gid][j]
            lines.append(f'{gid*10+j+1}\t{gid}\t{j+1}\t{v}\tsr03://require/{label}/{gid}/{j}\t{v}\t0\n')
            proof=att[j][gid]
            if proof[1]:
                lines.append(f'{gid*10+j+5}\t{gid}\t{j+5}\t{proof[0]}\tsr03://validator/{label}/{gid}/{j}\t{proof[3]}\t0\n')
    return (''.join(lines)+'end\n').encode()

def evaluate(binary,mode,req,att,label,stats):
    raw=encode(req,att,label)
    started=time.perf_counter()
    out=subprocess.check_output([str(binary),mode],input=raw)
    stats['coordinator_s']+=time.perf_counter()-started
    stats['input_bytes']+=len(raw);stats['output_bytes']+=len(out);stats['evaluations']+=1
    expected=set(g for g,r in req.items() if all(att[j][g][1] and att[j][g][0]==r[j] for j in range(4)))
    rows={}
    for line in out.decode().splitlines():
        case,kind,gid,proof=line.split('\t');gid=int(gid)
        assert case==label and kind=='ready' and gid not in rows
        assert set(map(int,proof.split(',')))==set(range(gid*10+1,gid*10+9))
        rows[gid]=proof
    assert set(rows)==expected
    return rows

def run(binary, L, seed, arm, pool):
    start=time.perf_counter()
    rng=np.random.default_rng(seed)
    x=[rng.uniform(-.6,.6,A.shape[1]) for A in L]
    f=sum(A@v for A,v in zip(L,x));initial=phi(f)
    cap=np.maximum(.15,1.15*np.abs(f)+.03)
    shards=np.array_split(np.arange(len(f)),4);rev=[0]*4
    stats=dict(coordinator_s=0.,input_bytes=0,output_bytes=0,evaluations=0,worker_payload_bytes=0,
               proposal_tasks=0,validation_tasks=0,refresh_tasks=0,stale_admissions=0,invalid_commits=0,
               multi_commits=0,commits=0,joint_beats_singleton=0)
    rows=[]; pids=set()
    mode='native' if arm=='native' else 'direct'
    def submit(fn,args):
        stats['worker_payload_bytes']+=sum(len(pickle.dumps(a,protocol=5)) for a in args)
        out=list(pool.map(fn,args))
        stats['worker_payload_bytes']+=sum(len(pickle.dumps(a,protocol=5)) for a in out)
        return out
    for epoch in range(12):
        args=[]
        for i,A in enumerate(L):
            noise=rng.normal(size=A.shape[1]);noise/=np.linalg.norm(noise)
            args.append((i,A,x[i].copy(),f.copy(),float(rng.choice([.6,1.,1.6,1.95])),noise))
        offers=submit(propose,args);stats['proposal_tasks']+=4
        pids.update(o[3] for o in offers)
        updates={i:(u,d) for i,u,d,_ in offers}
        gd={g:sum((updates[i][1] for i in inds),np.zeros_like(f)) for g,inds in GROUPS.items()}
        def vargs(j):
            idx=shards[j]
            return j,f[idx],cap[idx],{g:v[idx] for g,v in gd.items()},epoch,rev[j]
        def requirements():
            return {g:[digest(epoch,j,rev[j],g,f[idx],cap[idx],gd[g][idx]) for j,idx in enumerate(shards)] for g in GROUPS}
        att={}
        for j,result,pid in submit(validate,[vargs(j) for j in range(4)]):
            att[j]=result;pids.add(pid)
        stats['validation_tasks']+=4
        req=requirements()
        before=evaluate(binary,mode,req,att,f'e{epoch}-initial',stats)
        stale_digest=None
        if epoch in (3,7,11):
            j=epoch%4;idx=shards[j];rev[j]+=1
            cap[idx]=np.abs(f[idx])+.2*np.maximum(0.,cap[idx]-np.abs(f[idx]))
            req=requirements()
            old=evaluate(binary,mode,req,att,f'e{epoch}-stale',stats)
            stats['stale_admissions']+=len(old);assert not old
            stale_digest=digest(sorted(old))
            jj,result,pid=submit(validate,[vargs(j)])[0];assert jj==j
            pids.add(pid);att[j]=result;stats['refresh_tasks']+=1
            ready=evaluate(binary,mode,req,att,f'e{epoch}-refreshed',stats)
        else: ready=before
        gains={g:sum(att[j][g][2] for j in range(4)) for g in ready}
        for g,val in gains.items():
            assert abs(val-(phi(f)-phi(f+gd[g])))<1e-8
        singles=[g for g in ready if len(GROUPS[g])==1 and gains[g]>1e-12]
        joint=[g for g in ready if gains[g]>1e-12]
        bestsolo=max((gains[g] for g in singles),default=0.)
        bestjoint=max((gains[g] for g in joint),default=0.)
        stats['joint_beats_singleton']+=int(bestjoint>bestsolo+1e-10)
        candidates=singles if arm=='singleton' else joint
        chosen=max(candidates,key=lambda g:(gains[g],-g)) if candidates else 0
        if chosen:
            fnew=f+gd[chosen]
            valid=bool(np.all(np.abs(fnew)<=cap+TOL) and phi(fnew)<phi(f)-1e-12)
            for i in GROUPS[chosen]:
                x[i]+=updates[i][0]
                valid=valid and bool(np.max(np.abs(x[i]))<=1+TOL)
            valid=valid and bool(np.allclose(fnew,sum(A@v for A,v in zip(L,x)),rtol=0,atol=1e-9))
            stats['invalid_commits']+=int(not valid);assert valid
            f=fnew;stats['commits']+=1;stats['multi_commits']+=int(len(GROUPS[chosen])>1)
        rows.append(dict(epoch=epoch,initial_ready=sorted(before),ready=sorted(ready),
                         witness_digest=digest(sorted(ready.items())),stale_digest=stale_digest,
                         chosen=chosen,loss=phi(f),best_singleton_gain=bestsolo,best_joint_gain=bestjoint))
    return dict(seed=seed,arm=arm,initial=initial,final=phi(f),gain=(initial-phi(f))/initial,
                elapsed_s=time.perf_counter()-start,worker_pids=sorted(pids),stats=stats,trajectory=rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('binary',type=Path)
    args=p.parse_args();binary=args.binary.resolve()
    allrows=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for k in FILES:
            L=data(args.data/('case'+k+'.m'),k)
            for seed in SEEDS:
                order=['direct','native','singleton']
                order=order[(seed-901)%3:]+order[:(seed-901)%3]
                results={}
                for arm in order:
                    row=run(binary,L,seed,arm,pool);row['case']=k;results[arm]=row;allrows.append(row)
                a,b=results['direct'],results['native']
                assert a['trajectory']==b['trajectory'] and a['gain']==b['gain']
    pairs=[]
    for k,seed in itertools.product(FILES,SEEDS):
        r={x['arm']:x for x in allrows if x['case']==k and x['seed']==seed}
        pairs.append(dict(case=k,seed=seed,singleton_gain=r['singleton']['gain'],
                          direct_gain=r['direct']['gain'],native_gain=r['native']['gain'],
                          ratio=r['native']['elapsed_s']/r['direct']['elapsed_s'],
                          coordinator_ratio=r['native']['stats']['coordinator_s']/r['direct']['stats']['coordinator_s']))
    print(json.dumps(dict(rows=allrows,pairs=pairs,median_ratio=statistics.median(p['ratio'] for p in pairs),
                          median_coordinator_ratio=statistics.median(p['coordinator_ratio'] for p in pairs)),indent=2,sort_keys=True))

if __name__=='__main__': main()

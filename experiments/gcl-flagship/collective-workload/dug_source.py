"""Frozen WP04 cohort: delayed four-agent log-cosh improvement, not grid safety."""
import argparse,hashlib,itertools,json,re
from pathlib import Path
import numpy as np
FILES={"118_ieee":"b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78",
"300_ieee":"7ecf056d5942135765200ad7ae8791c28f0d35fb1dc888ba2c32dfc950f3c2f5"}
SEEDS=(501,502,503);DELAYS=(0,1,3);T=40;N=4;R=6;M3=4/(3*np.sqrt(3));TOL=1e-10
METHODS=("local","dug","sequential","central")
def norm(a):return float(np.linalg.norm(a))
def spec(a):return float(np.linalg.norm(a,2))
def phi(f):return float(np.sum(np.logaddexp(f,-f)-np.log(2)))
def data(path,key):
 raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==FILES[key]
 def rows(name):
  z=re.search(r"mpc\."+name+r"\s*=\s*\[(.*?)\];",raw.decode(),re.S).group(1)
  return np.array([[float(v) for v in l.split("%")[0].strip().rstrip(";").split()] for l in z.splitlines() if l.split("%")[0].strip()])
 bus,br=rows("bus"),rows("branch");br=br[br[:,10]==1];idx={int(a):i for i,a in enumerate(bus[:,0])}
 A=np.zeros((len(br),len(bus)))
 for k,b in enumerate(br):A[k,idx[int(b[0])]]=1;A[k,idx[int(b[1])]]=-1
 A=np.delete(A,np.flatnonzero(bus[:,1]==3),axis=1)
 d=1/(br[:,3]*np.where(br[:,8]==0,1,br[:,8]))
 L=np.linalg.solve(A.T@(d[:,None]*A),(d[:,None]*A).T).T
 assert np.max(np.abs(A.T@L-np.eye(A.shape[1])))<1e-8
 L=2*L/spec(L)
 return [L[:,i::N] for i in range(N)]
def setup(Ls,f0):
 w=1/np.cosh(f0)**2
 bases={}
 for i,j in itertools.combinations(range(N),2):
  H=Ls[i].T@(w[:,None]*Ls[j]);U,s,V=np.linalg.svd(H,full_matrices=False)
  bases[i,j]=(U[:,:R],s[:R],V[:R,:].T,float(s[R]))
 return bases
def run_path(Ls,x0,lag,alphas,noise,method):
 x=[a.copy() for a in x0];f=sum(L@a for L,a in zip(Ls,x));f0=f.copy();initial=phi(f)
 cap=np.maximum(.15,1.15*np.abs(f0)+.03);bases=setup(Ls,f0) if method=="dug" else {}
 # Coordinator knows f and previous public f snapshots; local box version checked.
 # Each issued proposal receives a full flow snapshot; metadata counted separately.
 # Model and initial x/f supplied equally; no physical privacy claim.
 ver=[0]*N;queue=[];history=[f.copy()];rows=[]
 cnt=dict(issued=0,arrived=0,superseded=0,stale_own=0,stale_other=0,accepted=0,groups=0,
          exact_tests=0,local_tests=0,geometry_tests=0,fallback_batches=0,naive_harmful=0,naive_infeasible=0,
          snapshot_bytes=0,metadata_bytes=0,local_bytes=0,signature_bytes=0,raw_bytes=0,commit_bytes=0,
          basis_setup_bytes=sum((len(U)+len(V)+1)*len(s)*8+8 for U,s,V,tail in bases.values()),
          objective_violations=0,feasibility_violations=0,bound_violations=0)
 # At each integer tick agents issue from one committed snapshot, independently.
 # Delivery is asynchronous; coordinator drains due messages, keeps latest per
 # agent, commits a selected group atomically. No concurrent write claim.
 for t in range(T+int(np.max(lag))):
  if t<T:
   for i,L in enumerate(Ls):
    cnt["issued"]+=1;cnt["snapshot_bytes"]+=8*len(f);cnt["metadata_bytes"]+=24
    grad=L.T@np.tanh(f);z=noise[i][t];direction=-grad+.15*norm(grad)*z
    # local smooth upper curvature bound on a direction; clipped box step
    d=L@direction;den=float(d@d)
    step=alphas[t,i]*max(0.,-float(grad@direction))/max(den,1e-30)
    u=np.clip(x[i]+step*direction,-1,1)-x[i];d=L@u
    g=phi(f)-phi(f+d)
    # Local backtracking; no issue if no positive local move.
    for _ in range(10):
     if g>1e-12:break
     u*=.5;d=L@u;g=phi(f)-phi(f+d)
    if g<=1e-12:continue
    q={"i":i,"t":t,"due":t+int(lag[t,i]),"ver":ver[i],"u":u,"d":d,"g":g,
       "dn":norm(d),"di":float(np.max(np.abs(d))),"un":norm(u),
       "ratio":float(np.max(np.abs(d)/cap))}
    queue.append(q)
  due=[q for q in queue if q["due"]==t];queue=[q for q in queue if q["due"]!=t]
  cnt["arrived"]+=len(due);fresh={}
  for q in sorted(due,key=lambda q:(q["t"],q["i"])):
   if q["ver"]!=ver[q["i"]]:cnt["stale_own"]+=1;continue
   if q["i"] in fresh:cnt["superseded"]+=1
   fresh[q["i"]]=q
  qs=[fresh[i] for i in sorted(fresh)]
  cnt["stale_other"]+=sum(q["t"]<t for q in qs)
  def exact(group,charge=True):
   if charge:cnt["exact_tests"]+=1
   dd=sum((q["d"] for q in group),np.zeros_like(f))
   return phi(f)-phi(f+dd),bool(np.all(np.abs(f+dd)<=cap+TOL))
  def raw(q):
   if not q.get("sent"):
    cnt["raw_bytes"]+=8*len(q["u"]);q["sent"]=True
  def commit(group):
   nonlocal f
   if not group:return
   # Actual evaluation is diagnostic, not used by certificate selection.
   g,ok=exact(group,False)
   cnt["objective_violations"]+=int(g< -TOL);cnt["feasibility_violations"]+=int(not ok)
   assert g>=-TOL and ok
   for q in group:
    i=q["i"];assert q["ver"]==ver[i]
    if not q.get("sent"):cnt["commit_bytes"]+=8*len(q["u"])
    x[i]+=q["u"];ver[i]+=1;assert np.max(np.abs(x[i]))<=1+TOL
   f=f+sum(q["d"] for q in group);cnt["accepted"]+=len(group);cnt["groups"]+=1
   assert np.allclose(f,sum(L@a for L,a in zip(Ls,x)),atol=1e-9)
  if qs:
   a,b=exact(qs,False);cnt["naive_harmful"]+=int(a< -TOL);cnt["naive_infeasible"]+=int(not b)
  groups=[list(z) for k in range(1,len(qs)+1) for z in itertools.combinations(qs,k)]
  def feasible(group):
   # Independent hard flow-envelope condition; local box validity is versioned.
   return float(np.max(np.abs(f)/cap))+sum(q["ratio"] for q in group)<=1
  def solo(q):
   # Stale local gain corrected by gradient Lipschitz (1 for logcosh).
   return q["g"]-norm(f-history[q["t"]])*q["dn"]
  def lower(group,geo):
   l=sum(solo(q) for q in group)
   if not geo:
    # global gradient Lipschitz controls ALL finite interactions by pair products
    return l-sum(a["dn"]*b["dn"] for a,b in itertools.combinations(group,2))
   for a,b in itertools.combinations(group,2):
    U,s,V,tail=bases[a["i"],b["i"]]
    ua=U.T@a["u"];vb=V.T@b["u"]
    pred=float((ua*s)@vb)
    e=tail*norm(a["u"]-U@ua)*norm(b["u"]-V@vb)
    drift=min(1.,M3*(float(np.max(np.abs(f-f0)))+.5*(a["di"]+b["di"])))
    l-=pred+e+drift*a["dn"]*b["dn"]
   for a,b,c in itertools.combinations(group,3):
    l-=M3*min(a["di"]*b["dn"]*c["dn"],b["di"]*a["dn"]*c["dn"],c["di"]*a["dn"]*b["dn"])
   return l
  def best_exact():
   for q in qs:raw(q)
   best=[];value=0.
   for group in groups:
    g,ok=exact(group)
    if ok and g>value+1e-12:best=group;value=g
   return best
  def best_cert(geo):
   best=[];value=0.
   for group in groups:
    l=lower(group,geo);g,_=exact(group,False)
    cnt["bound_violations"]+=int(l>g+1e-8)
    assert l<=g+1e-8
    cnt["geometry_tests" if geo else "local_tests"]+=1
    if feasible(group) and l>value+1e-12:best=group;value=l
   return best
  if method=="central":commit(best_exact())
  elif method=="sequential":
   for q in qs:
    raw(q);g,ok=exact([q])
    if ok and g>1e-12:commit([q])
  else:
   # local scalar message: gain, flow l2/linf, action norm, normalized envelope
   cnt["local_bytes"]+=40*len(qs)
   chosen=best_cert(False)
   if not chosen and method=="dug" and qs:
    # Per pair signatures sent once per batch, only upon local failure.
    for a,b in itertools.combinations(qs,2):cnt["signature_bytes"]+=8*(2*R+2)
    chosen=best_cert(True)
    if not chosen:
     cnt["fallback_batches"]+=1;chosen=best_exact()
   commit(chosen)
  history.append(f.copy())
  rows.append({"tick":t,"objective":phi(f),"max_ratio":float(np.max(np.abs(f)/cap)),
     "pending":len(queue),"available":len(qs),"accepted_cumulative":cnt["accepted"]})
 assert not queue
 cnt["incremental_bytes"]=sum(cnt[k] for k in ("metadata_bytes","local_bytes","signature_bytes","raw_bytes","commit_bytes","basis_setup_bytes"))
 cnt["total_bytes"]=cnt["incremental_bytes"]+cnt["snapshot_bytes"]
 return {"initial":initial,"final":phi(f),"normalized_improvement":(initial-phi(f))/initial,"counts":cnt,"trajectory":rows}
def main(path):
 rows=[]
 for key in FILES:
  Ls=data(path/("case"+key+".m"),key)
  for seed in SEEDS:
   rng=np.random.default_rng(seed);x0=[rng.uniform(-.6,.6,L.shape[1]) for L in Ls]
   alphas=rng.choice([.6,1.,1.6,1.95],size=(T,N))
   noise=[rng.normal(size=(T,L.shape[1])) for L in Ls]
   noise=[z/np.linalg.norm(z,axis=1,keepdims=True) for z in noise]
   for maxlag in DELAYS:
    lag=rng.integers(0,maxlag+1,size=(T,N))
    for method in METHODS:
     z=run_path(Ls,x0,lag,alphas,noise,method)
     rows.append({"case":key,"seed":seed,"maxlag":maxlag,"method":method,**z})
 summary={}
 for m in METHODS:
  a=[z for z in rows if z["method"]==m]
  summary[m]={"mean_normalized_improvement":float(np.mean([z["normalized_improvement"] for z in a])),
     "worst_normalized_improvement":min(z["normalized_improvement"] for z in a),
     "counts":{k:sum(z["counts"][k] for z in a) for k in a[0]["counts"]}}
 print(json.dumps({"scope":"four-agent constructed nonlinear log-cosh objective on pinned PGLib DC sensitivities; delayed delivery and serialized commits; float64 diagnostics, not AC or operational safety",
    "paths":len(rows),"seeds":SEEDS,"maxlags":DELAYS,"issue_ticks":T,"rank":R,"summary":summary,"rows":rows},indent=2,sort_keys=True))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("directory",type=Path);main(p.parse_args().directory)

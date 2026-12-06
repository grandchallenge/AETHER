"""Project six exact protected source snapshots; independently check acyclicity."""
import hashlib,json,sys
from pathlib import Path
from collections import deque
ROOT=Path(__file__).resolve().parent
PATH="campaign_ledgers/HC-001/post_wp00_proof_obligation_dag.json"
def sha(x): return hashlib.sha256(x).hexdigest()
def load():
    snapshots=[]
    prev_nodes=set(); prev_edges=set()
    for line in (ROOT/"sources.tsv").read_text().splitlines():
        n,h=line.split()
        b=(ROOT/"sources"/f"{n}.json").read_bytes()
        doc=json.loads(b); assert doc["dag_id"]=="HC-POST-WP00-THEOREM-SPINE-DAG"
        nodes={v["id"]:v["status"] for v in doc["nodes"]}
        edges=set(map(tuple,doc["edges"]))
        assert len(nodes)==len(doc["nodes"]) and len(edges)==len(doc["edges"])
        assert prev_nodes<=nodes.keys() and prev_edges<=edges
        indegree=dict.fromkeys(nodes,0); adj={k:[] for k in nodes}
        for a,z in edges:
            assert a in nodes and z in nodes and a!=z
            indegree[z]+=1; adj[a].append(z)
        todo=deque(k for k,v in indegree.items() if v==0); visited=0
        while todo:
            a=todo.popleft(); visited+=1
            for z in adj[a]:
                indegree[z]-=1
                if not indegree[z]:todo.append(z)
        assert visited==len(nodes)
        snapshots.append((n,h,sha(b),nodes,edges))
        prev_nodes=set(nodes);prev_edges=edges
    assert len(snapshots)==6
    return snapshots
def project():
    for n,h,digest,nodes,edges in load():
        url=f"https://github.com/grandchallenge/MATHSOLVE/blob/{h}/{PATH}"
        print("cut",n,url,digest,sep="\t")
        for k,v in sorted(nodes.items()):
            assert all("\t" not in x and "\n" not in x for x in (k,v))
            print("node",k,v,sep="\t")
        for a,z in sorted(edges):print("edge",a,z,sep="\t")
        print("end")
if __name__=="__main__":project()

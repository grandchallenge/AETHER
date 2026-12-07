"""Common source projection. Every row has an explicit source URI and digest."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
KR=ROOT.parent/"knowledge-reuse"
def sha(b):return hashlib.sha256(b).hexdigest()
def cases():
    raw=(ROOT/"capture.json").read_bytes(); digest=sha(raw)
    assert digest=="d6c2380a0fce831223aa88a4106cf89a97fcd695456465ff5d2cc8a86c974de7"
    cap=json.loads(raw)
    raw=(KR/"sources/1456.json").read_bytes(); gd=sha(raw)
    assert gd=="a44e4f38410d6ad55ba0c0c47f9ca1b6faf8e2dd64a78d502474df04cf9e54ff"
    graph=json.loads(raw); ids={x["id"]:str(i+1) for i,x in enumerate(sorted(graph["nodes"],key=lambda n:n["id"]))}
    gu="https://github.com/grandchallenge/MATHSOLVE/blob/1cdcfd52339282913b7572faa7a9e42d6ef4e695/campaign_ledgers/HC-001/post_wp00_proof_obligation_dag.json"
    pd=sha((ROOT/"PROTOCOL.md").read_bytes())
    facts=[]
    def emit(e,a,v,uri,d,private=False):facts.append((len(facts)+1,str(e),a,str(v),uri,d,private))
    for a,b in sorted(graph["edges"]):emit(ids[a],1,ids[b],gu,gd)
    for r in ("L006","L016","L017","L019","L023","L027","L030","L033"):emit(ids["HC-R021-"+r],2,"root","urn:gcl:fii-fr01:query-root",pd)
    for row in cap["pairs"]:
        s,p=row["source"],row["publication"]; sn,pn=s["number"],p["number"]; assert s["merge"] in p["body"] and s["merged"] and p["merged"]
        sid,pid=10000+sn,20000+pn
        emit(sid,4,s["merge"],s["url"],digest)
        emit(pid,5,sid,p["url"],digest)
        emit(pid,6,s["merge"],p["url"],digest)
        emit(pid,7,p["head"],p["url"],digest)
        for l in row["lemmas"]:
            lid=ids["HC-R021-"+l]
            assert l in s["body"]
            emit(lid,3,sid,s["url"],digest,sn==1456)
            emit(pid,11,lid,f"https://github.com/grandchallenge/MATH-PROGRAMME/blob/{p['merge']}/{row['guide']['path']}",row["guide"]["sha256"])
        for c in row["checks"]:
            assert c["head_sha"]==p["head"]
            emit(c["id"],8,pid,c["html_url"],digest,pn==4082)
            emit(c["id"],9,c["head_sha"],c["html_url"],digest,pn==4082)
            emit(c["id"],10,c["conclusion"],c["html_url"],digest,pn==4082)
    for case,scope in [("actual",0),("restricted_public",0),("omitted_public",0),("restricted_permitted",1),("unknown_head",0),("mismatch_head",0)]:
        rows=[]
        for i,e,a,v,uri,d,private in facts:
            if case=="omitted_public" and private:continue
            restricted=private and case in ("restricted_public","restricted_permitted")
            if e==str(20000+4082) and a==7 and case in ("unknown_head","mismatch_head"):
                v="unknown" if case=="unknown_head" else cap["pairs"][-1]["publication"]["merge"]
                uri=f"urn:gcl:fii-fr01:{case}";d=pd
            rows.append((i,e,a,v,uri,d,int(restricted)))
        yield case,scope,rows
if __name__=="__main__":
    for case,scope,rows in cases():
        print("case",case,scope,sep="\t")
        for row in rows:print(*row,sep="\t")
        print("end")

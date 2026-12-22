"""Runs inside isolated bwrap; held-out answers never mounted."""
import json,runpy,sys
deps={"source":[],"returns":["source"],"refs":["source"],"stages":["source","returns","refs"],"report":["source","returns","refs","stages"]}
with open("/tmp/input.json") as f:x=json.load(f)
d=x["data"]
if x["mode"]=="module":
    m=x["module"]
    ns=runpy.run_path("/tmp/code.py")
    result=ns[m](d,*[x["upstream"][k] for k in deps[m]])
else:
    result={}
    for m in deps:
        ns=runpy.run_path("/tmp/"+m+".py")
        result[m]=ns[m](d,*[result[k] for k in deps[m]])
print(json.dumps(result,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":")))

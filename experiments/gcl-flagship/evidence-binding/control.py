"""Direct identity comparison with explicit input-row support, no rule engine."""
import sys
from collections import defaultdict
cases=defaultdict(dict)
for line in sys.stdin:
    case,i,entity,attr,val,uri,digest=line.rstrip("\n").split("\t")
    key=(int(entity),int(attr))
    assert key not in cases[case] and uri and len(digest)==64
    cases[case][key]=(val,int(i))
out=[]
for case,rows in cases.items():
    def read(e,a): return rows[e,a]
    def put(e,k,v,*ids): out.append("\t".join((case,str(e),k,v,",".join(map(str,sorted(ids))))))
    head,hi=read(4082,1); state,si=read(4082,2)
    expected,ei=read(4082,3); observed,oi=read(4082,4)
    put(4082,"context_state",state,si)
    source="unknown" if observed=="unknown" else "match" if expected==observed else "mismatch"
    put(4082,"source_"+source,expected,ei,oi)
    for e,a in rows:
        if a!=7: continue
        link,li=read(e,7); assert link=="4082"
        ch,ci=read(e,5); conclusion,ki=read(e,6)
        tag="unknown" if head=="unknown" else "bound" if head==ch else "stale"
        put(e,"check_"+tag,conclusion,hi,ci,ki,li)
print("\n".join(sorted(out)))

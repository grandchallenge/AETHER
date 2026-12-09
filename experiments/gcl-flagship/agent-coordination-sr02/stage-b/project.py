"""Project sealed independent contracts; compare native and retained-direct outputs."""
import hashlib,json,pathlib,sys,subprocess,time
ROOT=pathlib.Path(__file__).resolve().parent
PARENT=ROOT.parent
sha=lambda x:hashlib.sha256(x).hexdigest()
def load():
    c=(PARENT/'attempt-4/collection.json').read_bytes()
    assert sha(c)=='b6ae347ec630e85f3b996b5d8378073ee9e0cebd348027e6bde4be50e70a4a46'
    records={}
    for r in json.loads(c):
        d=PARENT/f"attempt-{r['attempt']}"/r['slot']
        body=(d/'return.json').read_bytes();packet=(d/'packet.json').read_bytes()
        assert sha(body)==r['return_sha256'] and sha(packet)==r['packet_sha256']
        records[r['slot']]=(r,json.loads(body),d)
    assert len(records)==8
    return records
def projection(withdraw=None):
    records=load();annotations=json.loads((ROOT/'annotations.json').read_text())
    tags={k:i+201 for i,k in enumerate(sorted({k for a in annotations.values() for k in a['methods']}))}
    entities={s:(int(s[1:]) if s[0]=='N' else 100+int(s[1:])) for s in records}
    facts=[]; supports={}
    for s,(r,contract,d) in records.items():
        if s==withdraw:continue
        a=annotations[s];e=entities[s]
        uri=f"https://github.com/grandchallenge/AETHER/blob/b0c3bbd56813a5fb4bebebd7ee0c28206dd1c810/experiments/gcl-flagship/agent-coordination-sr02/attempt-{r['attempt']}/{s}/return.json"
        assert contract['slot']==s and contract['status']=='contract'
        def add(k,v,reason):
            i=len(facts)+1
            facts.append((i,e,k,str(v),uri,r['return_sha256'],0));supports[i]=(s,k,str(v),reason)
        add(1,contract['role'],'role')
        for m,reason in sorted(a['methods'].items()):add(2,tags[m],reason)
        for k,v in [(3,a['domain']),(4,a['evidence']),(5,a['bridge']),(6,'bound')]:add(k,v,'explicit operator annotation; bound means sealed return identity only')
    inp='case\tactual\t0\n'+'\n'.join('\t'.join(map(str,f)) for f in facts)+'\nend\n'
    expected=set()
    for n in records:
        if n[0]!='N' or n==withdraw:continue
        for o in records:
            if o[0]!='O' or o==withdraw:continue
            for m in annotations[n]['methods'].keys() & annotations[o]['methods'].keys():expected.add(('method_lead',str(entities[n]),str(entities[o]),str(tags[m])))
            expected.add(('unresolved_bridge',str(entities[n]),str(entities[o])))
            expected.add(('unresolved_evidence',str(entities[n]),str(entities[o])))
    return inp.encode(),expected,supports,entities,tags
def run(binary,mode,withdraw=None):
    data,expected,support,entities,tags=projection(withdraw)
    t=time.perf_counter_ns();p=subprocess.run([binary,mode],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=30);ns=time.perf_counter_ns()-t
    actual={}
    for row in p.stdout.decode().splitlines():
        case,*key,ids=row.split('\t');assert case=='actual'
        key=tuple(key);assert key not in actual
        actual[key]=list(map(int,ids.split(',')))
    assert set(actual)==expected,(set(actual)-expected,expected-set(actual))
    reverse={str(v):k for k,v in entities.items()}; methods={str(v):k for k,v in tags.items()}
    result={}
    for key,ids in actual.items():
        kind,n,o,*m=key;n,o=reverse[n],reverse[o]
        required={(n,1,'NEED'),(o,1,'OFFER'),(n,6,'bound'),(o,6,'bound')}
        if kind=='method_lead':required|={(n,2,m[0]),(o,2,m[0])}
        elif kind=='unresolved_evidence':required.add((o,4,'unknown'))
        elif kind=='unresolved_bridge':required.add((o,5,'unknown'))
        else:raise AssertionError(kind)
        assert {support[i][:3] for i in ids}==required
        if n not in result:result[n]=[]
        result[n].append(dict(kind=kind,offer=o,method=methods[m[0]] if m else None,support_ids=ids))
    return result,dict(mode=mode,elapsed_ns=ns,input_sha256=sha(data),output_sha256=sha(p.stdout),rows=len(actual)),support
def main():
    binary=sys.argv[1]
    results={};receipts=[]
    for mode in ('native','direct'):
        results[mode],rec,support=run(binary,mode);receipts.append(rec)
    assert results['native']==results['direct']
    # Canonical fact table and both independently evaluated output receipts.
    (ROOT/'projection-results.json').write_text(json.dumps(dict(results=results,receipts=receipts,supports=support,binary_sha256=sha(pathlib.Path(binary).read_bytes()),build_ns=21014735284),indent=2)+'\n')
    print(json.dumps(dict(leads={n:[(x['offer'],x['method']) for x in rows if x['kind']=='method_lead'] for n,rows in results['native'].items()},receipts=receipts),indent=2))
if __name__=='__main__':main()

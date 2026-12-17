import json,pathlib,subprocess,hashlib
root=pathlib.Path(__file__).parent
refs=json.loads((root/'stage-comment-refs.json').read_text())
comments=[]
for n,c in refs:
    x=json.loads(subprocess.check_output(['gh','api',f'repos/grandchallenge/MATH-PROGRAMME/issues/comments/{c}'],timeout=25))
    assert x['id']==c and x['issue_url'].endswith('/issues/'+str(n))
    comments.append({'issue':n,'id':c,**{k:x.get(k) for k in ('body','html_url','created_at','updated_at','user')}})
(root/'stage-comments.json').write_text(json.dumps(comments,ensure_ascii=False,indent=2)+'\n')
print('bound non-source comments',len(comments),flush=True)

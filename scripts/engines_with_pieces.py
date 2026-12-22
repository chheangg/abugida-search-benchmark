"""Typesense given our sounds-like letter pieces as a ready-split field, plus an exact-title check that the engine is set up fairly.
First write the pieces: java -cp out:$(cat cp.txt) Fuzz fresh/SET LANG fresh/SET/LANG/ours.txt
Then: engines_with_pieces.py SET LANG [SET LANG ...]"""
import sys,random; sys.path.insert(0,'scripts'); A=sys.argv[1:]; sys.argv=['x','typesense']; import engines as e, json
for s,l in zip(A[::2],A[1::2]):
    D,Q,G=e.load(s,l); P=[x.rstrip('\n').split('\t') for x in open(f'fresh/{s}/{l}/ours.txt',encoding='utf8')]; assert len(P)==len(D)+len(Q); c='o'+s+l
    e.call('POST','/collections',{'name':c,'fields':[{'name':'t','type':'string',**({'locale':l} if len(l)==2 else {})},{'name':'p','type':'string'},{'name':'f','type':'string'}]})
    for i in range(0,len(D),20000): o=e.call('POST',f'/collections/{c}/documents/import?action=create','\n'.join(json.dumps({'id':a[0],'t':a[1],'p':p[0],'f':p[1]}) for a,p in list(zip(D,P))[i:i+20000]).encode(),True); assert '"success":false' not in o,o[:300]
    def run(qs,extra):
        R=[]
        for i in range(0,len(qs),40):
            for x in json.loads(e.call('POST','/multi_search?per_page=10&include_fields=id',{'searches':[{'collection':c,**extra(q)} for q in qs[i:i+40]]}))['results']: R.append([h['document']['id'] for h in x.get('hits',[])])
        return R
    r=random.Random(2).sample(D,400); one={}; [one.setdefault(b.replace(' ',''),set()).add(a) for a,b in D]
    ex=run([b for _,b in r],lambda q:{'q':q,'query_by':'t'}); print(s,l,'| exact title is found: %.1f%%, first: %.1f%%'%(100*sum(bool(one[b.replace(' ','')]&set(x)) for (a,b),x in zip(r,ex))/400,100*sum(bool(x) and x[0] in one[b.replace(' ','')] for (a,b),x in zip(r,ex))/400))
    e.score(f'{s}-{l} | Typesense with our pieces',run(P[len(D):],lambda p:{'q':p[1] or 'x','query_by':'f','num_typos':0,'prefix':False,'drop_tokens_threshold':10}),Q,G)

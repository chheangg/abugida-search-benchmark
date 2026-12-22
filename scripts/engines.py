"""Real engines, default ranking. engines.py typesense|meilisearch set lang [set lang ...]; needs the engine on 127.0.0.1 and its key in KEY."""
import sys,os,json,time,urllib.request,urllib.parse,collections
eng=sys.argv[1]; K=os.environ['KEY']; H={'typesense':'http://127.0.0.1:8108','meilisearch':'http://127.0.0.1:7700'}[eng]
def call(m,p,b=None,raw=False):
    d=b if raw else (json.dumps(b).encode() if b is not None else None)
    r=urllib.request.Request(H+p,d,{'Content-Type':'text/plain' if raw else 'application/json',('X-TYPESENSE-API-KEY' if eng=='typesense' else 'Authorization'):K if eng=='typesense' else 'Bearer '+K},method=m)
    return urllib.request.urlopen(r,timeout=300).read().decode()
def load(s,l):
    d=f'fresh/{s}/{l}/'; rd=lambda f:[x.rstrip('\n').split('\t',1) for x in open(d+f,encoding='utf8')]
    return rd('docs.tsv'),rd('queries.tsv'),{a:set(b.split()) for a,b in rd('qrels.tsv')}
def score(name,res,Q,G):
    z=collections.defaultdict(lambda:[0,0,0,0])
    for (i,q),ids in zip(Q,res):
        v=z[i.split('-')[0]]; v[0]+=1; v[1]+=len(G[i]&set(ids[:10]))/min(10,len(G[i])); v[2]+=bool(ids) and ids[0] in G[i]; v[3]+=not ids
    print(name,'|',' | '.join(f'{k}({v[0]}) {100*v[1]/v[0]:.1f}/{100*v[2]/v[0]:.1f} nothing at all {100*v[3]/v[0]:.0f}%' for k,v in sorted(z.items())),flush=True)
for s,l in zip(sys.argv[2::2],sys.argv[3::2]) if __name__=="__main__" else ():
    D,Q,G=load(s,l); c=f'{s}-{l}'; n=250
    if eng=='typesense':
        for v,f in (('default',{}),('language set',{'locale':l}))[:2 if len(l)==2 else 1]: # it only accepts two-letter languages
            try: call('DELETE','/collections/'+c)
            except Exception: pass
            call('POST','/collections',{'name':c,'fields':[{'name':'t','type':'string',**f}]})
            for i in range(0,len(D),20000):
                o=call('POST',f'/collections/{c}/documents/import?action=create','\n'.join(json.dumps({'id':a,'t':b}) for a,b in D[i:i+20000]).encode(),True); assert o.count('"success":true')==len(D[i:i+20000]),o[:300]
            R=[]
            for i in range(0,len(Q),40):
                o=json.loads(call('POST','/multi_search?query_by=t&per_page=10&include_fields=id',{'searches':[{'collection':c,'q':q} for _,q in Q[i:i+40]]}))['results']
                R+=[[h['document']['id'] for h in x.get('hits',[])] for x in o]
            score(f'{c} | Typesense 30.2, {v}',R,Q,G)
    else:
        def wait(t):
            while True:
                x=json.loads(call('GET',f'/tasks/{t}'))
                if x['status'] in('succeeded','failed'): assert x['status']=='succeeded',x; return
                time.sleep(.3)
        go=lambda *a:wait(json.loads(call(*a))['taskUid'])
        go('POST','/indexes',{'uid':c,'primaryKey':'id'}); go('PATCH',f'/indexes/{c}/settings',{'searchableAttributes':['t']})
        go('POST',f'/indexes/{c}/documents',[{'id':a.replace('#','_'),'t':b} for a,b in D]); R=[]
        for i in range(0,len(Q),40):
            o=json.loads(call('POST','/multi-search',{'queries':[{'indexUid':c,'q':q,'limit':10,'attributesToRetrieve':['id']} for _,q in Q[i:i+40]]}))['results']; R+=[[h['id'].replace('_','#') for h in x['hits']] for x in o]
        score(f'{c} | Meilisearch',R,Q,G)

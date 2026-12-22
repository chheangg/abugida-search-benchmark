"""Test sets made after the rules were written. fresh_sets.py wikidata <lang> | tweets | questions   -> fresh/<set>/<lang>/{docs,queries,qrels}.tsv, text.txt"""
import re,random,sys,os,collections,json,gzip,difflib
random.seed(20261222); SRC='sources/'
S={'km':'\u1780-\u17d3','th':'\u0e01-\u0e4e','lo':'\u0e81-\u0ece\u0edc-\u0edf','my':'\u1000-\u103f\u1050-\u108f'}
k=lambda s:re.sub('[\\s\u200b-\u200d]','',s)
def lev(a,b,m=3):
    if abs(len(a)-len(b))>m: return 9
    p=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        q=[i]
        for j,d in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(c!=d)))
        if min(q)>m: return 9
        p=q
    return p[-1]
def write(name,l,docs,Q):
    d=f'fresh/{name}/{l}/'; os.makedirs(d,exist_ok=True); w=lambda f:open(d+f,'w',encoding='utf8')
    c=lambda s:re.sub(r'\s+',' ',s).strip()
    with w('docs.tsv') as a,w('queries.tsv') as b,w('qrels.tsv') as e,w('text.txt') as t:
        for i,x in docs.items(): a.write(f'{i}\t{c(x)}\n'); t.write(c(x)+'\n')
        for n,(kind,q,r) in enumerate(Q): b.write(f'{kind}-{n}\t{c(q)}\n'); e.write(f"{kind}-{n}\t{' '.join(r)}\n"); t.write(c(q)+'\n')
    print(name,l,len(docs),'documents',collections.Counter(x[0] for x in Q),[(q,docs[r[0]][:40]) for kind,q,r in random.sample(Q,min(7,len(Q)))])
if sys.argv[1]=='wikidata':
    l=sys.argv[2]; R=re.compile('['+S[l]+']'); seen=set(); docs={}; P=[]
    old=f'data/{l}/'
    if os.path.exists(old+'queries.tsv'):
        T=dict(x.rstrip('\n').split('\t',1) for x in open(old+'docs.tsv',encoding='utf8')); G=dict(x.rstrip('\n').split('\t') for x in open(old+'qrels.tsv'))
        for x in open(old+'queries.tsv',encoding='utf8'):
            i,q=x.rstrip('\n').split('\t')
            if i[0]=='a': seen.add((k(q),k(T[G[i]]))); seen.add((k(T[G[i]]),k(q)))
    for x in open(SRC+f'wikidata/{l}.tsv',encoding='utf8'):
        p=x.rstrip('\n').split('\t')
        if len(p)<3 or '/Q' not in p[0]: continue
        i=p[0].rsplit('/',1)[1].strip('>'); a,b=[re.sub(r'^"|"(@\S+)?$','',y).replace('\\"','"') for y in p[1:3]]
        if R.search(a): docs[i]=a
        if R.search(a) and R.search(b) and k(a)!=k(b) and (k(b),k(a)) not in seen: P.append((b,i))
    by=collections.defaultdict(list)
    for i,a in docs.items(): by[k(a)].append(i)
    near=[]; far=[]
    for b,i in P: (near if len(k(docs[i]))>=5 and lev(k(b),k(docs[i]))<=2 else far).append((b,i))
    random.shuffle(near); random.shuffle(far); u=set(); Q=[]
    for kind,L,n in(('spelling',near,1500),('other',far,1000)):
        m=0
        for b,i in L:
            if k(b) in u or k(b) in by or m==n: continue
            u.add(k(b)); m+=1; Q.append((kind,b,by[k(docs[i])]))
    write('wikidata',l,docs,Q); print('   near-identical pairs available',len(near))
elif sys.argv[1]=='tweets':
    import pyarrow.parquet as pq; from pythainlp.corpus import thai_words
    W={w for w in thai_words() if re.fullmatch('['+S['th']+']{3,}',w)}; C=collections.Counter(); from pythainlp.tokenize import word_tokenize
    rows=pq.read_table(SRC+'thai-real/tweets/test.parquet').to_pylist()+pq.read_table(SRC+'thai-real/tweets/train.parquet').to_pylist()[:14000]
    for r in rows:
        a,b=r['inputs'],r['targets']
        if a==b or len(a)>400: continue
        ops=difflib.SequenceMatcher(None,a,b,False).get_opcodes(); back=[None]*(len(b)+1)
        for t,i1,i2,j1,j2 in ops:
            if t=='equal':
                for x in range(i2-i1+1): back[j1+x]=i1+x
        ch=[(j1,j2) for t,i1,i2,j1,j2 in ops if t!='equal']; o=0
        for w in word_tokenize(b,engine='newmm'):
            s,e=o,o+len(w); o=e
            if w in W and any(x<e and y>s or x==y and s<x<e for x,y in ch) and back[s] is not None and back[e] is not None:
                q=a[back[s]:back[e]]
                if re.fullmatch('['+S['th']+']{2,}',q) and q not in W and q!=w and lev(q,w)<=3: C[q,w]+=1
    ids={w:str(i) for i,w in enumerate(sorted(W))}; best={}
    for (q,w),n in C.items():
        if n>=2 and n>best.get(q,(0,))[0]: best[q]=(n,w)
    write('tweets','th',{i:w for w,i in ids.items()},[('typo',q,[ids[w]]) for q,(n,w) in best.items()]); print('   seen twice or more; all pairs',len(C),'most common',C.most_common(8))
elif sys.argv[1]=='questions':
    d=SRC+'thai-real/miracl/'; T=dict(x.rstrip('\n').split('\t',1) for x in open(d+'topics-dev.tsv',encoding='utf8')); G=collections.defaultdict(list); J=set()
    for x in open(d+'qrels-dev.tsv'):
        q,_,p,r=x.split(); J.add(p)
        if r!='0': G[q].append(p)
    docs={}
    for f in(0,1):
        for x in gzip.open(d+f'docs-{f}.jsonl.gz','rt',encoding='utf8'):
            r=json.loads(x)
            if r['docid'] in J or random.random()<.09: docs[r['docid']]=r['title']+' '+r['text']
    write('questions','th',docs,[('question',T[q],[p for p in g if p in docs]) for q,g in G.items() if q in T])

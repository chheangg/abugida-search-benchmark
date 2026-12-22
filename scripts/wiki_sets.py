"""Search tests from Wikipedia titles (CC BY-SA 4.0) for th, lo, my. alias = a redirect an editor wrote -> its article.
partial = a whole title also found inside longer titles. Same method as the Khmer benchmark."""
import gzip,re,random,sys,collections,os
random.seed(20261221); B='data/'
S={'km':'\u1780-\u17dd','shn':'\u1000-\u103f\u1050-\u108f','mnw':'\u1000-\u103f\u1050-\u108f','blk':'\u1000-\u103f\u1050-\u109f','bo':'\u0f0b\u0f40-\u0fbc','dz':'\u0f0b\u0f40-\u0fbc','th':'\u0e01-\u0e4e','lo':'\u0e81-\u0ece\u0edc-\u0edf','my':'\u1000-\u103f\u1050-\u108f'}
un=lambda s:re.sub(r"\\(.)",r"\1",s[1:-1]).replace("_"," ")
def rows(p):
    for line in gzip.open(p,'rt',encoding='utf-8',errors='replace'):
        if '(' not in line: continue
        for m in re.finditer(r"\((\d+),((?:'(?:[^'\\]|\\.)*'|[^'()])*)\)(?=[,;]|\s*$)",line):
            yield int(m[1]),re.findall(r"'(?:[^'\\]|\\.)*'|[^,]+",m[2])
for w in sys.argv[1:]:
    R=re.compile('['+S[w]+']'); page={}
    for p,f in rows(B+w+'/page.sql.gz'):
        if f[0]=='0': page[p]=(un(f[1]),f[2]=='1')
    docs={p:t for p,(t,r) in page.items() if not r and R.search(t)}; by={t:p for p,t in docs.items()}; Q=[]
    for s,f in rows(B+w+'/redirect.sql.gz'):
        if f[0]!='0' or s not in page: continue
        t=by.get(un(f[1])); a=page[s][0]
        if t and R.search(a) and a!=docs[t]: Q.append(('alias',a,[t]))
    if len(Q)>3000: Q=random.sample(Q,3000)
    T=sorted(docs.values()); blob='\n'.join(T); starts=[]; o=0
    for t in T: starts.append(o); o+=len(t)+1
    import bisect
    c=[t for t in T if 4<=len(t)<=16 and re.fullmatch('['+S[w]+']+',t)]; random.shuffle(c); n=0
    for t in c:
        rel=set(); i=blob.find(t)
        while i>=0 and len(rel)<=50: rel.add(by[T[bisect.bisect_right(starts,i)-1]]); i=blob.find(t,i+1)
        if 2<=len(rel)<=50: Q.append(('partial',t,sorted(rel))); n+=1
        if n==500: break
    open(B+w+'/docs.tsv','w',encoding='utf8').writelines(f'{p}\t{t}\n' for p,t in docs.items())
    with open(B+w+'/queries.tsv','w',encoding='utf8') as q,open(B+w+'/qrels.tsv','w') as r:
        for i,(k,s,rel) in enumerate(Q): q.write(f'{k}-{i}\t{s}\n'); r.write(f"{k}-{i}\t{' '.join(map(str,rel))}\n")
    print(w,len(docs),'titles',collections.Counter(k for k,*_ in Q)); print('  ',[(s,docs[r[0]]) for k,s,r in Q if k=='alias'][:6])

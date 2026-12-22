"""Real typos from Wikipedia edit histories: bzcat <lang>wiki-DATE-pPpP.xml.bz2 | edit_typos.py <lang>  -> fresh/edits/<lang>/{docs,queries,qrels,text}
A pair counts when one edit changes a single spot in an article, the phrase around it (cut at spaces, punctuation and wiki markup, 4 to 30 letters) changes by one or two letters, the old phrase is nowhere in today's articles and the new one still is, and the pair is not a Wikipedia redirect (some rules were learned from those).
The phrase is the search, and the corrected phrase has to be found among all Wikipedia titles plus all corrected phrases. No rule of the search method was changed after looking at these."""
import sys,re,os,html,collections,unicodedata as U
l=sys.argv[1]; R={'km':'\u1780-\u17d3\u17dd','lo':'\u0e80-\u0ece\u0edc-\u0edf','my':'\u1000-\u103f\u1050-\u109f'}[l]; Z='\u200b-\u200d\u2060'
W=re.compile(f'[{R}{Z}]+'); inside=re.compile(f'[{R}{Z}]'); k=lambda s:re.sub(f'[{Z}]','',U.normalize('NFC',s))
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        d,p[0]=p[0],i
        for j,y in enumerate(b,1): d,p[j]=p[j],min(p[j]+1,p[j-1]+1,d+(x!=y))
    return p[-1]
def same(a,b):   # length of the common beginning
    lo,hi=0,min(len(a),len(b))
    while lo<hi:
        m=(lo+hi+1)//2
        if a[lo:m]==b[lo:m]: lo=m
        else: hi=m-1
    return lo
def around(t,i,j):
    while i>0 and inside.match(t[i-1]): i-=1
    while j<len(t) and inside.match(t[j]): j+=1
    return t[i:j]
def compare(a,b):
    if a==b or abs(len(a)-len(b))>6: return
    p=same(a,b); ra,rb=a[p:],b[p:]; n=same(ra[::-1],rb[::-1]) if len(ra)<4000 else same(ra[-4000:][::-1],rb[-4000:][::-1]); ea,eb=len(a)-n,len(b)-n
    if ea-p>8 or eb-p>8: return
    x,y=around(a,p,ea),around(b,p,eb)
    if not(W.fullmatch(x or ' ') and W.fullmatch(y or ' ')): return
    x,y=k(x),k(y)
    if 4<=len(x)<=30 and 4<=len(y)<=30 and x!=y and lev(x,y)<=2: pairs[x,y]+=1
pairs=collections.Counter(); now=collections.Counter(); title=''; ns='0'; last=''; buf=None; pages=revs=0
def finish():
    if ns=='0' and last: now.update(set(map(k,W.findall(last))))
for line in open(0,encoding='utf8',errors='replace'):
    if buf is not None:
        if '</text>' in line: buf.append(line[:line.index('</text>')]); t=''.join(buf); buf=None
        else: buf.append(line); continue
    else:
        s=line.lstrip()
        if s.startswith('<page>'): last=''; pages+=1; continue
        if s.startswith('<ns>'): ns=s[4:s.index('</')]; continue
        if s.startswith('</page>'): finish(); continue
        if ns!='0' or not s.startswith('<text'): continue
        i=line.index('>')
        if line[i-1]=='/': continue
        if '</text>' not in line: buf=[line[i+1:]]; continue
        t=line[i+1:line.index('</text>')]
    revs+=1
    if last: compare(last,t)
    last=t
r=lambda f:[x.rstrip('\n').split('\t',1) for x in open(f'data/{l}/{f}.tsv',encoding='utf8')]
T=dict(r('docs')); G=dict(r('qrels')); old={(k(q),k(T[i])) for a,q in r('queries') for i in G[a].split()}   # redirects: some rules were learned from them
P={}
for (x,y),n in pairs.items():
    if (x,y) not in old and now[x]==0 and now[y]>0 and (y,x) not in pairs: P[x]=y if x not in P or now[y]>now[P[x]] else P[x]
D=[x.rstrip('\n').split('\t',1) for x in open(f'data/{l}/docs.tsv',encoding='utf8')]; at={}
for i,t in D: at.setdefault(k(t),[]).append(i)
for y in P.values():
    if y not in at: at[y]=[f'e{len(D)}']; D.append([at[y][0],y])
o=f'fresh/edits/{l}/'; os.makedirs(o,exist_ok=True); Q=[(f'typo-{i}',x,at[y]) for i,(x,y) in enumerate(sorted(P.items()))]; w=lambda f,x:open(o+f,'w',encoding='utf8').writelines(x)
w('docs.tsv',(f'{a}\t{b}\n' for a,b in D)); w('queries.tsv',(f'{i}\t{q}\n' for i,q,_ in Q)); w('qrels.tsv',(f"{i}\t{' '.join(r)}\n" for i,_,r in Q)); w('text.txt',[b+'\n' for _,b in D]+[q+'\n' for _,q,_ in Q])
print(l,pages,'pages',revs,'versions',len(pairs),'small edits',len(P),'typos',len(D),'texts')

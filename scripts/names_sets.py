"""Wikipedia redirects at most two letters away from the title, second half only (odd search numbers), for all nine languages -> fresh/names/.
The first half is what scripts/swaps.py learns from."""
import os,re,sys,unicodedata as U
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        d,p[0]=p[0],i
        for j,y in enumerate(b,1): d,p[j]=p[j],min(p[j]+1,p[j-1]+1,d+(x!=y))
    return p[-1]
k=lambda s:re.sub('[\\s\u200b-\u200d\u2060]','',U.normalize('NFC',s).lower())
for l in sys.argv[1:]:
    rd=lambda f:[x.rstrip('\n').split('\t',1) for x in open(f'data/{l}/{f}.tsv',encoding='utf8')]
    D=rd('docs'); T=dict(D); R=dict(rd('qrels')); o=f'fresh/names/{l}/'; os.makedirs(o,exist_ok=True)
    Q=[(i,q) for i,q in rd('queries') if i[0]=='a' and int(i.split('-')[1])%2 and len(k(T[R[i]]))>=5 and 0<lev(k(q),k(T[R[i]]))<=2]
    w=lambda f,x:open(o+f,'w',encoding='utf8').writelines(x)
    w('docs.tsv',(f'{a}\t{b}\n' for a,b in D)); w('queries.tsv',(f'{a}\t{b}\n' for a,b in Q)); w('qrels.tsv',(f'{a}\t{R[a]}\n' for a,_ in Q)); w('text.txt',[b+'\n' for _,b in D]+[b+'\n' for _,b in Q]); print(l,len(D),'titles',len(Q),'searches')

"""Real searches: Webis-QSpell-17 (Hagen, Potthast, Gohsen, Rathgeber, Stein, SIGIR 2017; CC BY 4.0), AOL searches checked for spelling by hand -> fresh/searches/en.
A search counts as misspelled when it is not one of its own accepted spellings. It has to find an accepted spelling among those of all 54,772 searches. "typo" = letters differ, "spaces" = only spaces or punctuation differ."""
import os,re,sys
k=lambda s:re.sub(r'[\W_]','',s.lower()); D={}; Q=[]
for x in open(sys.argv[1],encoding='utf8'):
    p=[' '.join(y.strip().strip('"').split()) for y in x.rstrip('\n').split(';')]
    if len(p)<3 or not p[0].isdigit(): continue
    ok=[y for y in p[2:] if y]
    for y in ok: D.setdefault(y,f'd{len(D)}')
    if ok and p[1] and p[1] not in ok: Q.append((('spaces' if k(p[1]) in map(k,ok) else 'typo')+f'-{len(Q)}',p[1],sorted({D[y] for y in ok})))
o='fresh/searches/en/'; os.makedirs(o,exist_ok=True); w=lambda f,x:open(o+f,'w',encoding='utf8').writelines(x)
w('docs.tsv',(f'{i}\t{y}\n' for y,i in D.items())); w('queries.tsv',(f'{i}\t{q}\n' for i,q,_ in Q)); w('qrels.tsv',(f"{i}\t{' '.join(r)}\n" for i,_,r in Q)); w('text.txt',[y+'\n' for y in D]+[q+'\n' for _,q,_ in Q])
print(len(D),'texts',len(Q),'misspelled,',sum(q[0][0]=='t' for q in Q),'typos')

"""Writes docs/data/*.js for the demo: Wikipedia titles (CC BY-SA 4.0) and the nine-language test searches. More than 16,000 titles are sampled, right answers always kept."""
import json,random,os
for l in ('km','th','lo','my','shn','mnw','blk','bo','dz'):
    rd=lambda f:[x.rstrip('\n').split('\t',1) for x in open(f'fresh/names/{l}/{f}.tsv',encoding='utf8')]
    D,Q,G=rd('docs'),rd('queries'),dict(rd('qrels')); n=len(D); need=set(G.values())
    if n>16000: keep=need|set(random.Random(20261221).sample([a for a,_ in D],16000-len(need))); D=[x for x in D if x[0] in keep]
    at={a:i for i,(a,_) in enumerate(D)}; os.makedirs('docs/data',exist_ok=True)
    json_=json.dumps({'all':n,'docs':[b for _,b in D],'tests':[[q,at[G[i]]] for i,q in Q]},ensure_ascii=False,separators=(',',':'))
    open(f'docs/data/{l}.js','w',encoding='utf8').write(f'(globalThis.DATA??={{}}).{l}={json_}\n'); print(l,n,len(D),len(Q),len(json_.encode())//1024,'KB')

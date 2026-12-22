"""The half of the Thai tweet typos the rules never saw (odd numbers) -> fresh/typos/th, and the same typos searched in Wikipedia passages that contain the right word (4+ letters, at most 200 passages) -> fresh/pages/th"""
import os
rd=lambda p:[x.rstrip('\n').split('\t',1) for x in open(p,encoding='utf8')]
def write(o,D,Q):
    os.makedirs(o,exist_ok=True); w=lambda f,x:open(o+f,'w',encoding='utf8').writelines(x)
    w('docs.tsv',(f'{a}\t{b}\n' for a,b in D)); w('queries.tsv',(f'typo-{i}\t{q}\n' for i,q,_ in Q)); w('qrels.tsv',(f"typo-{i}\t{' '.join(r)}\n" for i,_,r in Q)); w('text.txt',[b+'\n' for _,b in D]+[q+'\n' for _,q,_ in Q]); print(o,len(D),len(Q))
b='fresh/tweets/th/'; D=rd(b+'docs.tsv'); T=dict(D); G=dict(rd(b+'qrels.tsv')); Q=[(int(i.split('-')[1]),q,G[i].split()) for i,q in rd(b+'queries.tsv') if i.startswith('typo') and int(i.split('-')[1])%2]
P=rd('fresh/questions/th/docs.tsv'); L=[(i,q,h) for i,q,r in Q if len(T[r[0]])>=4 for h in [[a for a,t in P if T[r[0]] in t]] if 1<=len(h)<=200]
write('fresh/typos/th/',D,Q); write('fresh/pages/th/',P,L)

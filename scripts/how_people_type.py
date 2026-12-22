"""Where do people go wrong, and which part of a name do they keep? Learning halves only.
Typos: in which third of the word is the first wrong letter, and is the first letter right. Names: is a shorter name the beginning, middle or end of the title."""
import os,re,unicodedata as U,collections
rd=lambda p:[x.rstrip('\n').split('\t',1) for x in open(p,encoding='utf8')]
k=lambda s:re.sub('[\\s\u200b-\u200d\u2060]','',U.normalize('NFC',s).lower())
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        d,p[0]=p[0],i
        for j,y in enumerate(b,1): d,p[j]=p[j],min(p[j]+1,p[j-1]+1,d+(x!=y))
    return p[-1]
lead=re.compile('[\u0e40-\u0e44\u0ec0-\u0ec4]')
def typos(name,P):
    P=[(a,b) for a,b in P if len(b)>=4 and a!=b]; n=len(P)
    if n<30: return
    t=[0,0,0]; first=last=0
    for a,b in P:
        i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b))); t[min(2,3*i//len(b))]+=1; first+=a[:1]==b[:1]; last+=a[-1:]==b[-1:]
    print(f'{name:26} n={n:5} | first wrong letter in the beginning {100*t[0]/n:.0f}% middle {100*t[1]/n:.0f}% end {100*t[2]/n:.0f}% | first letter right {100*first/n:.0f}%, last letter right {100*last/n:.0f}%')
def load(d): T=dict(rd(d+'docs.tsv')); G=dict(rd(d+'qrels.tsv')); return T,[(i,k(q),k(T[G[i].split()[0]])) for i,q in rd(d+'queries.tsv')]
if __name__=='__main__':
    if os.path.isdir('fresh/typoslearn/km'): typos('Khmer search typos',[(a,b) for _,a,b in load('fresh/typoslearn/km/')[1]])
    typos('Thai tweet typos',[(a,b) for i,a,b in load('fresh/tweets/th/')[1] if i[0]=='t' and int(i.split('-')[1])%2==0])
    for l in ('km','th','lo','my','shn','mnw','blk','bo'):
        T,Q=load(f'data/{l}/'); Q=[(a,b) for i,a,b in Q if i[0]=='a' and int(i.split('-')[1])%2==0]
        typos(l+' names',[(a,b) for a,b in Q if len(b)>=5 and 0<lev(a,b)<=2])
        s=[(a,b) for a,b in Q if a!=b and len(a)>=3 and a in b]; c=collections.Counter('beginning' if b.startswith(a) else 'end' if b.endswith(a) else 'middle' for a,b in s); m=[(a,b) for a,b in Q if a!=b and len(b)>=3 and b in a]; d=collections.Counter('end' if a.startswith(b) else 'beginning' if a.endswith(b) else 'both sides' for a,b in m)
        print(f'   {l}: shorter than the title {len(s)}, keeps the',dict(c),f'| longer than the title {len(m)}, extra words at the',dict(d),f'| titles that start with a vowel written before its consonant {100*sum(bool(lead.match(x)) for x in T.values())/len(T):.0f}%')

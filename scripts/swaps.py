"""swaps.py lang: which letters editors' redirects swap. Looks ONLY at the learning half (even search numbers); the other half is for scoring."""
import sys,collections,difflib,re,unicodedata as U
l=sys.argv[1]; d=f'data/{l}/'; D=dict(x.rstrip('\n').split('\t',1) for x in open(d+'docs.tsv',encoding='utf8')); R=dict(x.rstrip('\n').split('\t') for x in open(d+'qrels.tsv')); c=collections.Counter(); ex={}; n=0
k=lambda s:re.sub('[\\s\u200b-\u200d\u2060]','',U.normalize('NFC',s))
for x in open(d+'queries.tsv',encoding='utf8'):
    i,q=x.rstrip('\n').split('\t')
    if i[0]!='a' or int(i.split('-')[1])%2: continue
    a,b=k(q),k(D[R[i]]); ops=[o for o in difflib.SequenceMatcher(None,a,b,False).get_opcodes() if o[0]!='equal']
    if len(b)>4 and 0<len(ops)<3 and all(o[2]-o[1]<=2 and o[4]-o[3]<=2 for o in ops):
        n+=1
        for o in ops:
            p=tuple(sorted((a[o[1]:o[2]] or '∅',b[o[3]:o[4]] or '∅')))
            if all(y=='∅' or all(ord(z)>0xe00 for z in y) for y in p): c[p]+=1; ex.setdefault(p,(q,D[R[i]]))
print('##',l,n,'pairs in the learning half')
for p,v in c.most_common(14): print('  ',v,' / '.join(('◌' if U.category(y[0])[0]=='M' else '')+y+'('+' '.join('%04X'%ord(z) for z in y if y!='∅')+')' for y in p),'|',ex[p][0][:40],'→',ex[p][1][:40])

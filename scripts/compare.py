"""compare.py log "method A" "method B": is A really better? Difference in points with a 95% paired-bootstrap interval, from out/*.log"""
import sys,random,collections
D=collections.defaultdict(dict)
for x in open(sys.argv[1],encoding='utf8'):
    if x[:2]=='Q\t':
        _,h,w,k,q,v,o=x.rstrip('\n').split('\t')[:7]
        if w!='0.5': D[h,k][q]=(float(v),int(o))
for (h,k) in sorted(D):
    if h!=sys.argv[2]: continue
    A,B=D[h,k],D[sys.argv[3],k]
    for j,n in((0,'found'),(1,'right at #1')):
        d=[A[q][j]-B[q][j] for q in A]; r=random.Random(1); m=sorted(sum(r.choices(d,k=len(d)))/len(d) for _ in range(500)); print(f'{k} ({len(d)}) {n}: {100*sum(d)/len(d):+.1f} [{100*m[12]:+.1f}, {100*m[487]:+.1f}]')

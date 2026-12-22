"""stats.py: every main number with a 95% bootstrap interval, the ranking score MRR, one part of the method at a time, and results by kind and length of typo.
Reads the logs that bench.sh leaves in out/paper/ and writes results/paper.md. Intervals: 1,000 resamples of the searches. Differences are paired."""
import glob,os,re,sys,collections,unicodedata as U,numpy as np
L={'km':'Khmer','th':'Thai','lo':'Lao','my':'Burmese','shn':'Shan','ne':'Nepali','hi':'Hindi','bn':'Bengali','ta':'Tamil','te':'Telugu','am':'Amharic','en':'English'}
rng=np.random.default_rng(1)
def log(n):
    R=collections.defaultdict(dict)
    for f in (f'out/paper/{n}.err',f'out/paper/{n}.bench',f'out/paper/{n}.second'):
        if os.path.exists(f):
            for x in open(f,encoding='utf8',errors='replace'):
                if x[:2]=='Q\t':
                    p=x.rstrip('\n').split('\t')
                    if p[2]!='0.5': R[re.sub(' 0$','',p[1])][p[4]]=(float(p[5]),float(p[6]),float(p[7]))
    return R
def ci(v):
    v=np.asarray(v); b=np.sort(v[rng.integers(0,len(v),(1000,len(v)))].mean(1)); return v.mean(),b[24],b[974]
def cell(R,h,ids,j):
    m,a,b=ci([R[h][i][j] for i in ids]); return f'{100*m:.0f} ({100*a:.0f}-{100*b:.0f})' if j<2 else f'{m:.2f}'
def diff(R,a,b,ids,j=0):
    m,x,y=ci([R[a][i][j]-R[b][i][j] for i in ids]); return f'{100*m:+.1f} [{100*x:+.1f}, {100*y:+.1f}]'
k=lambda s:re.sub('[\\s\u200b-\u200d\u2060]','',U.normalize('NFC',s)).lower()
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        d,p[0]=p[0],i
        for j,y in enumerate(b,1): d,p[j]=p[j],min(p[j]+1,p[j-1]+1,d+(x!=y))
    return p[-1]
def sets(d):
    rd=lambda f:[x.rstrip('\n').split('\t',1) for x in open(f'fresh/{d}/{f}.tsv',encoding='utf8')]
    T=dict(rd('docs')); G=dict(rd('qrels')); return {i:(k(q),k(T[G[i].split()[0]])) for i,q in rd('queries')}
N={'RSE':'**Full method**','NRSE':'Letter pieces only','N':'Plain 2-letter pieces','ICU words fuzzy':'ICU + fuzzy','ICU words':'ICU','3-letter pieces':'3-letter pieces','Lucene default':'Lucene default','RSE whole0.7':'Full method + second look'}
out=[]; P=lambda *x:out.append(' '.join(x))
def table(title,names,rows):
    D=[(n,log(n)) for n in names]; D=[(n,R) for n,R in D if 'NRSE' in R]
    P('\n## '+title+'\n'); P('| Set | Searches | '+' | '.join(N[h] for h in rows)+' |'); P('|---|---|'+'---|'*len(rows))
    for n,R in D:
        ids=[i for i in R['N'] if not i.startswith('spaces')]; b,l=n.rsplit('-',1); P(f'| {L[l]} | {len(ids)} | '+' | '.join(f'{cell(R,h,ids,0)} / {cell(R,h,ids,1)} / {cell(R,h,ids,2)}' if h in R else 'n/a' for h in rows)+' |')
    P('\n| Full or letter pieces against | '+' | '.join(L[n.rsplit("-",1)[1]] for n,_ in D)+' |'); P('|---|'+'---|'*len(D))
    for h in ('N','ICU words fuzzy'):
        P(f'| {N[h]}, found | '+' | '.join(diff(R,'RSE' if 'RSE' in R else 'NRSE',h,[i for i in R['N'] if not i.startswith('spaces')]) if h in R else 'n/a' for _,R in D)+' |'); P(f'| {N[h]}, #1 | '+' | '.join(diff(R,'RSE' if 'RSE' in R else 'NRSE',h,[i for i in R['N'] if not i.startswith('spaces')],1) if h in R else 'n/a' for _,R in D)+' |')
P('# All numbers\n\nEach cell: found in the first 10 / right at #1 / MRR@10, in points out of 100 with 95% intervals. Made by `scripts/stats.py`.')
all_=['RSE','RSE whole0.7','NRSE','N','3-letter pieces','ICU words fuzzy','ICU words','Lucene default']; new=['NRSE','N','3-letter pieces','ICU words fuzzy','ICU words','Lucene default']
table('Typos from tweets and search sessions',['typos-km','typos-th'],all_)
table('Typos from Wikipedia edits, languages with rules',[f'edits-{l}' for l in ('km','lo','my','shn','th')],all_)
table('Typos from Wikipedia edits, languages never used before (letter pieces only, no rules)',[f'edits-{l}' for l in ('hi','ne','bn','ta','te','am')],new)
table('Typos inside long passages, languages with rules',['pages-th']+[f'editpages-{l}' for l in ('km','lo','my','shn','th')],all_)
table('Typos inside long passages, languages never used before',[f'editpages-{l}' for l in ('hi','ne','bn','ta','te','am')],new)
table('Real misspelled web searches',['searches-en'],new)
P('\n## One part at a time\n'); A=[('N','plain 2-letter pieces'),('NR','+ repeated letters once'),('NS','+ letters one apart'),('NE','+ first and last letter'),('NRSE','+ all three'),('NRSEOP','+ all three + syllable pairs'),('RSEX','+ all three + sound rules'),('RSE','full method')]
S=[n for n in ('typos-km','typos-th','edits-km','edits-lo','edits-my','edits-th','pages-th','editpages-km','editpages-lo','editpages-my') if os.path.exists(f'out/paper/{n}.err')]; D={n:log(n) for n in S}
P('| Found / #1 | '+' | '.join(f"{L[n.rsplit('-',1)[1]]} {n.rsplit('-',1)[0]}" for n in S)+' |'); P('|---|'+'---|'*len(S))
for h,t in A: P(f'| {t} | '+' | '.join(f'{100*np.mean([v[0] for v in D[n][h].values()]):.1f} / {100*np.mean([v[1] for v in D[n][h].values()]):.1f}' for n in S)+' |')
P('\n| Difference in found, 95% interval | '+' | '.join(f"{L[n.rsplit('-',1)[1]]} {n.rsplit('-',1)[0]}" for n in S)+' |'); P('|---|'+'---|'*len(S))
for a,b,t in (('NE','N','first and last letter, alone'),('NS','N','letters one apart, alone'),('RSEX','NRSE','sound rules'),('RSE','RSEX','syllable pairs')): P(f'| {t} | '+' | '.join(diff(D[n],a,b,list(D[n]['N'])) for n in S)+' |')
P('\n## By length and kind of typo\n\nFound, out of 100. "One sound" = both spellings are the same after the sound rules (`out/paper/*.same`).\n'); P('| Set | Kind | Searches | Full method | Letter pieces only | Plain 2-letter pieces |'); P('|---|---|---|---|---|---|')
for n in ('typos-km','typos-th','edits-km','edits-lo','edits-my','edits-th'):
    if n not in D: continue
    b,l=n.rsplit('-',1); q=sets(f'{b}/{l}'); same=set(open(f'out/paper/{n}.same').read().split()); G=collections.defaultdict(list)
    for i,(x,y) in q.items():
        G['1 up to 5 letters' if len(y)<=5 else '2 6 to 10 letters' if len(y)<=10 else '3 over 10 letters'].append(i)
        G['4 one sound' if i in same else '5 letter missing' if len(x)==len(y)-1 and lev(x,y)==1 else '6 letter too many' if len(x)==len(y)+1 and lev(x,y)==1 else '7 one wrong letter' if lev(x,y)==1 else '8 more than one change'].append(i)
    for g in sorted(G): P(f'| {L[l]} {b} | {g[2:]} | {len(G[g])} | '+' | '.join(f'{100*np.mean([D[n][h][i][0] for i in G[g]]):.0f}' for h in ('RSE','NRSE','N'))+' |')
def win(f):
    R={}
    if os.path.exists(f):
        for x in open(f,encoding='utf8',errors='replace'):
            if x[:2]=='Q\t' and 'fit' in x: p=x.rstrip('\n').split('\t'); R[p[4]]=(float(p[5]),float(p[6]),float(p[7]))
    return R
def rows(cols,langs,main):
    P('| Set | Searches | '+' | '.join(n for n,_ in cols)+' |'); P('|---|---|'+'---|'*len(cols)); D=[]
    for l in langs:
        W={n:win(f.replace('$',l)) for n,f in cols}; ids=list(W[main])
        if not ids: continue
        P(f'| {L[l]} | {len(ids)} | '+' | '.join(f'{cell(W,n,ids,0)} / {cell(W,n,ids,1)}' if W[n] else 'not run' for n,_ in cols)+' |'); D.append((l,W,ids))
    others=[n for n,_ in cols if n!=main]; P(f'\n| {main} against, found then #1 | '+' | '.join(others)+' |'); P('|---|'+'---|'*len(others))
    for l,W,ids in D: P(f'| {L[l]} | '+' | '.join(f"{diff(W,main,n,ids,0)}, {diff(W,main,n,ids,1)}" if W[n] else 'not run' for n in others)+' |')
O='out/paper/windows'
P('\n## Long passages with windows\n\nBest 32-letter window for searches of up to 16 letters, the same for every method. Settings chosen on Thai. "Corrected first" = every search is first replaced by the closest entry of a list that contains the right answer, then ICU + fuzzy with windows (best case for a spell checker).\n')
rows([('Full method',O+'-$.err'),('2-letter pieces',O+'plain-$.err'),('3-letter pieces',O+'three-editpages-$.err'),('ICU + fuzzy',O+'fuzzy-$.err'),('Corrected first',O+'corrected-$.err')],('km','lo','my','shn'),'Full method')
P('\n## Long passages with windows, languages with spaces\n'); rows([('Letter pieces only',O+'pieces-$.err'),('ICU + fuzzy',O+'fuzzy-$.err')],('hi','ne','bn','ta','te','am'),'Letter pieces only')
open('results/paper.md','w',encoding='utf8').write('\n'.join(out)+'\n'); print('\n'.join(out))

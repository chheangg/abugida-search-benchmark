"""Draws charts/*.svg from results/*.txt. Blue is this project's method, grey is everything else."""
import re,os
from html import escape
R={}
for f in os.listdir('results'):
    for x in open('results/'+f,encoding='utf8'):
        p=[y.strip() for y in x.split('|')]
        if len(p)<3 or 'like 0.5' in x: continue
        s,h=(p[0].split()[0],p[1]) if f=='engines.txt' else (f[:-4],' '.join(p[1].replace('share 0.00','').split()))
        if f.startswith('upgraded-'): s,h=s[9:],{'RSE':'ours','N':'letters','NRSE':'letters upgraded','-':'old'}[h]
        if f.startswith('second-look-'): s,h=s[12:],{'RSE none':'ours','RSE whole0.7':'second look','RSE 1:0.5:0':'second look, always'}[h]
        for m in re.finditer(r'(\w+)\((\d+)\) ([\d.]+)/([\d.]+)',x): R[s,h,re.sub('^(alias|misspeltB|misspelt)$','name',m[1])]=(int(m[2]),float(m[3]),float(m[4]))
MODES=(('light','#ffffff','#191919','#666666','#f1f1f1','#257de0','#a8a8a8'),('dark','#191919','#efefef','#9c9c9c','#282828','#338ced','#6e6e6e'))
whole=lambda v:int(v+.5)
def draw(name,W,H,title,sub,body):
    os.makedirs('charts',exist_ok=True)
    for mode,bg,ink,soft,track,ours,other in MODES:
        t=lambda x,y,s,c='ink',z=14,w=400,a='start':f'<text x="{x}" y="{y}" fill="{ink if c=="ink" else soft}" font-size="{z}" font-weight="{w}" text-anchor="{a}">{escape(str(s))}</text>'
        def bar(x,y,n,v,mine,h=14):
            r=lambda w,c:'' if w<=0 else f'<path d="M{x} {y}h{w-min(4,w):.1f}q{min(4,w):.1f} 0 {min(4,w):.1f} 4v{h-8}q0 4 -{min(4,w):.1f} 4h-{w-min(4,w):.1f}z" fill="{c}"/>'
            return r(n,track)+r(v/100*n,ours if mine else other)
        o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" font-family="system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif"><title>{escape(title)}</title><rect width="{W}" height="{H}" rx="12" fill="{bg}"/>',t(28,44,title,z=22,w=600),t(28,70,sub,'soft')]+body(t,bar)+['</svg>']
        open(f'charts/{name}-{mode}.svg','w',encoding='utf8').write('\n'.join(o)+'\n')
def ranked(name,s,title,sub,rows):
    rows=sorted(((a,R[s,k,'typo'],m) for a,k,m in rows),key=lambda r:-r[1][1])
    def body(t,bar):
        o=[t(330,108,'Finds the right word',w=600),t(330,126,'in the first 10 results, out of 100 tries','soft',12),t(620,108,'Puts it first',w=600),t(620,126,'out of 100 tries','soft',12)]
        for i,(a,v,m) in enumerate(rows):
            y=144+i*30; w=600 if m else 400; o+=[t(28,y+12,a,w=w)]
            for x,j in((330,1),(620,2)): o+=[bar(x,y,200,v[j],m),t(x+210,y+12,whole(v[j]),w=w)]
        return o
    draw(name,880,144+30*len(rows)+14,title,sub.format(n=f'{rows[0][1][0]:,}'),body)
P='ours'; TS=[('My letter pieces inside Typesense','Typesense with our pieces',True),('Typesense, language set','Typesense 30.2, language set',False),('Typesense, default','Typesense 30.2, default',False),('Meilisearch','Meilisearch',False)]
if __name__=='__main__':
    ranked('khmer','typos-km','If you misspell a Khmer word, is it still found?','{n} real misspellings the rules never saw. Blue is this project.',[('My method (Lucene)',P,True),('My method + second look','second look',True),('2-letter pieces','letters',False),('3-letter pieces','3-letter pieces',False),('Word splitter ICU',"ICU words",False),('Lucene default','Lucene default',False)]+TS)
    ranked('thai','typos-th','If you misspell a Thai word, is it still found?','{n} real typos from Twitter the rules never saw. Blue is this project.',[('My method (Lucene)',P,True),('My method + second look','second look',True),('2-letter pieces','letters',False),('3-letter pieces','3-letter pieces',False),('Word splitter ICU','ICU words',False),("Lucene's own Thai search",'Elasticsearch thai',False),('Lucene default','Lucene default',False)]+TS)
    L=[('Khmer','km'),('Thai','th'),('Lao','lo'),('Burmese','my'),('Shan','shn'),('Mon','mnw'),("Pa'O",'blk'),('Tibetan','bo'),('Dzongkha','dz')]
    def body(t,bar):
        o=[]
        for i,(a,l) in enumerate(L):
            X,Y=28+(i%3)*282,112+(i//3)*206; s='names-'+l; own=P
            o+=[t(X,Y,a,z=16,w=600),t(X+260,Y,f"{R[s,own,'name'][0]} searches",'soft',12,a='end')]
            for j,(b,k,m) in enumerate((('My method',own,True),('Mine in Typesense','Typesense with our pieces',True),('2-letter pieces','2-letter pieces',False),('Word splitter ICU','ICU words',False),('Meilisearch','Meilisearch',False),('Typesense','Typesense 30.2, default',False))):
                y=Y+14+j*26; v=R[s,k,'name'][1]; o+=[t(X,y+12,b,z=13,w=600 if m else 400),bar(X+124,y,104,v,m),t(X+260,y+12,whole(v),z=13,w=600 if m else 400,a='end')]
        return o
    draw('languages',880,730,'The same test in nine languages','How often a misspelled Wikipedia title is found, out of 100 tries. Blue is this project.',body)

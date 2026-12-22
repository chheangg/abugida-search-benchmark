"""akara.py akara-folder: the published Khmer spell checker AKARA (github.com/Socret360/akara-python, GPL) against the search methods, on AKARA's own dictionary.
Builds fresh/dict/km (every dictionary word is a title, the searches are the unseen Khmer misspellings whose right word is in the dictionary) and writes AKARA's own first 10 suggestions to out/paper/dict-km.akara.
Same steps as akara/spell_checker.py, but children are read with list() because getchildren() is gone from Python 3.9+. Needs edit_distance.py and model.xml from that repository."""
import sys,os,re,unicodedata as U,multiprocessing as mp,importlib.util,xml.etree.ElementTree as ET
A=sys.argv[1]; sp=importlib.util.spec_from_file_location('ed',A+'/edit_distance.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); root=None
norm=lambda s:re.sub('[\u200b-\u200d\u2060]','',U.normalize('NFC',s)).strip()
def init():
    global root
    sys.setrecursionlimit(10000); c=lambda x:(x.attrib['word'],int(x.attrib['weight']),[c(y) for y in x.find('children')]); root=c(list(ET.parse(A+'/model.xml').getroot())[0])
def suggest(w,n=10,N=2):
    out=[]; st=[root]
    while st:
        q,_,ch=st.pop(); d=m.edit_distance(w,q)
        if d<=N and (q,d) not in out: out.append((q,d))
        st+=[c for c in ch if d-N<=c[1]<=d+N]
    return [norm(x) for x,_ in sorted(out,key=lambda x:x[1])][:n]
if __name__=='__main__':
    T='fresh/typos/km/'; o='fresh/dict/km/'; os.makedirs(o,exist_ok=True); os.makedirs('out/paper',exist_ok=True); rd=lambda f:[x.rstrip('\n').split('\t',1) for x in open(f,encoding='utf8')]
    words=list(dict.fromkeys(norm(x.attrib['word']) for x in ET.parse(A+'/model.xml').getroot().iter('node'))); ix={w:f'd{i}' for i,w in enumerate(words)}; D=dict(rd(T+'docs.tsv')); rel=dict(rd(T+'qrels.tsv'))
    Q=[(a,norm(q),norm(D[rel[a].split()[0]])) for a,q in rd(T+'queries.tsv')]; Q=[x for x in Q if x[2] in ix]
    for f,R in (('docs',[(i,w) for w,i in ix.items()]),('queries',[x[:2] for x in Q]),('qrels',[(a,ix[t]) for a,_,t in Q])): open(o+f+'.tsv','w',encoding='utf8').write(''.join('\t'.join(x)+'\n' for x in R))
    with mp.Pool(max(1,os.cpu_count()-1),init) as p: S=p.map(suggest,[x[1] for x in Q],4)
    open('out/paper/dict-km.akara','w').write(''.join(f'Q\tAKARA\t1.0\ttypo\t{a}\t{int(t in s)}\t{int(s[:1]==[t])}\t{1/(s.index(t)+1) if t in s else 0}\n' for (a,_,t),s in zip(Q,S)))
    print(len(words),'words',len(Q),'searches, AKARA found %.1f first %.1f'%(100*sum(x[2] in s for x,s in zip(Q,S))/len(Q),100*sum(s[:1]==[x[2]] for x,s in zip(Q,S))/len(Q)))

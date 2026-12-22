"""segment.py lang tool: splits every title and search with one tool -> data/<lang>/<tool>.seg (tab between pieces, same order as text.txt)"""
import sys,re,os
l,tool=sys.argv[1:3]; d=f'{sys.argv[3] if len(sys.argv)>3 else "data"}/{l}/'; T=open(d+'text.txt',encoding='utf8').read().split('\n')[:-1]
if tool=='pythainlp':
    from pythainlp.tokenize import word_tokenize; f=lambda s:word_tokenize(s,engine='newmm',keep_whitespace=False)
elif tool=='budoux':
    import budoux; f=budoux.load_default_thai_parser().parse
elif tool=='laonlp':
    from laonlp.tokenize import word_tokenize as f
elif tool=='laonlp-syllable':
    from laonlp.tokenize.syllable import syllable_tokenize as f
elif tool=='myword-syllable':
    # the syllable rule published in sylbreak / myWord (Ye Kyaw Thu), without loading the package's plotting imports
    R=re.compile("((?<!\u1039)[\u1000-\u1021](?![\u103a\u1039])|[a-zA-Z0-9\u1023-\u1027\u1029\u102a\u103f\u104c\u104d\u104f\u1040-\u1049\u104a\u104b!-/:-@\\[-`{-~\\s])"); f=lambda s:R.sub(r"\t\1",s).split("\t")
with open(d+tool+'.seg','w',encoding='utf8') as o:
    for s in T:
        try: p=f(s) if s else []
        except Exception as e: p=[s]; print('failed on',repr(s)[:60],type(e).__name__,file=sys.stderr)
        o.write('\t'.join(re.sub(r'\s+',' ',x).strip() for x in p if x.strip())+'\n')

"""tools/keyness/word_forms_<lang>.tsv: every agreed form that the lemmatizer alone would not give, whatever share of capitals the text has"""
import sys,pickle,collections
sys.path.insert(0,'/home/claude/gen/src'); sys.path.insert(0,'/home/claude/gamecordance-corpus/tools/keyness')
from mkform import mk,G
import forms
class Cap(dict):
    """capital shares as they might be in some text: every word asked for has share a; b says what the lemmatizer's own form has"""
    def __init__(self,a,b): super().__init__(); self.a,self.b=a,b
    def get(self,w,d=None): return self.a
    def __contains__(self,w): return self.b is not None
    def __getitem__(self,w): return self.b
K='/home/claude/gamecordance-corpus/tools/keyness/'
for lang in sys.argv[1:] or ('en','fr','de'):
    low,cap=pickle.load(open(f'{G}stats/{lang}.pkl','rb')); M=mk(lang); pickle.dump(M,open(f'{G}base/M_{lang}.pkl','wb'))
    F=[forms.Forms(lang,table=False),forms.Forms(lang,table=False,cap_share={w:cap.get(w,0)/n for w,n in low.items()},vocab=low)]
    if lang=='de': F+=[forms.Forms(lang,table=False,cap_share=Cap(a,b)) for a,b in ((1.0,None),(1.0,0.0),(1.0,1.0))]
    rows=[]
    T={}
    for w,(f,s) in M.items():
        if '-' in w: continue
        if any(x.lemma(w)!=f for x in F): T[w]=(f,s)
    F2=forms.Forms(lang,table={w:f for w,(f,s) in T.items()})
    for w,(f,s) in M.items():
        if '-' in w and F2.lemma(w)!=f: T[w]=(f,s)
    rows=sorted(((low.get(w,0),w,f,s) for w,(f,s) in T.items()),key=lambda r:(-r[0],r[1]))
    with open(f'{K}word_forms_{lang}.tsv','w',encoding='utf8') as fh:
        fh.write('form\tcounts_as\tfrom\tuses_in_general_corpus\n')
        for n,w,f,s in rows: fh.write(f'{w}\t{f}\t{s}\t{n}\n')
    F3=forms.Forms(lang,cap_share={w:cap.get(w,0)/n for w,n in low.items()},vocab=low); bad=[(low.get(w,0),w,F3.lemma(w),f) for w,(f,s) in M.items() if F3.lemma(w)!=f]
    print(lang,'forms',len(M),'in the table',len(rows),collections.Counter(r[3] for r in rows),'| not reproduced',len(bad),bad[:5])

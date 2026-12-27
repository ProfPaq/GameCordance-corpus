"""English: dictionary forms the lemmatizer (forms.py) gets wrong or leaves inflected; proposals for review."""
import sys, os, pickle, collections, random, csv, gzip, re, functools, unicodedata
sys.path.insert(0,'.'); sys.path.insert(0,'/home/claude/profpaq/gamecordance-corpus/tools/pokecorpus_base')
os.environ.setdefault('BASE_BUILD','/home/claude/base/build2')
from lex import *
import config as C, forms as FM, latin_fixes as LF
import lemminflect
from lemminflect import getAllLemmas, getAllLemmasOOV, isTagBaseForm
IXE=j('en_lemma_index.json.gz'); IX={p:{w.lower() for w in ws} for p,ws in IXE.items()}
EXC=j('en_lemma_exc.json.gz')
G=gc('en'); FUNC=set()
for r in csv.DictReader(open('/home/claude/gc/general_corpus_en.tsv',encoding='utf-8'),delimiter='\t'):
    if r['function_word']=='yes': FUNC.add(r['word'])
V=CAP=F_=None
def fold(w): return ''.join(c for c in unicodedata.normalize('NFD',w.replace('œ','oe').replace('æ','ae')) if not unicodedata.combining(c))
def forms():
    iv,ic=FM.load_word_forms('/home/claude/gc/word_forms_en.tsv.gz')
    return FM.Forms('en',cap_share={w:CAP[w]/V[w] for w in V},vocab=V,names=LF.NAMES['en'],extra_surface=LF.EXTRA_SURFACE['en'],ing_rule=True,ing_vocab=iv,ing_cap=ic),iv
def setup(vocab):
    global V,CAP,F_,IV
    V,CAP=vocab[0],vocab[1]; F_,IV=forms()
def known(w): return any(w in IX[p] for p in IX)
def best(w,cap,old):
    keep=(old,None)
    if old in FUNC or w in FUNC or w in LF.NAMES['en'] or len(w)<3: return keep
    a=getAllLemmas(w)     # listed forms only
    ls={x.lower() for v in a.values() for x in v}
    if old in ls: return keep
    if ls:
        if old==w and w in {x for x in ls}: return keep
        n=max(ls,key=lambda x:(G.get(x,0),x)); return n,('list, one' if len(ls)==1 else 'list')
    if old!=w: return keep
    # not listed: endings on a word of the list or the text
    for e,reps in (('ies',('y',)),('es',('','e')),('s',('',)),('ied',('y',)),('ed',('','e')),('ing',('','e')),('ier',('y',)),('iest',('y',)),('est',('','e')),('er',('','e'))):
        if not w.endswith(e): continue
        for r in reps:
            st=w[:-len(e)]+r
            if len(st)<3: continue
            if known(st) or V[st]>=2 or IV.get(st,0)>=5: return st,'ending -'+e
        st=w[:-len(e)]
        if len(st)>3 and st[-1]==st[-2] and (known(st[:-1]) or V[st[:-1]]>=2): return st[:-1],'ending -'+e
    f=[x for x in FOLDS.get(fold(w),()) if x!=w]
    if f and IV.get(w,0)<5:
        n=max(f,key=lambda x:IV.get(x,0)+V[x]); return F_.lemma(n) or n,'accents'
    return keep
if __name__=='__main__':
    setup(pickle.load(open(sys.argv[1],'rb'))); rows=[]
    FOLDS=collections.defaultdict(set)
    for w in V:
        if not w.isascii() or IV.get(w,0)>5: FOLDS[fold(w)].add(w)
    for w,c in V.items():
        if '-' in w: continue
        old=F_.lemma(w)
        if not old: continue
        new,how=best(w,CAP[w]/c>=.5,old)
        if new!=old: rows.append((w,old,new,how,c,round(G.get(old,0),2),round(G.get(new,0),2)))
    pickle.dump(rows,open('en_rows.pkl','wb'))
    st=collections.Counter(); su=collections.Counter()
    for r in rows: st[r[3]]+=1; su[r[3]]+=r[4]
    print([(k,v,su[k]) for k,v in st.most_common()])

"""German spellings with two dictionary forms that the two-form list lacks: a capital inside a sentence makes it a noun, a small letter a verb or an
adjective, and the two have different dictionary forms."""
import pickle,sys,os
sys.path.insert(0,'/home/claude/gen/src'); sys.path.insert(0,'/home/claude/pb/tools/pokecorpus_base')
import twoforms as TF, simplemma
from mkform import mk
from cover import basemap
G='/home/claude/gen/'
L,U,S,A=pickle.load(open(G+'base/caps_de.pkl','rb')); M=mk('de')
C,_,_=pickle.load(open(G+'base/de.pkl','rb')); nb={w:sum(d.values()) for w,d in C.items()}
from dec_de import de2
os.chdir(G)
LEMN,LEML,DN,DL=de2.LEMN,de2.LEML,de2.DN,de2.DL
def noun(w):
    if w in DN: return DN[w]
    if w in LEMN: return w
    return None
def low(w):
    if w in DL: return DL[w]
    if w in LEML: return w
    return None
import wlex
R=wlex.load('de')
rows=[]
for w in set(L)|set(U):
    if w in TF.FORMS['de'] or w not in M: continue
    l,u=L[w],U[w]; n=l+u
    if n<150 or min(l,u)<.03*n or min(l,u)<20: continue
    f=M[w][0]; nn,ll=noun(w),low(w)
    if nn and ll and nn!=ll: rows.append((n,w,f,nn,ll,l,u,nb.get(w,0),M[w][1]))
rows.sort(reverse=True); pickle.dump(rows,open(G+'base/two_de.pkl','wb')); print(len(rows))
print(' '.join(f'{w}:{f}[{nn}|{ll}]{l}/{u}g{b}' for n,w,f,nn,ll,l,u,b,s in rows[:420]))
an=de2.an
V=[]
for n,w,f,nn,ll,l,u,b,s in rows:
    verb=ll.endswith('n') and an(ll)[1].startswith('VV')
    if not verb or nn==ll or nn==w and w==ll: continue
    if nn.rstrip('erns')==w.rstrip('erns') and ll!=nn and not verb: continue
    V.append((n,w,f,nn,ll,l,u,b))
pickle.dump(V,open(G+'base/two_de_v.pkl','wb')); print('\nNOUN/VERB',len(V)); print(' '.join(f'{w}:{f}[{nn}|{ll}]{l}/{u}g{b}' for n,w,f,nn,ll,l,u,b in V))

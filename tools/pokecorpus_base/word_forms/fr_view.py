import sys,pickle,collections; sys.argv=['x']; sys.path.insert(0,'/home/claude/base/variants')
import fr2
GV=pickle.load(open('fr_vocab.pkl','rb')); fr2.setup(GV); V,CAP=GV[0],GV[1]
WF=pickle.load(open('fr_wf.pkl','rb'))
def L(w):
    if w in WF: return WF[w][0]
    o=fr2.F_.lemma(w)
    return WF[o][0] if o in WF else o
G=collections.defaultdict(list)
for w,c in V.items():
    if '-' in w: continue
    l=L(w)
    if l: G[l].append((c,w))
if __name__=='__main__':
    odd=[]
    for n,f in G.items():
        o=[(c,w) for c,w in f if fr2.fold(w)[:3]!=fr2.fold(n)[:3] and c>=5]
        if o: odd.append((sum(c for c,_ in f),n,sorted(o,reverse=True)))
    odd.sort(reverse=True); print('odd',len(odd)); print(' ; '.join(f"{n}: {' '.join(f'{w}:{c}' for c,w in o[:12])}" for t,n,o in odd)[:14000])
    # against Lefff: the dictionary form is none of those the word list gives
    A=[];B=[];C_=[]
    for w,c in V.items():
        if '-' in w or c<5: continue
        l=L(w); 
        if not l or w in fr2.FUNC: continue
        es=fr2.entries(w); ls={x[1] for x in es}
        kinds=sorted({f'{x[0]}:{x[1]}' for x in es})
        if ls and l not in ls and l not in {fr2.lig(x) for x in ls}: A.append((c,w,l,kinds))
        elif not ls and l!=w: B.append((c,w,l))
        elif len(ls)>1: C_.append((c,w,l,kinds))
    for n,x in (('not in the list’s forms',A),('unlisted, changed',B),('ambiguous',C_)):
        x.sort(key=lambda q:-q[0]); print('\n##',n,len(x),' ; '.join(f"{q[1]}→{q[2] if q[2]!=q[1] else '='}"+(f" [{' '.join(q[3])}]" if len(q)>3 else '')+f" {q[0]}" for q in x[:420])[:15000])

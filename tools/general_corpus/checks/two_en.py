"""English spellings that belong to two dictionary words (saw: see, or the tool), with their uses in the general corpus and in the games"""
import sys,pickle,collections
sys.path.insert(0,'/home/claude/gen/src')
import wlex
from mkform import G
low,cap=(collections.Counter(x) for x in pickle.load(open(G+'stats/en.pkl','rb'))); M=pickle.load(open(G+'base/M_en.pkl','rb')); R=wlex.load('en')
C,_,_=pickle.load(open(G+'base/en.pkl','rb')); game={w:sum(d.values()) for w,d in C.items()}
N=collections.Counter()
for w,(f,s) in M.items(): N[f]+=low[w]
rows=[]
for w,(f,s) in M.items():
    n=low[w]
    if n<250 or len(w)<3 or w in('left','means','remains','lives','leaves'): continue
    L=collections.defaultdict(set)
    for l,k,x in R.get(w,()):
        if x in('um','spacy') and k in 'VPNA': L[l].add(k)
    alt=[]
    for l,k in L.items():
        if l==f or len(l)<2: continue
        if M.get(l,(l,))[0] not in (l,) and l!=w: continue
        if l!=w and (low[l]<40 or low[l]<.002*n): continue
        if l==w:
            if w.endswith(('ing','ings','ed')) : continue              # meeting, interested: the verb, by the rule of the game text
            if f in(w+'e',w[:-1],w[:-2]) and w.endswith('s') and 'N' in k and not (k&{'V'}): pass
        alt.append((l,''.join(sorted(k))))
    if alt: rows.append((n,w,f,alt,game.get(w,0),s))
rows.sort(reverse=True); print(len(rows)); print(' '.join(f"{w}({n}g{g}):{f}|{','.join(a+'.'+k for a,k in alt)}" for n,w,f,alt,g,s in rows[:700]))

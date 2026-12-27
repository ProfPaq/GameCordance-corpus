import sys,pickle,collections; sys.argv=['x']; sys.path.insert(0,'/home/claude/base/variants')
import fr2,fr3
from fr_view import L,V,CAP
R={}
for w,c in V.items():
    if '-' in w: continue
    n,why=fr3.final(w,CAP[w]>=.5*c)
    if n: R[w]=(n,why)
pickle.dump(R,open('/home/claude/base/variants/fr_final.pkl','wb'))
if __name__=='__main__':
    ch=collections.defaultdict(list)
    for w,(n,why) in R.items():
        a=L(w)
        if a!=n and why!='by hand': ch[why].append((V[w],w,a,n))
    for k,x in ch.items():
        x.sort(reverse=True); print('\n##',k,len(x),sum(q[0] for q in x)); print(' ; '.join(f'{w}:{a}→{b} {c}' for c,w,a,b in x[:330]))

"""French: the dictionary form of any word form, by the rules and hand lists of the game text (word_forms/fr2.py, fr3.py), run on the
general corpus's word counts; noun or verb (baisse, donne) by the words before it in the general corpus."""
import sys,pickle,os,collections
W='/home/claude/pb/tools/pokecorpus_base/word_forms'
_a=sys.argv; sys.argv=['x']; sys.path.insert(0,W); os.chdir(W)
import fr2,fr3
sys.argv=_a; sys.path.insert(0,'/home/claude/gen/src'); G='/home/claude/gen/'
low,cap=(collections.Counter(x) for x in pickle.load(open(G+'stats/fr.pkl','rb')))
fr2.setup((low,cap))
import forms_new
fr2.F_=forms_new.Forms('fr',cap_share={w:cap[w]/n for w,n in low.items()},vocab=low)
def final(w): return fr3.final(w,cap[w]>=.5*low[w] if low[w] else False)[0] or w
def why(w): return fr3.final(w,cap[w]>=.5*low[w] if low[w] else False)
if __name__=='__main__':
    from cover import basemap
    import time
    B=basemap('fr'); bad=[]; n=t=0; t0=time.time()
    for w,b in B.items():
        if '-' in w: continue
        c=low.get(w,0); t+=c; f=final(w)
        if f!=b: bad.append((c,w,f,b)); n+=c
    bad.sort(reverse=True); print('base words',len(B),'differ',len(bad),'uses %.3f %%'%(100*n/t),'time',round(time.time()-t0)); print(' '.join(f'{w}:{f}|{b}({c})' for c,w,f,b in bad[:520]))

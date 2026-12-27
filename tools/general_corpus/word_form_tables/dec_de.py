"""German: the dictionary form of any word form, by the rules and hand lists of the game text (word_forms/de2.py, de3.py, de3_run.py),
run on the general corpus's word counts."""
import sys,pickle,os,collections
W='/home/claude/pb/tools/pokecorpus_base/word_forms'
_a=sys.argv; sys.argv=['x']; sys.path.insert(0,W); os.chdir(W)
import de2,de3
sys.argv=_a; sys.path.insert(0,'/home/claude/gen/src'); G='/home/claude/gen/'
low,cap=(collections.Counter(x) for x in pickle.load(open(G+'stats/de.pkl','rb')))
de2.setup((low,cap))
import forms_new
de2.F_=forms_new.Forms('de',cap_share={w:cap[w]/n for w,n in low.items()},vocab=low,extra_lemma={k:v for k,v in de2.LF.POST.items() if k not in forms_new.LEMMA_FIX['de']})
_c={}
def one(w):
    if w not in _c:
        r=de3.final(w,cap[w]>=.5*low[w] if low[w] else False); _c[w]=(r[0] or w,r[1])
    return _c[w]
def final(w):
    """with de3_run.py's closure: a dictionary form that is itself filed elsewhere follows it"""
    n,why=one(w)
    if w in de3.HAND3 or w in de2.HAND: return n
    seen=[w]; m=n
    while m not in seen and m not in de2.LEMN and m not in de2.LEML and m not in de2.FUNC and one(m)[0]!=m and low[m]>=5 and not (m.endswith('n') and (de2.an(m)[1]=='VV(INF)' or w.endswith(('t','st','te','ten','test','tet','end','ter','tes','ende','enden','endes','ender','endem')) and not w.endswith(m[:-1]))):
        seen.append(m); m=one(m)[0]
    return n if m in seen[:-1] else m
if __name__=='__main__':
    from cover import basemap
    import time
    B=basemap('de'); bad=[]; n=t=0; t0=time.time()
    for w,b in B.items():
        c=low.get(w,0); t+=c; f=final(w)
        if f!=b: bad.append((c,w,f,b)); n+=c
    bad.sort(reverse=True); print('base words',len(B),'differ',len(bad),'uses %.3f %%'%(100*n/t),'time',round(time.time()-t0)); print(' '.join(f'{w}:{f}|{b}({c})' for c,w,f,b in bad[:500]))
